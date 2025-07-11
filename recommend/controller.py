import subprocess
from flask import Flask, request, jsonify
import pymysql
from pymysql.err import Error
from recommend4 import recommend  # 导入 recommend 函数
from trans import run_full_pipeline

app = Flask(__name__)

# 配置MySQL数据库连接
db_config = {
    'host': 'localhost',       # 数据库主机地址
    'user': 'root',          # 数据库用户名
    'password': 'abc123',      # 数据库密码
    'database': 'recruit'           # 数据库名称
}

def create_connection():
    """ 创建数据库连接 """
    try:
        connection = pymysql.connect(**db_config)
        return connection
    except Error as e:
        print(f"数据库连接失败: {e}")
        return None

def connect_db():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='abc123',
        database='recruit',
        charset='utf8mb4'
    )

@app.route('/add_interest', methods=['POST'])
def add_interest():
    data = request.json
    user_id = data.get('user_id')
    job_id = data.get('job_id')

    if not user_id or not job_id:
        return jsonify({"message": "user_id和job_id不能为空"}), 400

    connection = create_connection()
    if not connection:
        return jsonify({"message": "数据库连接失败"}), 500

    try:
        with connection.cursor() as cursor:
            # 检查记录是否存在
            query = "SELECT interest FROM xtgl WHERE user_id = %s AND job_id = %s"
            cursor.execute(query, (user_id, job_id))
            result = cursor.fetchone()

            if result:
                # 记录存在，更新 interest + 1，但不超过5
                interest = result[0]
                if interest < 5:
                    interest += 1
                    update_query = "UPDATE xtgl SET interest = %s WHERE user_id = %s AND job_id = %s"
                    cursor.execute(update_query, (interest, user_id, job_id))
                else:
                    return jsonify({"message": "interest 已经达到最大值5"}), 200
            else:
                # 记录不存在，插入新记录并设置 interest 为 1
                insert_query = "INSERT INTO xtgl (user_id, job_id, interest) VALUES (%s, %s, 1)"
                cursor.execute(insert_query, (user_id, job_id))

        connection.commit()
        return jsonify({"message": "操作成功"}), 200

    except Error as e:
        print(f"数据库操作失败: {e}")
        return jsonify({"message": "数据库操作失败"}), 500

    finally:
        if connection:
            connection.close()

@app.route('/update_interest', methods=['POST'])
def update_interest():
    data = request.json
    user_id = data.get('user_id')
    job_id = data.get('job_id')
    action = data.get('action')  # 'interested' 或 'not_interested'

    if not user_id or not job_id or not action:
        return jsonify({"message": "user_id, job_id和action不能为空"}), 400

    connection = create_connection()
    if not connection:
        return jsonify({"message": "数据库连接失败"}), 500

    try:
        with connection.cursor() as cursor:
            # 检查记录是否存在
            query = "SELECT interest FROM xtgl WHERE user_id = %s AND job_id = %s"
            cursor.execute(query, (user_id, job_id))
            result = cursor.fetchone()

            if result:
                # 记录存在，更新或删除记录
                interest = result[0]
                if action == 'interested':
                    interest += 5
                    update_query = "UPDATE xtgl SET interest = %s WHERE user_id = %s AND job_id = %s"
                    cursor.execute(update_query, (interest, user_id, job_id))
                elif action == 'not_interested':
                    delete_query = "DELETE FROM xtgl WHERE user_id = %s AND job_id = %s"
                    cursor.execute(delete_query, (user_id, job_id))
                else:
                    return jsonify({"message": "无效的action值"}), 400
            else:
                # 记录不存在，插入新记录并设置interest为10
                if action == 'interested':
                    insert_query = "INSERT INTO xtgl (user_id, job_id, interest) VALUES (%s, %s, 10)"
                    cursor.execute(insert_query, (user_id, job_id))
                elif action == 'not_interested':
                    # 如果记录不存在且用户点击“不感兴趣”，则无需操作
                    return jsonify({"message": "记录不存在"}), 200
                else:
                    return jsonify({"message": "无效的action值"}), 400

        connection.commit()
        return jsonify({"message": "更新成功"}), 200

    except Error as e:
        print(f"数据库操作失败: {e}")
        return jsonify({"message": "数据库操作失败"}), 500

    finally:
        if connection:
            connection.close()

@app.route('/recommend', methods=['POST'])
def recommend_endpoint():
    data = request.get_json()
    user_id = data.get('user_id')
    triples = data.get('triples')

    if not user_id or not triples:
        return jsonify({"code": 0, "message": "必须提供用户名和处理后的三元组"})

    try:
        # 调用 recommend4.py 中的 recommend 函数
        result = recommend(user_id, triples)

        return jsonify(result)

    except Exception as e:
        print(f"[ERROR] 推荐过程中发生错误: {e}")
        return jsonify({"code": 0, "message": f"推荐过程中发生错误: {e}"})

