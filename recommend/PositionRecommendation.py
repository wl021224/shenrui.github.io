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
        :param dict_name: 这类实体的名字，在以后用于关系抽取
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

    def load_job_mapping(self, file_path):
        """
        读取职位ID和职位名称的映射
        :param file_path: keyJobs.txt 文件路径
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f.readlines():
                parts = line.strip().split(' ', 1)
                if len(parts) == 2:
                    job_id, job_name = parts
                    self.job_mapping[job_id] = job_name

    def _get_data(self, path):
        relation_dict = {}  # 用来存放关系和关系ID
        entity_dict = {}  # 用来存放实体和实体ID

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

    def main(self, topk):
        sess = tf.Session()
        config = Config()
        saver = tf.train.import_meta_graph('模型保存路径/zhiwei/TransH/model.ckpt.meta')
        saver.restore(sess, tf.train.latest_checkpoint("模型保存路径/zhiwei/TransH"))
        ent_embedding = sess.run('ent_embedding:0')  # 实体向量矩阵
        rel_embedding = sess.run('rel_embedding:0')  # 关系向量矩阵
        relation_dict, entity_dict = self._get_data(config.flie_path)

        max_similarity = 0
        max_similarity_tuple = []

        for k1, v1 in entity_dict.items():
            k1_label = None
            for dict in self.dict_list:
                if k1 == dict[0]:
                    k1_label = dict[1]  # 找到该实体所在标签的名字
                    break
            if k1_label != '工作':
                continue

            similarity_topk = defaultdict(lambda: 0)
            for k2, v2 in entity_dict.items():
                if k1 != k2 and k2 in self.dict_dict[k1_label]:
                    vector1 = ent_embedding[v1]
                    vector2 = ent_embedding[v2]
                    distance = self._calculate_distance(vector1, vector2)
                    similarity_topk[k2] = distance

            # 按相似度排序
            similarity_topk = sorted(similarity_topk.items(), key=lambda x: x[1], reverse=True)

            if similarity_topk[0][1] == 0:
                print(k1, '没有找到相同实体标签内的相近实体')
                continue

            if similarity_topk[0][1] > max_similarity:
                max_similarity = similarity_topk[0][1]
                max_similarity_tuple = [k1, similarity_topk[0][0]]

            # 输出相似的职位名称和相似度
            print(f"{self.job_mapping.get(k1, k1)} 所属实体类别是{k1_label}, 和他最相似的实体是:")
            for i in range(topk):
                similar_id = similarity_topk[i][0]
                similar_name = self.job_mapping.get(similar_id, similar_id)
                similarity_score = similarity_topk[i][1]
                print(f"\t{similar_name} (相似度: {similarity_score:.2f})")
            print("\n\n")

        print('在数据中最大的相似度是{}'.format(max_similarity))
        print('在数据中最相似的两个本体是{}'.format('、'.join(max_similarity_tuple)))

if __name__ == '__main__':
    caculatesimilarity = CalculateSimilarity()
    caculatesimilarity.add_dict('./data/工作.txt', '工作')
    caculatesimilarity.load_job_mapping('./data/keyJobs.txt')  # 加载职位ID和职位名称的映射
    caculatesimilarity.main(topk=5)
