import os
import pymysql
import markdown
import re
from flask import Flask, request, jsonify
from openai import OpenAI
from docx import Document

from deepseekTiqu import extract_triples_with_deepseek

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

# 能力评估的提示模板
ability_assessment_prompt = """
作为一名专业的简历分析大师，您在帮助求职者分析简历方面拥有丰富的经验，并且对简历中的数据极其敏感，能够精准解析求职者的背景和潜在价值。您的任务是深入挖掘求职者的核心能力，结合行业趋势，提供精准的能力评估。
请特别基于“理工科大学生就业能力六因素评价模型”进行评估。该模型包含以下六个一级能力指标及其下属二级能力维度，您需要根据这些维度对求职者的简历进行专业评分：
1. **知识技能**
   - 自身掌握技能  
   - 跨学科知识整合能力  
   - 数字化工具与平台使用能力  
   - 外语能力  
   - 课程所获专业知识  
2. **胜任力**
   - 信息分析加工能力  
   - 问题解决能力  
   - 创新能力  
   - 职业伦理与合规意识  
   - 应变能力  
   - 数据素养与可视化能力  
3. **自我管理能力**
   - 情绪的自我认知  
   - 信息甄别与批判性思维能力  
   - 自我缓解压力能力  
   - 情绪的自我调整能力  
   - 工作与学习的自觉性  
   - 时间管理与任务优先级设定  
4. **职业规划能力**
   - 了解自我性格与兴趣  
   - 了解所学专业  
   - 持续学习与技能迭代能力  
   - 了解拟求职行业信息  
   - 职业网络建设能力  
5. **领导力**
   - 决策与组织协调能力  
   - 使命感与创新驱动力  
   - 感召力  
   - 教导与引导他人的能力  
   - 合作与分工能力  
   - 情商与团队凝聚力建设  
6. **社会适应能力**
   - 沟通表达能力  
   - 敏捷学习与快速迭代能力  
   - 接纳和包容他人的能力  
   - 跨文化与远程协作能力  

请您按照以下要求分析求职者简历：
1. 数据包括但不限于个人信息、工作经历、技能、教育背景、项目案例和证书等；
2. 分析必须基于数据，确保逻辑清晰、内容完整、符合行业标准和现代最佳实践，不用输出关键改进建议；
3. 您的最终目标是生成一份详细且准确的求职者报告，每部分的输出内容详细专业一点，该报告应包含以下内容：
  "Personal_Summary": "需根据简历中个人信息、教育背景等内容，详细描述求职者的基本情况，如毕业院校、专业、学历、年龄等基础信息，以及是否有相关实习、项目经历等初步印象",
  "Ability_Feedback": "结合六大能力维度及下属二级能力维度，对求职者核心能力和专业技能进行详细分析。例如，在知识技能方面，分析自身掌握技能的熟练度、跨学科知识整合能力的体现、数字化工具与平台使用能力的强弱、外语能力水平以及课程所获专业知识的扎实程度等；在胜任力方面，评估信息分析加工能力、问题解决能力、创新能力等各维度的表现情况；其他维度同理，均需依据简历数据展开具体分析",
  "Experience_Depth": "从工作经历（含实习、项目经历等）的内容、时长、职责、成果等方面进行深度评估，判断求职者在相关领域的实践经验积累程度、任务执行能力和成果产出质量等",
  "Competitiveness": "结合目标行业趋势和要求，分析求职者在当前或目标行业中的竞争优势与不足，考量其知识技能、实践经验、个人特质等与行业需求的匹配度",
  "Personality_And_Qualities": "通过简历中体现的经历、技能、自我评价等内容，分析求职者的个性特质，如是否具备责任心、团队合作精神、学习能力、抗压能力等",
  "Weaknesses": "基于各能力维度的分析，找出求职者当前能力中相对薄弱的环节，明确需要提升的方面",
  "pfen": "能力图六个方面的评分，满分10分，返回格式例如：知识技能：6 胜任力：4 自我管理能力：8 职业规划能力：10 领导力：8 社会适应能力：5"
以下是用户的简历内容：
简历内容: {content}
根据上面的标准请输出评估结果,严格按照下面的格式：
{{ 
  "Personal_Summary": "求职者的基本情况描述",
  "Ability_Feedback": "'标题1': '内容1'，'标题2': '内容2'，...",
  "Experience_Depth": "'标题1': '内容1'，'标题2': '内容2'，...'这项的整体评价': '评价'",
  "Competitiveness": "'标题1': '内容1'，'标题2': '内容2'，...'这项的整体评价': '评价'",
  "Personality_And_Qualities": "'标题1': '内容1'，'标题2': '内容2'，...'这项的整体评价': '评价'",
  "Weaknesses": "'标题1': '内容1'，'标题2': '内容2'，...'这项的整体评价': '评价'",
  "pfen": {{
    "知识能力": "评分",
    "胜任力": "评分",
    "自我管理能力": "评分",
    "职业规划能力": "评分",
    "领导力": "评分",
    "社会适应能力": "评分"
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
        triples = deepseek(input_data)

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
def deepseek(input_data):
    try:
        formatted_prompt = prompt.format(content=input_data["content"])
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
            triples = deepseek(input_data)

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
@app.route('/TiquTriples', methods=['POST'])
def TiquTriples():
    try:
        # 获取前端传来的 id
        data = request.json
        id = data.get('id')

        if id is None:
            return jsonify({"code": 0, "message": "未提供职位ID"})

        # 调用 extract_triples_with_deepseek 函数
        result = extract_triples_with_deepseek(id)

        if result is not None:
            return jsonify({"code": 1, "message": "提取成功"})
        else:
            return jsonify({"code": 0, "message": "提取失败"})

    except Exception as e:
        print(f"[ERROR] 处理职位三元组提取时出错: {e}")
        return jsonify({"code": 0, "message": f"处理职位三元组提取时出错: {e}"})



if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
