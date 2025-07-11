#定时器
import subprocess
import time

def run_periodic_tasks():
    while True:
        # 依次运行 xtglMysql.py 和 rhe.py
        try:
            print("Running xtglMysql.py...")
            subprocess.run(['python', 'xtglMysql.py'], check=True)
            print("xtglMysql.py completed successfully.")
        except Exception as e:
            print(f"[ERROR] xtglMysql.py 运行失败: {e}")

        try:
            print("Running rhe.py...")
            subprocess.run(['python', 'rhe.py'], check=True)
            print("rhe.py completed successfully.")
        except Exception as e:
            print(f"[ERROR] rhe.py 运行失败: {e}")

        # 每 5 分钟再次运行
        time.sleep(300)

if __name__ == '__main__':
    run_periodic_tasks()
