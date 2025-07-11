# 测试协同过滤算法

import pandas as pd
from xtgl import recommend_top_k, calculate_all_user_similarities
from scipy.sparse import csr_matrix
import pymysql
from pymysql.err import Error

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

def load_data_from_db():
    """ 从数据库加载数据 """
    connection = create_connection()
    if not connection:
        print("数据库连接失败")
        return None, None

    try:
        with connection.cursor() as cursor:
            # 读取 keyjobs 表中的所有职位 ID
            query_positions = "SELECT id FROM keyjobs"
            cursor.execute(query_positions)
            positions = cursor.fetchall()
            position_ids = [position[0] for position in positions]

            # 读取 xtgl 表中的用户对职位的评分数据
            query_ratings = "SELECT user_id, job_id, interest FROM xtgl"
            cursor.execute(query_ratings)
            ratings = cursor.fetchall()

            # 构建用户-职位评分矩阵
            ratings_matrix = pd.DataFrame(ratings, columns=['user_id', 'job_id', 'interest'])
            ratings_matrix['user_id'] = ratings_matrix['user_id'].astype(int)  # 确保 user_id 是整数类型
            ratings_matrix['job_id'] = ratings_matrix['job_id'].astype(int)    # 确保 job_id 是整数类型
            ratings_matrix = ratings_matrix.pivot(index='user_id', columns='job_id', values='interest').fillna(0)

            # 确保所有职位 ID 都在评分矩阵中
            for position_id in position_ids:
                if position_id not in ratings_matrix.columns:
                    ratings_matrix[position_id] = 0

            # 重新索引评分矩阵，确保所有用户和职位都在矩阵中
            ratings_matrix = ratings_matrix.reindex(columns=position_ids, fill_value=0)

        # 获取实际的 user_id 列表
        user_ids = ratings_matrix.index.tolist()

        return ratings_matrix, position_ids, user_ids

    except Error as e:
        print(f"数据库操作失败: {e}")
        return None, None, None

    finally:
        if connection:
            connection.close()

# 读取数据
ratings_matrix, position_ids, user_ids = load_data_from_db()

if ratings_matrix is not None and position_ids is not None and user_ids is not None:
    # 将用户-职位评分矩阵转换为稀疏矩阵形式
    sparse_matrix = csr_matrix(ratings_matrix.values)

    # 计算所有用户之间的相似度矩阵（单线程）
    user_similarity = calculate_all_user_similarities(sparse_matrix, user_ids)

    # 将相似度矩阵转换为DataFrame, 相似度表
    user_similarity_df = pd.DataFrame(user_similarity, index=ratings_matrix.index, columns=ratings_matrix.index)

    # 获取User15的职位兴趣度预测
    user_id = 15  # 确保 user_id 是整数类型
    if user_id in user_similarity_df.index:
        top_m_positions = recommend_top_k(user_id, ratings_matrix, user_similarity_df, sparse_matrix, k=3, m=5)

        # 输出目标用户对每个职位的预测兴趣度
        for position_id, job, interest in top_m_positions:
            print(f"Recommended Job ID: {position_id}, Job: {job}, Predicted Interest: {interest:.4f}")
    else:
        print(f"用户 {user_id} 不存在")
else:
    print("无法加载数据")
