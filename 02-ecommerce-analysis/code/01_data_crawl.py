import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from utils import get_data_raw_path

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36 Edg/145.0.0.0",
    "Accept-Language": "zh-CN,zh;q=0.9"
}

product_data = []

# 定义要爬取的页面列表（多个分类页面）
urls = [
    "https://webscraper.io/test-sites/e-commerce/allinone",
    "https://webscraper.io/test-sites/e-commerce/allinone/computers/laptops",
    "https://webscraper.io/test-sites/e-commerce/allinone/computers/tablets",
]

print("开始爬取电商商品数据...")
print(f"计划爬取 {len(urls)} 个页面\n")

for page_idx, url in enumerate(urls, 1):
    try:
        print(f"[{page_idx}/{len(urls)}] 正在爬取: {url}")
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        products = soup.find_all('div', class_='thumbnail')
        
        if not products:
            print(f"  ⚠ 未找到商品，跳过此页面")
            continue
        
        for product in products:
            try:
                # 提取多维度字段
                name_elem = product.find('a', class_='title')
                price_elem = product.find('h4', class_='price')
                desc_elem = product.find('p', class_='description')
                
                if not name_elem or not price_elem:
                    continue
                
                name = name_elem.text.strip()
                price_text = price_elem.text.replace('$', '').replace(',', '')
                
                # 处理价格格式
                try:
                    price = float(price_text)
                except ValueError:
                    continue
                
                description = desc_elem.text.strip() if desc_elem else ""
                rating = len(product.find_all('span', class_='glyphicon glyphicon-star'))
                
                # 获取分类信息
                category_elem = product.find('div', class_='caption')
                if category_elem:
                    h3_elem = category_elem.find_previous('h3')
                    category = h3_elem.text.strip() if h3_elem else "未知分类"
                else:
                    category = "未知分类"
                
                product_data.append({
                    'product_name': name,
                    'category': category,
                    'price': price,
                    'rating': rating,
                    'description': description
                })
            except Exception as e:
                print(f"  解析商品时出错: {e}")
                continue
        
        print(f"  ✓ 本页爬取到 {len(products)} 个商品")
        
        # 随机延迟，避免请求过快
        if page_idx < len(urls):
            delay = random.uniform(1, 2)
            print(f"  等待 {delay:.1f} 秒...\n")
            time.sleep(delay)
    
    except Exception as e:
        print(f"  ✗ 爬取失败: {e}\n")
        continue

# 保存数据
if len(product_data) == 0:
    print("\n警告：未爬取到任何数据，请检查网络连接或网站结构")
    exit(1)

# 转换为 DataFrame
df = pd.DataFrame(product_data)
before_dedup = len(df)

# 去重（基于商品名称）
df = df.drop_duplicates(subset=['product_name'], keep='first')
after_dedup = len(df)

if before_dedup != after_dedup:
    print(f"\n去重: {before_dedup} -> {after_dedup} 条数据")
save_path = os.path.join(get_data_raw_path(), "图书电商爬取数据.csv")
df.to_csv(save_path, index=False, encoding='utf-8-sig')

print(f"\n{'='*50}")
print(f"爬取完成！")
print(f"共 {len(df)} 条数据")
print(f"已保存到: {save_path}")
print(f"{'='*50}")
