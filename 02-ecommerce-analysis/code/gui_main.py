"""
电商用户行为分析系统 - 桌面GUI控制程序
简约风格界面，支持一键运行全部脚本或单独执行
"""
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import subprocess
import sys
import os
import threading
from datetime import datetime


class AnalysisGUI:
    """电商用户行为分析系统 GUI 主窗口"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("电商用户行为分析系统")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # 设置窗口图标和样式
        self.setup_style()
        
        # 脚本配置
        self.scripts = [
            {"name": "01_数据爬取", "file": "01_data_crawl.py", "desc": "爬取电商商品数据"},
            {"name": "02_数据模拟", "file": "02_data_simulate.py", "desc": "生成模拟用户行为数据"},
            {"name": "03_数据预处理", "file": "03_data_preprocess.py", "desc": "清洗和标准化数据"},
            {"name": "04_流量分析", "file": "04_traffic_analysis.py", "desc": "PV/UV趋势和时段分析"},
            {"name": "05_漏斗分析", "file": "05_funnel_analysis.py", "desc": "用户转化漏斗分析"},
            {"name": "06_RFM分析", "file": "06_rfm_analysis.py", "desc": "用户价值分层分析"},
            {"name": "07_Web展示", "file": "07_web_display.py", "desc": "启动Web可视化界面"},
        ]
        
        # 创建界面
        self.create_widgets()
        
        # 运行状态
        self.is_running = False
        self.process = None
        
    def setup_style(self):
        """设置界面样式"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # 自定义样式
        style.configure('Title.TLabel', 
                       font=('Microsoft YaHei UI', 16, 'bold'),
                       foreground='#2c3e50')
        
        style.configure('Subtitle.TLabel',
                       font=('Microsoft YaHei UI', 9),
                       foreground='#7f8c8d')
        
        style.configure('Run.TButton',
                       font=('Microsoft YaHei UI', 10),
                       padding=10)
        
        style.configure('Status.TLabel',
                       font=('Microsoft YaHei UI', 9),
                       foreground='#27ae60')
        
    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # 标题区域
        title_frame = ttk.Frame(main_frame)
        title_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 20))
        
        title_label = ttk.Label(title_frame, text="电商用户行为分析系统", 
                               style='Title.TLabel')
        title_label.pack(side=tk.LEFT)
        
        subtitle_label = ttk.Label(title_frame, text="数据驱动的用户行为洞察与商业决策支持",
                                  style='Subtitle.TLabel')
        subtitle_label.pack(side=tk.LEFT, padx=(20, 0), pady=(5, 0))
        
        # 脚本选择区域
        script_frame = ttk.LabelFrame(main_frame, text="分析模块", padding="15")
        script_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        script_frame.columnconfigure(0, weight=1)
        
        # 创建脚本复选框
        self.script_vars = {}
        checkbox_frame = ttk.Frame(script_frame)
        checkbox_frame.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        for i, script in enumerate(self.scripts):
            var = tk.BooleanVar(value=True)
            self.script_vars[script['file']] = var
            
            cb = ttk.Checkbutton(checkbox_frame, 
                                text=f"{script['name']} - {script['desc']}",
                                variable=var)
            cb.grid(row=i//2, column=i%2, sticky=tk.W, pady=5, padx=5)
        
        # 按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        button_frame.columnconfigure(0, weight=1)
        
        btn_container = ttk.Frame(button_frame)
        btn_container.pack(anchor=tk.CENTER)
        
        # 运行全部按钮
        self.run_all_btn = ttk.Button(btn_container, text="▶ 运行全部模块",
                                     command=self.run_all_scripts,
                                     style='Run.TButton')
        self.run_all_btn.pack(side=tk.LEFT, padx=5)
        
        # 运行选中按钮
        self.run_selected_btn = ttk.Button(btn_container, text="▶ 运行选中模块",
                                          command=self.run_selected_scripts,
                                          style='Run.TButton')
        self.run_selected_btn.pack(side=tk.LEFT, padx=5)
        
        # 停止按钮
        self.stop_btn = ttk.Button(btn_container, text="⏹ 停止",
                                  command=self.stop_execution,
                                  style='Run.TButton',
                                  state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        # 打开Web界面按钮
        web_btn = ttk.Button(btn_container, text="🌐 打开Web界面",
                            command=self.open_web_interface,
                            style='Run.TButton')
        web_btn.pack(side=tk.LEFT, padx=5)
        
        # 日志输出区域
        log_frame = ttk.LabelFrame(main_frame, text="运行日志", padding="10")
        log_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        # 创建滚动文本框
        self.log_text = scrolledtext.ScrolledText(log_frame, 
                                                  wrap=tk.WORD,
                                                  height=15,
                                                  font=('Consolas', 9),
                                                  bg='#fafafa',
                                                  fg='#333',
                                                  insertbackground='#333')
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 状态栏
        status_frame = ttk.Frame(main_frame)
        status_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(15, 0))
        
        self.status_label = ttk.Label(status_frame, text="● 就绪",
                                     style='Status.TLabel')
        self.status_label.pack(side=tk.LEFT)
        
        self.progress_label = ttk.Label(status_frame, text="",
                                       style='Subtitle.TLabel')
        self.progress_label.pack(side=tk.RIGHT)
        
    def log_message(self, message, level="INFO"):
        """添加日志消息"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # 设置颜色
        if level == "ERROR":
            color = "#e74c3c"
        elif level == "SUCCESS":
            color = "#27ae60"
        elif level == "WARNING":
            color = "#f39c12"
        else:
            color = "#333"
        
        # 插入带颜色的文本
        self.log_text.insert(tk.END, f"[{timestamp}] ", "timestamp")
        self.log_text.insert(tk.END, f"{level}: ", level.lower())
        self.log_text.insert(tk.END, f"{message}\n", level.lower())
        
        # 滚动到底部
        self.log_text.see(tk.END)
        
        # 更新界面
        self.root.update_idletasks()
        
    def run_script(self, script_file):
        """运行单个脚本"""
        try:
            script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), script_file)
            
            if not os.path.exists(script_path):
                self.log_message(f"脚本文件不存在: {script_file}", "ERROR")
                return False
            
            self.log_message(f"开始执行: {script_file}")
            
            # 运行脚本
            self.process = subprocess.Popen(
                [sys.executable, script_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding='utf-8',
                errors='ignore'
            )
            
            # 实时读取输出
            for line in iter(self.process.stdout.readline, ''):
                if line:
                    self.log_message(line.strip())
            
            # 等待完成
            self.process.wait()
            
            if self.process.returncode == 0:
                self.log_message(f"执行成功: {script_file}", "SUCCESS")
                return True
            else:
                self.log_message(f"执行失败: {script_file} (返回码: {self.process.returncode})", "ERROR")
                return False
                
        except Exception as e:
            self.log_message(f"执行异常: {str(e)}", "ERROR")
            return False
    
    def run_all_scripts(self):
        """运行所有脚本"""
        self.run_scripts([s['file'] for s in self.scripts])
    
    def run_selected_scripts(self):
        """运行选中的脚本"""
        selected = [file for file, var in self.script_vars.items() if var.get()]
        
        if not selected:
            messagebox.showwarning("警告", "请至少选择一个模块！")
            return
        
        self.run_scripts(selected)
    
    def run_scripts(self, script_files):
        """运行脚本列表"""
        if self.is_running:
            messagebox.showwarning("警告", "已有任务正在运行！")
            return
        
        self.is_running = True
        self.update_button_state()
        
        # 在新线程中运行
        thread = threading.Thread(target=self._execute_scripts, args=(script_files,))
        thread.daemon = True
        thread.start()
    
    def _execute_scripts(self, script_files):
        """在线程中执行脚本"""
        total = len(script_files)
        success_count = 0
        
        self.log_message(f"开始执行 {total} 个模块...", "INFO")
        
        for i, script_file in enumerate(script_files, 1):
            if not self.is_running:
                self.log_message("执行已停止", "WARNING")
                break
            
            # 更新进度
            self.root.after(0, lambda s=i, t=total: self.update_progress(s, t))
            
            # 运行脚本
            if self.run_script(script_file):
                success_count += 1
            
            # 如果不是最后一个脚本，暂停一下
            if i < total and self.is_running:
                self.root.after(0, lambda: self.log_message("-" * 50))
        
        # 完成
        self.is_running = False
        self.root.after(0, self.on_execution_complete, success_count, total)
    
    def update_progress(self, current, total):
        """更新进度显示"""
        self.progress_label.config(text=f"进度: {current}/{total}")
    
    def on_execution_complete(self, success_count, total):
        """执行完成回调"""
        self.update_button_state()
        self.progress_label.config(text="")
        
        if success_count == total:
            self.log_message(f"✓ 全部完成！成功执行 {success_count}/{total} 个模块", "SUCCESS")
            self.status_label.config(text="● 完成")
            messagebox.showinfo("完成", f"所有模块执行成功！\n成功: {success_count}/{total}")
        else:
            self.log_message(f"⚠ 执行完成，成功: {success_count}/{total}", "WARNING")
            self.status_label.config(text="● 部分完成")
            messagebox.showwarning("完成", f"部分模块执行失败\n成功: {success_count}/{total}")
    
    def stop_execution(self):
        """停止执行"""
        if self.process and self.process.poll() is None:
            self.process.terminate()
            self.log_message("正在停止当前脚本...", "WARNING")
        
        self.is_running = False
        self.update_button_state()
        self.progress_label.config(text="")
        self.status_label.config(text="● 已停止")
        self.log_message("执行已停止", "WARNING")
    
    def update_button_state(self):
        """更新按钮状态"""
        if self.is_running:
            self.run_all_btn.config(state=tk.DISABLED)
            self.run_selected_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
        else:
            self.run_all_btn.config(state=tk.NORMAL)
            self.run_selected_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
    
    def open_web_interface(self):
        """打开Web界面"""
        try:
            import webbrowser
            webbrowser.open('http://127.0.0.1:5000')
            self.log_message("已在浏览器中打开Web界面", "SUCCESS")
        except Exception as e:
            self.log_message(f"打开Web界面失败: {str(e)}", "ERROR")
            messagebox.showerror("错误", f"无法打开Web界面:\n{str(e)}")


def main():
    """主函数"""
    root = tk.Tk()
    app = AnalysisGUI(root)
    
    # 居中显示窗口
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'+{x}+{y}')
    
    root.mainloop()


if __name__ == '__main__':
    main()
