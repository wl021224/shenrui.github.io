import os
import pandas as pd
from openai import OpenAI  # 使用新的 OpenAI 客户端
from tqdm import tqdm
import pymysql

# 设置环境变量
os.environ["DEEPSEEK_API_KEY"] = "sk-694a282d8e234db280fcc734f9e010d2"
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'abc123',
    'database': 'recruit'
}

# 配置 OpenAI 客户端（DeepSeek API）
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"  # 设置 API 基础地址
)

# 定义优化后的提示模板
prompt = """
以下是一段职位描述信息：
职位名称: {job}
公司: {company}
地点: {address}
最低学历: {education}
薪资: {salary}
职位描述: {description}

请完成以下任务：
1. 提取职位描述中的三元组信息，每个三元组应包含三个元素：职位名称、关系、实体。
   - 确保“职位名称”字段准确提取，字段在“job”列。
   - 提取出的三元组应正确格式化，格式如：(职位名称, 关系, 实体)。
   - 如果职位描述里还有其他可提取的信息，也可以提取。但要保证提取出的三元组应正确格式化，格式如：(职位名称, 关系, 实体)。

2. 示例三元组格式：
   - (职位名称, 隶属于, 公司名称)
   - (职位名称, 薪资范围, 薪资范围值)
   - (职位名称, 最低学历, 最低学历)
   - (职位名称, 工作城市, 地点)
   - (职位名称, 公司城市, 地点)
   - (职位名称, 专业能力, 技能要求项)
   - (职位名称, 专业知识, 具体知识点)
   - (职位名称, 个人素养, 特质描述)
   - 详细示例：
     输入:
     "0,广东倾云科技有限公司,【初级】web前端开发工程师,2-4K·13薪,大专,职位描述：熟悉HTML5、JavaScript、CSS3，熟悉使用css3的flex/grid布局，熟悉前端模块化开发，具备项目经验等。"
     输出:
     (【初级】web前端开发工程师, 隶属于, 广东倾云科技有限公司)
     (【初级】web前端开发工程师, 薪资范围, 2-4K·13薪)
     (【初级】web前端开发工程师, 最低学历, 大专)
     (【初级】web前端开发工程师, 专业知识, JavaScript)
     (【初级】web前端开发工程师, 专业知识, CSS3)
     (【初级】web前端开发工程师, 专业知识, HTML5)
     (【初级】web前端开发工程师, 专业能力, 熟悉HTML5)
     (【初级】web前端开发工程师, 专业能力, 熟悉JavaScript)
     (【初级】web前端开发工程师, 专业能力, 熟悉CSS3)
     (【初级】web前端开发工程师, 专业能力, 熟悉使用css3的flex/grid布局)
     (【初级】web前端开发工程师, 专业能力, 熟悉前端模块化开发")
     (【初级】web前端开发工程师, 经验要求, 具备项目经验)
     (【初级】web前端开发工程师, 附加要求, 中山附近优先)

3. 注意以下细节：
   - 以下为错误分类示例，需避免：
       - (【初级】web前端开发工程师, 个人素养, 有项目经验者优先) 是不对的，应该改为 (【初级】web前端开发工程师, 附加要求, 有项目经验者优先)。
       - (【初级】web前端开发工程师, 个人素养, 简历请附作品) 是不对的，应该改为 (【初级】web前端开发工程师, 附加要求, 简历请附作品)。
       - (【初级】web前端开发工程师, 专业能力, 对前后端分离有实际经验) 是不对的，应该改为 (【初级】web前端开发工程师, 经验要求, 对前后端分离有实际经验)。
   - 对这个城市的提取要这样，提取它的省份或市或县，不要公司名称或街道名称这些，例如：输入："1.txt,火眼科技（天津）有限公司,IT运维工程师,2-4K,大专,一、工作内容..."，输出：
     (IT运维工程师, 工作城市, 衡水桃城区)
     (IT运维工程师, 公司城市, 衡水桃城区)
   - “专业能力”主要包含专业工具使用、计算机技能、英语水平等；
   - “专业知识”主要包含专业类型要求和专业知识要求；
   - “个人素养”主要包含学习能力、进取精神、社交能力、工作态度等。
   - (IT运维工程师, 专业能力, 学习表达能力强) 和 (IT运维工程师, 专业能力, 沟通能力好) 不对，应该改为 (IT运维工程师, 个人素养, 学习表达能力强) 和 (IT运维工程师, 个人素养, 沟通能力好)。
   - 请特别注意，不能将“工作经验”或“技能要求”归为“专业能力”，这些应该归为“经验要求”或“附加要求”。
   - "熟悉HTML5和CSS3，掌握响应式页面布局" => (职位名称, 专业知识, HTML5), (职位名称, 专业知识, CSS3)
   - "熟练使用JQuery和常用网页特效库" => (职位名称, 专业知识, JQuery), (职位名称, 专业知识, 常用网页特效库)

4. 请只输出优化后的三元组列表，不需要任何其他内容。
"""


# 定义 DeepSeek 调用函数
def deepseek(sendmessage):
    response = client.chat.completions.create(
        model="deepseek-chat",  # 模型名称
        messages=[
            {"role": "system", "content": "您是一个三元组抽取大师。"},
            {"role": "user", "content": sendmessage},
        ],
        stream=False  # 设置为 False，不使用流式输出
    )
    return response.choices[0].message.content  # 返回结果

# 定义提取三元组函数
def extract_triples_with_deepseek(id):
    try:
        print("正在处理职位描述的三元组...")
        # 连接到数据库
        connection = pymysql.connect(**db_config)
        with connection.cursor() as cursor:
            # 查询职位信息
            sql = "SELECT company, title, salary, education, description, address FROM position WHERE id = %s"
            cursor.execute(sql, (id,))
            result = cursor.fetchone()
            if not result:
                raise ValueError(f"No position found with id: {id}")

            # 将查询结果存储到 input_data 字典中
            input_data = {
                "company": result[0],
                "job": result[1],
                "salary": result[2],
                "education": result[3],
                "description": result[4],
                "address": result[5]
            }

            # 格式化 prompt_content 并调用 deepseek 函数
            prompt_content = prompt.format(**input_data)
            triples_result = deepseek(prompt_content)

            # 将结果存储回数据库中的 triples 字段
            update_sql = "UPDATE position SET triples = %s WHERE id = %s"
            cursor.execute(update_sql, (triples_result, id))
            connection.commit()

            print(f"Processed: {input_data['job']} at {input_data['company']}")
            return triples_result

    except Exception as e:
        print(f"Error processing position with id {id}: {e}")
        return None
    finally:
        # 确保数据库连接关闭
        if connection:
            connection.close()

def main():
    print("正在处理职位描述的三元组...")
    extract_triples_with_deepseek(1307)
    # 打印提示完成
    print("所有职位描述的三元组提取和保存已完成。")


if __name__ == "__main__":
    main()

