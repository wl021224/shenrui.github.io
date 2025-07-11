import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

def load_data(file_path):
    """
    从 CSV 文件加载数据
    """
    ratings_matrix = pd.read_csv(file_path, index_col=0)
    ratings_matrix = ratings_matrix.fillna(0)  # 填充空值为0
    return ratings_matrix

def compute_user_similarity(user_index, sparse_matrix, user_ids):
    """
    计算目标用户与其他用户的余弦相似度，并输出与其他用户的相似度
    """
    cosine_similarities = cosine_similarity(sparse_matrix[user_index], sparse_matrix)
    user_id = user_ids[user_index]
    print(f"User {user_id} Similarities with other users:")
    for i, similarity in enumerate(cosine_similarities[0]):
        if i != user_index:  # 忽略与自己的相似度
            other_user_id = user_ids[i]
            print(f"User {user_id} vs User {other_user_id}: {similarity:.4f}")
    return cosine_similarities[0]  # 只返回与目标用户的相似度

def calculate_all_user_similarities(sparse_matrix, user_ids):
    """
    计算所有用户之间的相似度，单线程计算
    """
    user_count = sparse_matrix.shape[0]
    all_user_similarities = np.zeros((user_count, user_count))

    # 对每个用户计算与其他所有用户的相似度
    for i in range(user_count):
        all_user_similarities[i] = compute_user_similarity(i, sparse_matrix, user_ids)

    return all_user_similarities

def predict_ratings(user, ratings_matrix, user_similarity_df, sparse_matrix, k=3):
    """
    根据用户相似度预测目标用户对职位的兴趣度
    """
    if user not in user_similarity_df.index:
        print(f"用户 {user} 不存在")
        return {}

    similar_users = user_similarity_df[user].sort_values(ascending=False).iloc[1:k + 1].index  # 获取与目标用户最相似的K个用户
    positions = ratings_matrix.columns  # 获取所有职位
    predicted_ratings = {}  # 用于存储预测的兴趣度

    for position in positions:
        N_i_users = ratings_matrix[ratings_matrix[position] != 0].index  # 获取对该职位评分的所有用户集合

        weighted_sum = 0
        similarity_sum = 0
        for similar_user in similar_users:
            if similar_user in N_i_users:  # 只考虑那些对该职位有评分的相似用户
                weighted_sum += user_similarity_df[user][similar_user] * ratings_matrix.loc[similar_user, position]
                similarity_sum += user_similarity_df[user][similar_user]

        if similarity_sum != 0:
            print(f"User {user} - Position: {position}, Weighted Sum: {weighted_sum:.4f}")
            print(f"User {user} - Position: {position}, Similarity Sum: {similarity_sum:.4f}")
            predicted_ratings[position] = weighted_sum / similarity_sum  # 计算加权兴趣度
        else:
            predicted_ratings[position] = 0  # 如果没有相似用户的评分，则预测为0

        # 打印每个职位的预测兴趣度
        print(f"User {user} - Position: {position}, Predicted Interest: {predicted_ratings[position]:.4f}")

    return predicted_ratings

def get_job_name_from_id(position_id):
    """
    根据职位 id 获取职位名称
    """
    positions_details = pd.read_csv('data/data11_allu8 2.csv')  # 假设文件名是 positions_details.csv
    job_name = positions_details.loc[positions_details['id'] == position_id, 'job'].values[0]
    return job_name

def recommend_top_k(user, ratings_matrix, user_similarity_df, sparse_matrix, k=3, m=5):
    """
    获取Top-K推荐职位，输出职位编号、职位名称及兴趣度
    """
    predictions = predict_ratings(user, ratings_matrix, user_similarity_df, sparse_matrix, k)

    # 按兴趣度对职位进行排序，选择前 m 个职位
    top_m_positions = sorted(predictions.items(), key=lambda x: x[1], reverse=True)[:m]

    # 将职位 ID 转换为职位名称
    recommended_jobs = []
    for position, interest in top_m_positions:
        # 直接使用 position 作为 position_id
        position_id = position
        job_name = get_job_name_from_id(position_id)
        recommended_jobs.append((position_id, job_name, interest))  # 返回职位ID、职位名称和兴趣度

    return recommended_jobs
