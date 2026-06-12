import matplotlib.pyplot as plt
import os

# 解决中文乱码
def set_chinese_font():
    plt.rcParams["font.family"] = ["SimHei", "Microsoft YaHei"]
    plt.rcParams["axes.unicode_minus"] = False

# 获取项目根目录（code文件夹的上一级）
def get_root_path():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def get_data_raw_path():
    path = os.path.join(get_root_path(), "data", "raw")
    if not os.path.exists(path):
        os.makedirs(path)
    return path

def get_data_processed_path():
    path = os.path.join(get_root_path(), "data", "processed")
    if not os.path.exists(path):
        os.makedirs(path)
    return path

def get_figures_path():
    path = os.path.join(get_root_path(), "results", "figures")
    if not os.path.exists(path):
        os.makedirs(path)
    return path

def get_tables_path():
    path = os.path.join(get_root_path(), "results", "tables")
    if not os.path.exists(path):
        os.makedirs(path)
    return path

def get_html_path():
    path = os.path.join(get_root_path(), "results", "html")
    if not os.path.exists(path):
        os.makedirs(path)
    return path