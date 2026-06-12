# src/ui/ui.py
import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(BASE_DIR)

def run():
    os.system(f'python "{os.path.join(BASE_DIR, "main.py")}"')
    messagebox.showinfo("完成","数据分析+图表生成完毕！")

def img():
    os.startfile(os.path.join(BASE_DIR, "output", "images"))

def html():
    os.startfile(os.path.join(BASE_DIR, "index.html"))

root = tk.Tk()
root.title("校园学生消费行为分析系统")
root.geometry("520x400")

tk.Label(root, text="校园学生消费行为分析系统", font=("微软雅黑",18,"bold")).pack(pady=30)
ttk.Button(root, text="开始全流程分析", command=run, width=30).pack(pady=10)
ttk.Button(root, text="打开图表文件夹", command=img, width=30).pack(pady=10)
ttk.Button(root, text="打开HTML分析报告", command=html, width=30).pack(pady=10)
tk.Label(root, text=" 校园学生消费行为分析系统", font=("微软雅黑",11)).pack(side="bottom",pady=20)

root.mainloop()