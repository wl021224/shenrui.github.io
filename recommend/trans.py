import subprocess
import pandas as pd
import pymysql

from chuli.shujuchuli import process_data
from recommend4 import connect_db, main_script

data_file = 'data/newdata4.csv'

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
            checking = 0 AND is_delete = 0
        """
        cursor.execute(query)
        positions = cursor.fetchall()

        # 将查询结果转换为 DataFrame
        df = pd.DataFrame(positions)

        # 清空文件内容但保留列名
        with open(data_file, 'w', encoding='utf-8-sig') as f:
            f.write(','.join(df.columns) + '\n')  # 写入列名

        # 将 DataFrame 写入 CSV 文件
        df.to_csv(data_file, mode='a', index=False, header=False, encoding='utf-8-sig')
        print(f"成功将职位信息保存到 {data_file}")

    except Exception as e:
        print(f"[ERROR] 获取职位信息并保存到 CSV 文件时发生错误: {e}")

    finally:
        if conn:
            conn.close()

def train_model():
    print("调用 Main.py 进行模型训练...")
    subprocess.run(['python', main_script], check=True)

def run_full_pipeline():
    # 先从数据库获取职位信息并保存到 CSV 文件
    fetch_and_save_positions_to_csv()
    # 先运行 shujuchuli.py
    process_data()
    # 再运行 main.py
    train_model()

def main():
    run_full_pipeline()

if __name__ == "__main__":
    main()
