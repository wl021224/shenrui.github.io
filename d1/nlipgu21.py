import os
import pymysql
import markdown
import re
from flask import Flask, request, jsonify
from openai import OpenAI
from docx import Document

app = Flask(__name__)

# 设置 DeepSeek API 环境变量
os.environ["DEEPSEEK_API_KEY"] = "sk-694a282d8e234db280fcc734f9e010d2"
client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com")

# 提取细粒度三元组信息的提示模板
prompt = """
作为一名专业的简历分析助手，您的任务是从以下用户的简历内容中提取细粒度的三元组信息。请专注于提取与求职者的个人信息、工作经验、教育背景、专业技能和特质描述相关的信息。

特别注意：对于语言技能部分，请按照如下规则提取：
- 提取的语言名称应作为三元组中的属性部分。
- 语言熟练度（如母语、流利等）不应作为属性，而是可以单独作为一个额外的三元组或者直接忽略，除非有特定需求要求包含熟练度信息。

以下是用户的简历内容：
简历内容: {content}

请按照以下规则提取细粒度三元组信息：
- 仅提取与求职者直接相关的实体及其属性或成就。
- 对于每个实体，请确保它属于以下关系之一：经验、居住地、学历、专业能力（技能要求项）、专业知识（具体知识点）、个人素养（特质描述）、掌握语言。
- 每个三元组应遵循格式：(用户的名称, 关系, 属性/成就)。
- 不要包含任何推测性的信息或者非求职者直接相关的实体。
- 对于语言技能，提取格式为 (用户的名称, 掌握语言, 语言名称)，例如 (用户的名称, 掌握语言, 中文) 和 (用户的名称, 掌握语言, 英文)。
- 将具体描述拆解为独立的细粒度表达，例如：
     - "熟悉HTML5和CSS3，掌握响应式页面布局和CSS3动画" => (用户的名称, 专业知识, HTML5), (用户的名称, 专业知识, CSS3)
     - "熟练使用JQuery和常用网页特效库" => (用户的名称, 专业知识, JQuery), (用户的名称, 专业知识, 常用网页特效库)
     - 对应经验就是，(用户的名称, 经验, 具备什么的项目经验)，项目名称就行。
- 用户的电话，邮箱那些不用提取
- 这种是错的：(张丽, 经验, XYZ网络公司)，(张丽, 经验, ABC科技公司)，(张丽, 经验, 广州大学)
- (用户名称, 居住地, 广州市天河区)改为(用户名称, 工作城市, 广州市天河区)

示例三元组：
- (用户的名称, 经验, 拥有5年软件开发经验)
- (用户的名称, 居住地, 北京市)
- (用户的名称, 学历, 计算机科学学士)
- (用户的名称, 专业能力, 精通Java编程)
- (用户的名称, 专业知识, 熟悉Spring框架)
- (用户的名称, 专业知识, JavaScript)
- (用户的名称, 专业知识, CSS3)
- (用户的名称, 专业知识, HTML5)
- (用户的名称, 专业能力, 熟悉HTML5)
- (用户的名称, 专业能力, 熟悉JavaScript)
- (用户的名称, 专业能力, 熟悉CSS3)
- (用户的名称, 专业能力, 熟悉使用css3的flex/grid布局)
- (用户的名称, 专业能力, 熟悉前端模块化开发")
- (用户的名称, 经验, 具备的项目经验)
- (用户的名称, 个人素养, 具有出色的团队合作精神)
- (用户的名称, 掌握语言, 中文)
- (用户的名称, 掌握语言, 英文)

请严格根据上述指南提取并仅输出优化后的三元组列表，不需要其他内容。
"""
# 提取职位描述中的三元组信息的提示模板（职位描述）
job_prompt = """
   以下是一段职位描述信息：
   职位名称: {job}
   公司: {company}
   地点: {address}
   最低学历: {education}
   薪资: {salary}
   职位描述: {description}

   请完成以下任务：
   1.txt. 提取职位描述中的三元组信息，每个三元组应包含三个元素：职位名称、关系、实体。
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

# 能力评估的提示模板
ability_assessment_prompt = """
作为一名专业的简历分析大师，您在帮助求职者分析简历方面拥有丰富的经验，并且对简历中的数据极其敏感，能够精准解析求职者的背景和潜在价值。您的任务是深入挖掘求职者的核心能力，结合行业趋势，提供精准的能力评估。请按照以下要求整理、分析求职者的简历数据：
1.txt. 您需要处理的数据包括但不限于个人信息、工作经历、技能、教育背景、项目案例和证书等。
2. 分析必须基于数据，确保逻辑清晰、信息完整，并符合行业标准和现代最佳实践,不用输出关键改进建议。
3. 您的最终目标是生成一份详细且准确的求职者报告，该报告应包含但不限于以下内容：
   - "Personal_Summary": "求职者基本情况，包括姓名、当前职位、行业、工作年限、居住地等",
   - "Ability_Feedback": "求职者的核心能力与专业技能分析",
   - "Experience_Depth": "工作经历的深度评估，包括岗位职责、项目经验、成长路径等",
   - "Competitiveness": "求职者在当前行业或目标行业的竞争力分析",
   - "Personality_And_Qualities": "软技能、沟通能力、领导力等个性特质分析",
   - "Weaknesses": "当前能力中的薄弱点".
   - "pfen": "能力图六个方面的评分，满分10分，返回格式例如：技能和知识：6 经验和能力：4 沟通与协作：8 领导力和动机：10 问题解决和决策制定能力：8 职业素养和价值观：5"
