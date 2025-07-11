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
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f.readlines():
                parts = line.strip().split(' ', 1)
                if len(parts) == 2:
                    job_id, job_name = parts
                    self.job_mapping[job_id] = job_name

    def _get_data(self, path):
        relation_dict = {}
        entity_dict = {}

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
            print('没有找到 relation2id.txt 文件')

        try:
            with open(entity2id_path, 'r', encoding='utf-8') as f:
                a = f.readlines()
                for i in a:
                    entity_dict[i.strip().split('\t')[0]] = int(i.strip().split('\t')[1])
        except:
            print('没有找到 entity2id.txt 文件')

        return relation_dict, entity_dict

    def _calculate_distance(self, vector1, vector2):
        return np.dot(vector1, vector2) / (np.linalg.norm(vector1) * np.linalg.norm(vector2))

    def main(self, target_job_id, topk):
        sess = tf.Session()
        config = Config()
        saver = tf.train.import_meta_graph('模型保存路径/zhiwei1/TransH/model.ckpt.meta')
        saver.restore(sess, tf.train.latest_checkpoint("模型保存路径/zhiwei1/TransH"))
        ent_embedding = sess.run('ent_embedding:0')
        relation_dict, entity_dict = self._get_data(config.flie_path)

        target_job_label = None
        for dict in self.dict_list:
            if self.job_mapping[target_job_id] == dict[0]:
                target_job_label = dict[1]
                break

        if target_job_label != '工作':
            print(f"职位ID {target_job_id} 不是工作实体")
            return

        similarity_topk = defaultdict(lambda: 0)
        target_job_embedding = ent_embedding[entity_dict[self.job_mapping[target_job_id]]]
        for k2, v2 in entity_dict.items():
            if k2 != self.job_mapping[target_job_id] and k2 in self.dict_dict[target_job_label]:
                vector2 = ent_embedding[v2]
                distance = self._calculate_distance(target_job_embedding, vector2)
                similarity_topk[k2] = distance

        similarity_topk = sorted(similarity_topk.items(), key=lambda x: x[1], reverse=True)

        if similarity_topk[0][1] == 0:
            print(f"{self.job_mapping.get(target_job_id, target_job_id)} 没有找到相近实体")
            return

        print(f"{self.job_mapping.get(target_job_id, target_job_id)} 所属实体类别是{target_job_label}, 和他最相似的实体是:")
        for i in range(topk):
            similar_id = similarity_topk[i][0]
            similarity_score = similarity_topk[i][1]
            print(f"\t{similar_id} (相似度: {similarity_score:.4f})")

        # 关闭 TensorFlow 会话
        sess.close()

if __name__ == '__main__':
    caculatesimilarity = CalculateSimilarity()
    caculatesimilarity.add_dict('./data/zhiwei1/工作.txt', '工作')
    caculatesimilarity.load_job_mapping('./data/zhiwei1/keyJobs.txt')
    caculatesimilarity.main(target_job_id='1', topk=5)
