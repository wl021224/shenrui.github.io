import tensorflow as tf
from config import Config
import numpy as np
from collections import defaultdict
import os

class CalculateSimilarity(object):
    def __init__(self):
        self.dict_list = []  # 用来存储所有的实体名称
        self.dict_dict = defaultdict(list)  # 用来查找对应的标签在内的所有实体
        self.job_mapping = {}  # 用来存储职位ID到职位名称的映射

    def add_dict(self, file_dict, dict_name):
        """
        构建字典
        :param file_dict: 字典数据文件名，其中每一行为一个实体 元素是【实体，类别】
        :param name: 这类实体的名字，在以后用于关系抽取
        :return:
        """
        A = []
        B = []
        with open(file_dict, 'r', encoding='utf-8') as f:
            for i in f.readlines():
                if i.strip() != '':
                    A.append([i.strip(), dict_name])
                    B.append(i.strip())
        A.sort(key=lambda x: len(x), reverse=True)
        self.dict_dict[dict_name].extend(B)
        self.dict_list.extend(A)

    def _get_data(self, path):
        relation_dict = {}  # 用来存放关系和关系ID，每个元素是 关系：关系ID
        entity_dict = {}  # 用来存放实体和实体ID，每个元素是 实体：实体ID

        path_list = []
        for file in os.listdir(path):
            file_path = os.path.join(path, file)
            path_list.append(file_path)
        print('输入的文件夹内共有文件：', ' '.join(path_list))

        for i in path_list:
            if 'relation2id.txt' in i:
                relation2id_path = i
            elif 'entity2id.txt' in i:
                entity2id_path = i
            elif 'triple.txt' in i:
                triple_path = i

        try:
            with open(relation2id_path, 'r', encoding='utf-8') as f:
                a = f.readlines()
                for i in a:
                    relation_dict[i.strip().split('\t')[0]] = int(i.strip().split('\t')[1])
        except:
            print('文件夹内没有relation2id.txt，\nrelation2id.txt每一行是:关系\\t关系id')

        try:
            with open(entity2id_path, 'r', encoding='utf-8') as f:
                a = f.readlines()
                for i in a:
                    entity_dict[i.strip().split('\t')[0]] = int(i.strip().split('\t')[1])
        except:
            print('文件夹内没有entity2id.txt，\nentity2id.txt文件每一行是:实体\\t实体id')

        return relation_dict, entity_dict

    def _calculate_distance(self, vector1, vector2):
        cosine_distance = np.dot(vector1, vector2) / (np.linalg.norm(vector1) * (np.linalg.norm(vector2)))  # 余弦夹角
        return cosine_distance

    def get_similar_jobs(self, target_job, topk=5):
        """
        计算指定职位的相似职位
        :param target_job: 目标职位名称
        :param topk: 返回最相似的k个职位
        :return: 返回一个列表，包含 (相似职位名称, 相似度) 的元组
        """
        sess = tf.Session()
        config = Config()
        saver = tf.train.import_meta_graph('模型保存路径/zhiwei1/TransH/model.ckpt.meta')
        saver.restore(sess, tf.train.latest_checkpoint("模型保存路径/zhiwei1/TransH"))
        ent_embedding = sess.run('ent_embedding:0')  # 经过表征学习得到的实体向量矩阵，每一行是一个实体
        rel_embedding = sess.run('rel_embedding:0')  # 经过表征学习得到的关系向量矩阵，每一行是一个关系

        # 获取数据字典
        relation_dict, entity_dict = self._get_data(config.flie_path)

        # 获取目标职位的实体ID
        target_job_id = entity_dict.get(target_job)
        if target_job_id is None:
            print(f"职位 '{target_job}' 不在实体字典中！")
            return []

        target_job_vector = ent_embedding[target_job_id]

        similarity_topk = defaultdict(lambda: 0)
        for job, job_id in entity_dict.items():
            if job != target_job:
                # 确保该职位属于"工作"标签
                job_label = None
                for dict_item in self.dict_list:
                    if job == dict_item[0]:
                        job_label = dict_item[1]
                        break
                if job_label == '工作':  # 只计算属于工作标签的职位
                    job_vector = ent_embedding[job_id]
                    distance = self._calculate_distance(target_job_vector, job_vector)
                    similarity_topk[job] = distance

        # 排序，找到最相似的职位
        similarity_topk = sorted(similarity_topk.items(), key=lambda x: x[1], reverse=True)

        # 返回最相似的职位及其相似度
        return similarity_topk[:topk]

if __name__ == '__main__':
    caculatesimilarity = CalculateSimilarity()
    caculatesimilarity.add_dict('data/zhiwei1/工作.txt', '工作')

    # 输入你想查询的职位名称
    target_job = "1"  # 举例：查询“软件工程师”的相似职位
    similar_jobs = caculatesimilarity.get_similar_jobs(target_job, topk=6)
    for job, score in similar_jobs:
        print(f"\t{job} (相似度: {score:.4f})")