@app.route('/train_model', methods=['POST'])
def train_model_endpoint():
    try:
        # 调用 run_full_pipeline 函数
        run_full_pipeline()

        return jsonify({"message": "trans.py 脚本运行成功"}), 200

    except Exception as e:
        print(f"[ERROR] trans.py 脚本运行失败: {e}")
        return jsonify({"message": f"trans.py 脚本运行失败: {e}"}), 500

def get_jobs_by_user_id(user_id):
    connection = create_connection()
    if not connection:
        return None

    try:
        with connection.cursor(pymysql.cursors.DictCursor) as cursor:
            query = """
            SELECT job_id, merged_score
            FROM merged_user_recommendations
            WHERE user_id = %s
            ORDER BY merged_score DESC
            """
            cursor.execute(query, (user_id,))
            results = cursor.fetchall()

        return results

    except Error as e:
        print(f"数据库查询失败: {e}")
        return None

    finally:
        if connection:
            connection.close()

def get_positions_by_job_ids(job_ids):
    if not job_ids:
        return []

    connection = create_connection()
    if not connection:
        return []

    try:
        with connection.cursor(pymysql.cursors.DictCursor) as cursor:
            placeholders = ', '.join(['%s'] * len(job_ids))
            query = f"""
            SELECT id, company, title, salary, education, description, hiring_manager, last_active, address
            FROM position
            WHERE id IN ({placeholders})
            """
            cursor.execute(query, job_ids)
            results = cursor.fetchall()

        return results

    except Error as e:
        print(f"数据库查询失败: {e}")
        return []

    finally:
        if connection:
            connection.close()

def get_rec_by_user_id(user_id):
    connection = create_connection()
    if not connection:
        return None, None

    try:
        with connection.cursor(pymysql.cursors.DictCursor) as cursor:
            query = """
            SELECT rec, tri
            FROM user
            WHERE user_id = %s
            """
            cursor.execute(query, (user_id,))
            result = cursor.fetchone()

        if result:
            rec = result.get('rec')
            tri = result.get('tri')
            return rec, tri
        else:
            return None, None

    except Error as e:
        print(f"数据库查询失败: {e}")
        return None, None

    finally:
        if connection:
            connection.close()

@app.route('/get_job', methods=['POST'])
def get_job():
    data = request.get_json()
    user_id = data.get('user_id')

    if not user_id:
        return jsonify({"code": 0, "message": "必须提供用户ID"}), 400

    try:
        # 获取用户推荐的职位
        jobs = get_jobs_by_user_id(user_id)

        if jobs is None:
            return jsonify({"code": 0, "message": "数据库查询失败"}), 500

        # 提取 job_id 列表
        job_ids = [job['job_id'] for job in jobs]

        # 获取职位信息
        positions = get_positions_by_job_ids(job_ids)

        return jsonify({"code": 1, "message": "成功", "positions": positions})

    except Exception as e:
        print(f"[ERROR] 获取职位过程中发生错误: {e}")
        return jsonify({"code": 0, "message": f"获取职位过程中发生错误: {e}"}), 500

@app.route('/get_rec', methods=['POST'])
def get_rec():
    data = request.get_json()
    user_id = data.get('user_id')

    if not user_id:
        return jsonify({"code": 0, "message": "必须提供用户ID"}), 400

    try:
        # 获取用户的推荐职位和 tri 字段
        rec, tri = get_rec_by_user_id(user_id)

        if rec:
            # 提取 job_id 列表
            job_ids = rec.split(',')

            # 获取职位信息
            positions = get_positions_by_job_ids(job_ids)

            return jsonify({"code": 1, "message": "成功", "positions": positions})
        elif tri:
            # 如果 rec 为空且 tri 不为空，调用 recommend 函数
            print("[INFO] tri 不为空，调用 recommend 函数")
            result = recommend(user_id, tri)
            if result['code'] == 1:
                rec = result['recommendation']
                print(f"[INFO] recommend 函数返回的 rec: {rec}")
                if rec:
                    # 确保 rec 是字符串
                    if isinstance(rec, list):
                        rec = ','.join(rec)
                    # 提取 job_id 列表
                    job_ids = rec.split(',')

                    # 获取职位信息
                    positions = get_positions_by_job_ids(job_ids)

                    return jsonify({"code": 1, "message": "成功", "positions": positions})
                else:
                    return jsonify({"code": 0, "message": "还未推荐"}), 200
            else:
                return jsonify({"code": 0, "message": result['message']}), result['code']
        else:
            return jsonify({"code": 0, "message": "还未推荐"}), 200

    except Exception as e:
        print(f"[ERROR] 获取推荐职位过程中发生错误: {e}")
        return jsonify({"code": 0, "message": f"获取推荐职位过程中发生错误: {e}"}), 500

if __name__ == '__main__':
    # 启动 Flask 应用
    app.run(host='0.0.0.0', port=5001, debug=True)