以下是用户的简历内容：
简历内容: {content}
请输出评估结果：
{{ 
  "Personal_Summary": "求职者的基本情况描述",
  "Ability_Feedback": "核心能力和专业技能的详细分析",
  "Experience_Depth": "工作经历的深度评估",
  "Competitiveness": "在当前或目标行业的竞争力分析",
  "Personality_And_Qualities": "个性特质分析",
  "Weaknesses": "能力中的薄弱点",
  "pfen": {{
    "技能和知识": "评分",
    "经验和能力": "评分",
    "沟通与协作": "评分",
    "领导力和动机": "评分",
    "问题解决和决策制定能力": "评分",
    "职业素养和价值观": "评分"
  }}
}}
"""


# 连接 MySQL 数据库
def connect_db():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='abc123',
        database='recruit',
        charset='utf8mb4'
    )


# 保存数据到数据库
# 保存数据到数据库
def save_to_db(user_id, assessment, triples):
    try:
        conn = connect_db()
        cursor = conn.cursor()

        # 将评估报告（assessment）转为 JSON 字符串（适合 JSON 类型的字段）
        assessment_str = json.dumps(assessment, ensure_ascii=False)

        # 将三元组数据（triples）转为字符串（适合 LONGTEXT 类型的字段）
        triples_str = json.dumps(triples, ensure_ascii=False)

        # 更新数据库的用户记录，确保我们只更新已经存在的记录
        query = """
        UPDATE user 
        SET rep = %s, tri = %s 
        WHERE user_id = %s
        """
        cursor.execute(query, (assessment_str, triples_str, user_id))

        # 提交更新
        conn.commit()

        # 检查是否有记录被更新
        if cursor.rowcount == 0:
            print(f"[WARNING] 用户 {user_id} 不存在，插入新的记录。")
            # 如果没有记录被更新，插入新的记录
            query_insert = """
            INSERT INTO user (user_id, rep, tri) 
            VALUES (%s, %s, %s)
            """
            cursor.execute(query_insert, (user_id, assessment_str, triples_str))
            conn.commit()

        cursor.close()
        conn.close()
        return True
    except Exception as e:
        print(f"[ERROR] 数据库操作失败: {e}")
        return False




# 读取简历文件内容
def read_resume_file(file):
    filename = file.filename
    ext = os.path.splitext(filename)[-1].lower()

    if ext == '.txt':
        return file.read().decode('utf-8')
    elif ext == '.md':
        content = file.read().decode('utf-8')
        return markdown.markdown(content)
    elif ext == '.docx':
        doc = Document(file)
        return "\n".join([para.text for para in doc.paragraphs])
    else:
        raise ValueError("不支持的文件格式")


# 提取信息并进行能力评估
def extract_info_and_assess(file, username):
    try:
        print("[INFO] 读取简历文件...")
        resume_content = read_resume_file(file)
        input_data = {"content": resume_content}

        # 记录日志，表示开始提取三元组
        print("[INFO] 正在提取三元组...")
        triples = deepseek(input_data, prompt)

        if not triples:
            raise ValueError("三元组提取失败")

        # 记录日志，表示开始能力评估
        print("[INFO] 正在进行能力评估...")
        assessment_result = deepseek_ability_assessment(input_data)

        if not assessment_result:
            raise ValueError("能力评估失败")

        # 保存数据到数据库
        print("[INFO] 正在保存数据到数据库...")
        save_success = save_to_db(username, assessment_result, triples)

        if save_success:
            print(f"[SUCCESS] 用户 {username} 的简历解析成功！")
            return {"success": True, "message": "解析成功"}
        else:
            raise ValueError("数据库保存失败")

    except Exception as e:
        print(f"[ERROR] 解析失败: {e}")
        return {"success": False, "message": f"解析失败: {e}"}


# 定义 DeepSeek 三元组提取函数
def deepseek(input_data, prompt_template):
    try:
        formatted_prompt = prompt_template.format(content=input_data["content"])
        print(f"[INFO] 发送给 DeepSeek 的三元组提取请求: {formatted_prompt}")

        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "您是一个三元组抽取大师。"},
                {"role": "user", "content": formatted_prompt}
            ],
            stream=False,
            timeout=300
        )

        return response.choices[0].message.content
    except Exception as e:
        print(f"[ERROR] DeepSeek 调用失败: {e}")
        return None

 # 定义提取职位描述三元组函数
def extract_job_triples(job_id):
    try:
        print("[INFO] 提取职位描述三元组...")
        conn = connect_db()
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 查询职位信息
        query = "SELECT title, company, address, education, salary, description FROM position WHERE id = %s"
        cursor.execute(query, (job_id,))
        row = cursor.fetchone()

        if not row:
            return jsonify({"code": 0, "message": "未找到该职位信息"})

        # 提取三元组
        input_data = {
            "job": row['title'],
            "company": row['company'],
            "address": row['address'],
            "education": row['education'],
            "salary": row['salary'],
            "description": row['description']
        }
        triples = deepseek(input_data, job_prompt)

        if not triples:
            return jsonify({"code": 0, "message": "三元组提取失败"})

        # 更新数据库
        update_query = "UPDATE position SET triples = %s WHERE id = %s"
        cursor.execute(update_query, (triples, job_id))
        conn.commit()

        cursor.close()
        conn.close()

        return jsonify({"code": 1, "message": "三元组提取成功", "triples": triples})
    except Exception as e:
        print(f"[ERROR] 处理失败: {e}")
        return jsonify({"code": 0, "message": f"处理失败: {e}"})

# 定义 DeepSeek 能力评估函数
# 定义能力评估函数
import json  # 确保导入 json 库

def deepseek_ability_assessment(input_data):
    try:
        formatted_prompt = ability_assessment_prompt.format(content=input_data["content"])
        print(f"[INFO] 发送给 DeepSeek 的能力评估请求: {formatted_prompt}")

        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "您是一个专业的职业能力评估师。"},
                {"role": "user", "content": formatted_prompt}
            ],
            stream=False,
            timeout=300
        )

        # 获取返回的原始内容
        raw_result = response.choices[0].message.content
        print(f"[INFO] DeepSeek 能力评估返回内容: {raw_result}")

        # 去除多余的 ```json 和 ``` 格式标记
        clean_result = re.sub(r"```json|```", "", raw_result).strip()

        # 尝试解析为 JSON
        try:
            result_json = json.loads(clean_result)
            print(f"[INFO] 解析后的 JSON 数据: {result_json}")
            return result_json  # 返回解析后的 JSON 数据
        except json.JSONDecodeError as e:
            print(f"[ERROR] 解析 JSON 时出错: {e}")
            return None
    except Exception as e:
        print(f"[ERROR] DeepSeek 能力评估调用失败: {e}")
        return None



@app.route('/jobs/extract_triples', methods=['POST'])
def extract_job_triples_interface():
    print("[INFO] 接收到职位三元组提取请求...")
    job_id = request.json.get('job_id')
    print(f"[INFO] 职位 ID: {job_id}")

    if not job_id:
        return jsonify({"code": 0, "message": "必须提供 job_id"})

    return extract_job_triples(job_id)
# 定义简历上传接口
@app.route('/resumes/upload', methods=['POST'])
def upload_resume():
    resume_data = request.files.get('resume')
    resume_json = request.form.get('resume')

    if not resume_data and not resume_json:
        print("[ERROR] 未上传文件或未提供简历数据")
        return jsonify({"code": 0, "message": "未上传文件或未提供简历数据"})

    user_id = request.form.get('userId')

    if not user_id:
        print("[ERROR] 未提供用户ID")
        return jsonify({"code": 0, "message": "必须提供用户ID"})

    if resume_data:
        if resume_data.filename == "":
            print("[ERROR] 文件名为空")
            return jsonify({"code": 0, "message": "文件名为空"})

        # 处理文件上传
        result = extract_info_and_assess(resume_data, user_id)
    elif resume_json:
        # 处理 JSON 数据
        try:
            resume_content = json.loads(resume_json)
            input_data = {"content": json.dumps(resume_content, ensure_ascii=False)}

            # 记录日志，表示开始提取三元组
            print("[INFO] 正在提取三元组...")
            triples = deepseek(input_data, prompt)

            if not triples:
                raise ValueError("三元组提取失败")

            # 记录日志，表示开始能力评估
            print("[INFO] 正在进行能力评估...")
            assessment_result = deepseek_ability_assessment(input_data)

            if not assessment_result:
                raise ValueError("能力评估失败")

            # 保存数据到数据库
            print("[INFO] 正在保存数据到数据库...")
            save_success = save_to_db(user_id, assessment_result, triples)

            if save_success:
                print(f"[SUCCESS] 用户 {user_id} 的简历解析成功！")
                return jsonify({"code": 1, "message": "解析成功"})
            else:
                raise ValueError("数据库保存失败")
        except json.JSONDecodeError as e:
            print(f"[ERROR] 解析 JSON 时出错: {e}")
            return jsonify({"code": 0, "message": "解析 JSON 时出错"})
        except Exception as e:
            print(f"[ERROR] 解析失败: {e}")
            return jsonify({"code": 0, "message": f"解析失败: {e}"})

    if result["success"]:
        return jsonify({"code": 1, "message": result["message"]})
    else:
        return jsonify({"code": 0, "message": result["message"]})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
