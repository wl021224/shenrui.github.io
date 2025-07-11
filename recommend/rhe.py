# 融合推荐
import pymysql
import pandas as pd
from collections import defaultdict
from get_zhiwei import CalculateSimilarity

# MySQL 数据库连接配置
def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="abc123",
        database="recruit",
        charset="utf8mb4"
    )

# 从数据库中获取协同过滤推荐结果
def get_collaborative_filtering_results():
    conn = get_db_connection()
    query = "SELECT user_id, job_id, interest_score FROM user_recommendations"
    df = pd.read_sql(query, conn)
    conn.close()
    return df

# 从get_zhiwei.py中获取知识图谱推荐结果
def get_knowledge_graph_results(cf_df):
    caculatesimilarity = CalculateSimilarity()
    caculatesimilarity.add_dict('data/zhiwei1/工作.txt', '工作')

    kg_recommendations = defaultdict(list)
    for job_id in cf_df['job_id'].unique():
        similar_jobs = caculatesimilarity.get_similar_jobs(str(job_id), topk=5)
        for similar_job, similarity_score in similar_jobs:
            kg_recommendations[int(job_id)].append((int(similar_job), similarity_score))

    return kg_recommendations

# 融合推荐结果
def merge_recommendations(cf_df, kg_recommendations, alpha, top_k):
    # 初始化用户推荐结果字典
    user_recommendations = defaultdict(list)

    # 按用户分组处理协同过滤结果
    for user_id, user_cf_group in cf_df.groupby('user_id'):
        print(f"\nProcessing user: {user_id}")

        # 构建协同过滤推荐结果字典
        cf_recommendations = dict(zip(user_cf_group['job_id'], user_cf_group['interest_score']))
        print(f"Collaborative Filtering Recommendations for user {user_id}: {cf_recommendations}")

        # 初始化合并后的推荐结果字典
        all_recommendations = defaultdict(float)
        # 合并协同过滤推荐结果
        for job_id, score in cf_recommendations.items():
            all_recommendations[job_id] += alpha * score
            # 合并知识图谱推荐结果
            for similar_job_id, similarity_score in kg_recommendations.get(job_id, []):
                all_recommendations[similar_job_id] += (1 - alpha) * (similarity_score)

        print(f"Combined Recommendations before sorting for user {user_id}: {dict(all_recommendations)}")

        # 对合并后的推荐结果进行排序并取前 top_k 个
        sorted_recommendations = sorted(all_recommendations.items(), key=lambda x: x[1], reverse=True)[:top_k]
        user_recommendations[user_id] = sorted_recommendations

        print(f"Top {top_k} Merged Recommendations for user {user_id}: {sorted_recommendations}")

    return user_recommendations

# 插入融合后的推荐结果到数据库
def insert_merged_recommendations_to_db(user_recommendations):
    conn = get_db_connection()
    cursor = conn.cursor()

    # 清空表中的所有记录
    cursor.execute("DELETE FROM merged_user_recommendations")
    conn.commit()

    # 插入新的推荐结果
    for user_id, recommendations in user_recommendations.items():
        for job_id, score in recommendations:
            cursor.execute("""
                INSERT INTO merged_user_recommendations (user_id, job_id, merged_score)
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE
                merged_score = VALUES(merged_score)
            """, (user_id, job_id, score))

    conn.commit()
    cursor.close()
    conn.close()


# 主函数
def main():
    # 获取协同过滤推荐结果
    cf_df = get_collaborative_filtering_results()

    # 获取知识图谱推荐结果
    kg_recommendations = get_knowledge_graph_results(cf_df)

    top_k = 6
    # 已知最佳权重因子为 0.4
    best_alpha = 0.3

    # 使用最佳权重因子融合推荐结果
    user_recommendations = merge_recommendations(cf_df, kg_recommendations, best_alpha, top_k)

    # 插入融合后的推荐结果到数据库
    insert_merged_recommendations_to_db(user_recommendations)

    print(f"使用的最佳权重因子: {best_alpha}")

if __name__ == "__main__":
    main()
