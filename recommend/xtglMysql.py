import pandas as pd
import pymysql
from xtgl import recommend_top_k, calculate_all_user_similarities
from scipy.sparse import csr_matrix
from pymysql.err import Error

# MySQL 数据库连接配置
def get_db_connection():
    return pymysql.connect(
        host="localhost",       # 数据库主机地址
        user="root",            # MySQL 用户名
        password="abc123",      # MySQL 密码
        database="recruit",     # 数据库名称
        charset="utf8mb4"       # 字符集设置
    )

# 从数据库加载数据
def load_data_from_db():
    """ 从数据库加载数据 """
    connection = get_db_connection()
    if not connection:
        print("数据库连接失败")
        return None, None, None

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

# 插入推荐结果到数据库
def insert_recommendations_to_db(user_id, recommendations):
    db_connection = get_db_connection()
    cursor = db_connection.cursor()

    # 清空该用户在表中的所有记录
    cursor.execute("DELETE FROM user_recommendations WHERE user_id = %s", (user_id,))
    db_connection.commit()

    # 插入每个推荐结果，忽略 job_name
    for position_id, _, interest_score in recommendations[:6]:  # 只取前5个推荐职位
        cursor.execute("""
            INSERT INTO user_recommendations (user_id, job_id, interest_score)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE
            interest_score = VALUES(interest_score)
        """, (user_id, position_id, interest_score))

    # 提交事务并关闭连接
    db_connection.commit()
    cursor.close()
    db_connection.close()

# 测试协同过滤算法并将推荐结果存入数据库
def main():
    # 读取数据
    ratings_matrix, position_ids, user_ids = load_data_from_db()

    if ratings_matrix is not None and position_ids is not None and user_ids is not None:
        # 将用户-职位评分矩阵转换为稀疏矩阵形式
        sparse_matrix = csr_matrix(ratings_matrix.values)

        # 计算所有用户之间的相似度矩阵（单线程）
        user_similarity = calculate_all_user_similarities(sparse_matrix, user_ids)

        # 将相似度矩阵转换为DataFrame, 相似度表
        user_similarity_df = pd.DataFrame(user_similarity, index=ratings_matrix.index, columns=ratings_matrix.index)

        # 获取所有在 xtgl 表中有交互记录的用户ID
        all_user_ids = ratings_matrix.index.tolist()

        # 为每个用户获取推荐并将结果存入数据库
        for user_id in all_user_ids:
            top_m_positions = recommend_top_k(user_id, ratings_matrix, user_similarity_df, sparse_matrix, k=3, m=6)

            # 将推荐结果存入数据库
            insert_recommendations_to_db(user_id, top_m_positions)
    else:
        print("无法加载数据")

if __name__ == "__main__":
    main()
