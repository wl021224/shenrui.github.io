#计算两个实体之间的相似度

import tensorflow as tf
import numpy as np

class CalculateSimilarity(object):
    def __init__(self):
        self.entity_dict = {}  # 用来存放实体和实体ID
        self.relation_dict = {}  # 用来存放关系和关系ID
        self.entity_embedding = None  # 用来存放实体的低维向量
        self.relation_embedding = None  # 用来存放关系的低维向量

    def load_model(self, model_path):
        """
        加载训练好的TransH模型
        :param model_path: 模型路径（不包含.ckpt后缀）
        """
        # 加载图结构
        sess = tf.Session()
        saver = tf.train.import_meta_graph(model_path + '/model.ckpt.meta')  # 加载元图
        saver.restore(sess, tf.train.latest_checkpoint(model_path))  # 恢复模型

        # 获取嵌入向量
        self.entity_embedding = sess.run('ent_embedding:0')  # 实体嵌入向量
        self.relation_embedding = sess.run('rel_embedding:0')  # 关系嵌入向量

        # 获取实体和关系的字典
        self.entity_dict = self.load_entity_dict('data/zhiwei/entity2id.txt')
        self.relation_dict = self.load_relation_dict('data/zhiwei/relation2id.txt')

        return sess

    def load_entity_dict(self, entity_file):
        """
        从文件加载实体字典
        :param entity_file: 实体文件路径
        :return: 实体字典
        """
        entity_dict = {}
        with open(entity_file, 'r', encoding='utf-8') as f:
            for line in f.readlines():
                entity, entity_id = line.strip().split('\t')
                entity_dict[entity] = int(entity_id)
        return entity_dict

    def load_relation_dict(self, relation_file):
        """
        从文件加载关系字典
        :param relation_file: 关系文件路径
        :return: 关系字典
        """
        relation_dict = {}
        with open(relation_file, 'r', encoding='utf-8') as f:
            for line in f.readlines():
                relation, relation_id = line.strip().split('\t')
                relation_dict[relation] = int(relation_id)
        return relation_dict

    def cosine_similarity(self, vec1, vec2):
        """
        计算两个向量之间的余弦相似度
        :param vec1: 向量1
        :param vec2: 向量2
        :return: 余弦相似度
        """
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        return dot_product / (norm1 * norm2)

    def calculate_entity_similarity(self, entity1, entity2):
        """
        计算两个实体之间的相似度
        :param entity1: 实体1
        :param entity2: 实体2
        :return: 实体相似度
        """
        # 获取实体ID
        entity_id1 = self.entity_dict.get(entity1)
        entity_id2 = self.entity_dict.get(entity2)

        if entity_id1 is not None and entity_id2 is not None:
            # 获取实体的向量表示
            vec1 = self.entity_embedding[entity_id1]
            vec2 = self.entity_embedding[entity_id2]
            # 计算余弦相似度
            return self.cosine_similarity(vec1, vec2)
        else:
            print(f"实体 {entity1} 或 {entity2} 不存在于字典中")
            return None


if __name__ == "__main__":
    # 创建对象
    calc_sim = CalculateSimilarity()

    # 加载训练好的模型
    model_path = '模型保存路径/zhiwei1/TransH'  # 模型的路径
    calc_sim.load_model(model_path)

    # 计算两个实体之间的相似度
    entity1 = 'Java前端开发工程师'  # 替换为你自己感兴趣的实体
    entity2 = 'web前端工程师'  # 替换为你自己感兴趣的实体
    similarity = calc_sim.calculate_entity_similarity(entity1, entity2)

    if similarity is not None:
        print(f"实体 {entity1} 和 实体 {entity2} 的相似度是: {similarity:.4f}")
