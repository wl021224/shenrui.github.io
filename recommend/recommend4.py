# -*- coding: utf-8 -*-
import pandas as pd
import subprocess

from chuli.shujuchuli import process_data
from get_zhiwei import CalculateSimilarity
import pymysql

# 文件路径配置
data_file = 'data/newdata4.csv'
output_dir = 'data/zhiwei1'
main_script = 'Main.py'

# 连接 MySQL 数据库
def connect_db():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='abc123',
        database='recruit',
        charset='utf8mb4'
    )

def add_data_to_csv(userId, triples):
    # 读取数据文件
    df = pd.read_csv(data_file)

    # 生成新的 ID
    new_id = df['id'].max() + 1

    # 创建新行
    new_row = pd.DataFrame({
        'id': [new_id],
        'job': [userId],
        'triples': [triples]
    })

    # 追加到 CSV
    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv(data_file, index=False, encoding='utf-8-sig')
    print(f"成功追加数据：ID = {new_id}, 用户名 = {userId}")

    return new_id

def remove_data_from_csv(data_id):
    # 读取数据文件
    df = pd.read_csv(data_file)

    # 删除指定 ID 的行
    df = df[df['id'] != data_id]

    # 保存回 CSV
    df.to_csv(data_file, index=False, encoding='utf-8-sig')
    print(f"成功删除 ID = {data_id} 的数据")

def train_model():
    print("调用 Main.py 进行模型训练...")
    subprocess.run(['python', main_script], check=True)

def recommend_jobs(new_id):
    caculatesimilarity = CalculateSimilarity()
    caculatesimilarity.add_dict(f'{output_dir}/工作.txt', '工作')
    id = str(new_id)
    similar_jobs = caculatesimilarity.get_similar_jobs(id, topk=6)

    # 提取每个 job 字典中的 job[0] 并保存到 rec 列表中
    rec = [job[0] for job in similar_jobs]

    return rec

def save_recommendation_to_db(userId, recommendation):
    try:
        # 将 recommendation 列表转换为字符串
        recommendation_str = ','.join(recommendation)

        conn = connect_db()
        cursor = conn.cursor()

        # 更新数据库的用户记录，确保我们只更新已经存在的记录
        query = """
        UPDATE user 
        SET rec = %s 
        WHERE user_id = %s
        """
        cursor.execute(query, (recommendation_str, userId))

        # 提交更新
        conn.commit()

        # 检查是否有记录被更新
        if cursor.rowcount == 0:
            print(f"[WARNING] 用户 {userId} 不存在，插入新的记录。")
            # 如果没有记录被更新，插入新的记录
            query_insert = """
            INSERT INTO user (user_id, rec) 
            VALUES (%s, %s)
            """
            cursor.execute(query_insert, (userId, recommendation_str))
            conn.commit()

        cursor.close()
        conn.close()
        return True
    except Exception as e:
        print(f"[ERROR] 数据库操作失败: {e}")
        return False


# 从数据库获取职位信息并写入 CSV 文件
def fetch_and_save_positions_to_csv():
    try:
        # 连接数据库
        conn = connect_db()
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 查询 position 表中的数据
        query = """
        SELECT 
            id, 
            company, 
            title AS job, 
            salary, 
            education, 
            description, 
            hiring_manager, 
            address, 
            triples 
        FROM 
            position
        WHERE 
            checking = 1 
            AND is_delete = 0 
            AND status = 1
            AND triples IS NOT NULL 
            AND triples != ''
        """
        cursor.execute(query)
        positions = cursor.fetchall()

        # 将查询结果转换为 DataFrame
        df = pd.DataFrame(positions)

        # 将 DataFrame 写入 CSV 文件，包含列名
        df.to_csv(data_file, index=False, encoding='utf-8-sig')
        print(f"成功将职位信息保存到 {data_file}")

    except Exception as e:
        print(f"[ERROR] 获取职位信息并保存到 CSV 文件时发生错误: {e}")

    finally:
        if conn:
            conn.close()


# 定义推荐函数
def recommend(userId, triples):
    # 先从数据库获取职位信息并保存到 CSV 文件
    fetch_and_save_positions_to_csv()

    if not userId or not triples:
        print("必须提供用户名和处理后的三元组")
        return {"code": 0, "message": "必须提供用户名和处理后的三元组"}

    try:
        # 追加数据到 CSV 并获取新 ID
        new_id = add_data_to_csv(userId, triples)

        # 处理数据
        process_data()

        # 训练模型
        train_model()

        # 推荐职位
        recommendation = recommend_jobs(new_id)

        # 保存推荐结果到数据库
        save_success = save_recommendation_to_db(userId, recommendation)

        # 推荐后再删除追加的数据
        remove_data_from_csv(new_id)

        # 处理数据
        process_data()

        # 训练模型
        train_model()

        if save_success:
            recommendation_str = ','.join(map(str, recommendation))
            # 返回推荐的职位信息
            return {"code": 1, "message": "成功", "recommendation": recommendation_str}
        else:
            return {"code": 0, "message": "数据库保存失败"}

    except Exception as e:
        print(f"[ERROR] 推荐过程中发生错误: {e}")
        # 若发生错误，确保删除数据，避免影响
        remove_data_from_csv(new_id)
        return {"code": 0, "message": f"推荐过程中发生错误: {e}"}

