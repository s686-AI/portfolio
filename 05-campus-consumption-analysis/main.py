import os
import sys
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(BASE_DIR, "src"))

from data_process.clean_data import run_clean
from database.db_init import init_db
from analyze.analyze_core import run_analyze
from visualize.draw_charts import run_visual

def main():
    logging.info("系统启动")
    run_clean()
    init_db()
    run_analyze()
    run_visual()
    logging.info("全部完成！")

if __name__ == "__main__":
    main()