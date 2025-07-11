# chuli/shujuchuli.py
import pandas as pd
import re
import os
from tqdm import tqdm  # 导入进度条库

# ============ 函数部分 ============

# 提取三元组，头实体是职位 id
def extract_triples(output_dir, df):
    triples_list = []

    # 正则表达式，提取三元组
    triple_pattern = r'\(([^,]+),\s*([^,]+),\s*([^)]+)\)'

    print("提取三元组中...")
    for index, row in tqdm(df.iterrows(), total=len(df)):
        triples = row['triples']
        row_id = row['id']

        matches = re.findall(triple_pattern, triples)
        for match in matches:
            _, relationship, tail = match
            triple = f"{row_id}\t{tail}\t{relationship}"
            triples_list.append(triple)

    with open(os.path.join(output_dir, 'triple.txt'), 'w', encoding='utf-8') as f:
        for triple in triples_list:
            f.write(f"{triple}\n")
    print("三元组数据已保存到 triple.txt")


# 提取关系并保存到 relation2id.txt
def extract_relationships(output_dir):
    relationship_mapping = {}
    relationship_counter = 0
    triple_file = os.path.join(output_dir, 'triple.txt')

    # 正则表达式，提取关系
    print("提取关系中...")
    with open(triple_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    for line in tqdm(lines):
        parts = line.strip().split('\t')
        if len(parts) == 3:
            relationship = parts[2]
            if relationship not in relationship_mapping:
                relationship_mapping[relationship] = relationship_counter
                relationship_counter += 1

    with open(os.path.join(output_dir, 'relation2id.txt'), 'w', encoding='utf-8') as f:
        for relationship, relationship_id in relationship_mapping.items():
            f.write(f"{relationship}\t{relationship_id}\n")
    print("关系映射已保存到 relation2id.txt")


# 提取全部实体并保存到 entity2id.txt
def extract_entities(output_dir):
    entity_mapping = {}
    entity_counter = 0
    triple_file = os.path.join(output_dir, 'triple.txt')

    print("提取实体中...")
    with open(triple_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    for line in tqdm(lines):
        parts = line.strip().split('\t')
        if len(parts) == 3:
            head, tail = parts[0], parts[1]
            for entity in [head, tail]:
                if entity not in entity_mapping:
                    entity_mapping[entity] = entity_counter
                    entity_counter += 1

    with open(os.path.join(output_dir, 'entity2id.txt'), 'w', encoding='utf-8') as f:
        for entity, entity_id in entity_mapping.items():
            f.write(f"{entity}\t{entity_id}\n")
    print("实体映射已保存到 entity2id.txt")


# 提取头实体并保存到 工作.txt
def extract_head_entities(output_dir):
    head_entities = set()
    triple_file = os.path.join(output_dir, 'triple.txt')

    print("提取头实体中...")
    with open(triple_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    for line in tqdm(lines):
        parts = line.strip().split('\t')
        if len(parts) == 3:
            head_entities.add(parts[0])

    with open(os.path.join(output_dir, '工作.txt'), 'w', encoding='utf-8') as f:
        for head in sorted(head_entities):
            f.write(f"{head}\n")
    print("头实体已保存到 工作.txt")


# 提取 id 和职位名称并保存到 keyjobs.txt
def extract_keyjobs(output_dir, df):
    print("提取职位映射中...")
    with open(os.path.join(output_dir, 'keyjobs.txt'), 'w', encoding='utf-8') as f:
        for index, row in tqdm(df.iterrows(), total=len(df)):
            f.write(f"{row['id']}\t{row['job']}\n")
    print("职位映射已保存到 keyjobs.txt")


# ============ 主程序部分 ============

def process_data():
    output_dir = 'data/zhiwei1'
    data_file = 'data/newdata4.csv'

    # 确保保存路径存在
    os.makedirs(output_dir, exist_ok=True)

    # 读取 newdata4.csv 文件
    try:
        df = pd.read_csv(data_file)
        print(f"成功读取 {data_file}")
    except Exception as e:
        print(f"[ERROR] 读取 {data_file} 时发生错误: {e}")
        return

    # 执行各个步骤
    try:
        extract_triples(output_dir, df)
    except Exception as e:
        print(f"[ERROR] 提取三元组时发生错误: {e}")
        return

    try:
        extract_relationships(output_dir)
    except Exception as e:
        print(f"[ERROR] 提取关系时发生错误: {e}")
        return

    try:
        extract_entities(output_dir)
    except Exception as e:
        print(f"[ERROR] 提取实体时发生错误: {e}")
        return

    try:
        extract_head_entities(output_dir)
    except Exception as e:
        print(f"[ERROR] 提取头实体时发生错误: {e}")
        return

    try:
        extract_keyjobs(output_dir, df)
    except Exception as e:
        print(f"[ERROR] 提取职位映射时发生错误: {e}")
        return

    print("\n所有处理完成！")


def main():
    process_data()


if __name__ == "__main__":
    main()
