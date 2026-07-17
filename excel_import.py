# -*- coding: utf-8 -*-
"""
Excel数据导入脚本
将原始Excel报价表数据导入SQLite数据库
"""
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import EXCEL_SOURCE_PATH
from database.db_manager import DatabaseManager
from database.models import Product, RentalPrice


def parse_price(value) -> float:
    """解析价格值，处理各种异常情况"""
    if pd.isna(value) or value is None:
        return 0.0
    if isinstance(value, (int, float)):
        return float(value)
    # 处理字符串价格
    value_str = str(value).strip()
    if value_str in ['', '/', 'NaN', '***', 'nan']:
        return 0.0
    # 尝试提取数字
    try:
        # 移除非数字字符（保留小数点）
        cleaned = ''.join(c for c in value_str if c.isdigit() or c == '.')
        if cleaned:
            return float(cleaned)
    except:
        pass
    return 0.0


def import_products_from_database_sheet(db: DatabaseManager, excel_path: str):
    """从'数据库（价格维护）'工作表导入产品数据"""
    print("正在导入产品数据...")
    
    df = pd.read_excel(excel_path, sheet_name='数据库（价格维护）')
    
    # 定义列映射关系 - 根据实际Excel结构
    # 列结构: CPU, 价格, 主板, 价格, 内存, 价格, 散热器, 价格, ...
    
    category_mappings = [
        ('cpu', 'CPU', 'Unnamed: 1'),
        ('motherboard', '主板', 'Unnamed: 3'),
        ('memory', '内存', 'Unnamed: 5'),
        ('cooler', '散热器', '价格'),
        ('ssd', '固态硬盘', 'Unnamed: 9'),
        ('hdd', '机械硬盘', 'Unnamed: 11'),
        ('gpu', '显卡', '价格.1'),
        ('keyboard_mouse', '键盘鼠标', '价格.2'),
        ('case', '机箱', '价格.3'),
        ('psu', '电源', '价格.4'),
        ('fan', '风扇', '价格.5'),
        ('monitor', '显示器', '价格.6'),
        ('speaker', '音箱', '音箱价格'),
    ]
    
    count = 0
    
    # CPU - 列0是名称，列1是价格
    for idx, row in df.iterrows():
        if idx == 0:  # 跳过标题行
            continue
        
        # CPU
        name = row.iloc[0] if not pd.isna(row.iloc[0]) else None
        if name and str(name).strip() and str(name).strip() != '型号':
            price = parse_price(row.iloc[1])
            product = Product(
                category='cpu',
                name=str(name).strip(),
                spec='',
                price_1month=price,
                price_1year=price,
                cost=price * 0.9 if price > 0 else 0
            )
            db.add_product(product)
            count += 1
        
        # 主板 - 列2是名称，列3是价格
        name = row.iloc[2] if len(row) > 2 and not pd.isna(row.iloc[2]) else None
        if name and str(name).strip() and str(name).strip() not in ['型号', '技嘉/华硕/微星H61M  9新']:
            price = parse_price(row.iloc[3] if len(row) > 3 else 0)
            # 检查是否已经是标题行的数据
            name_str = str(name).strip()
            if '技嘉' in name_str or '华硕' in name_str or '微星' in name_str or '科脑' in name_str or '华南' in name_str or 'X79' in name_str or 'X99' in name_str:
                product = Product(
                    category='motherboard',
                    name=name_str,
                    spec='',
                    price_1month=price,
                    price_1year=price,
                    cost=price * 0.9 if price > 0 else 0
                )
                db.add_product(product)
                count += 1
        
        # 内存 - 列4是名称，列5是价格
        name = row.iloc[4] if len(row) > 4 and not pd.isna(row.iloc[4]) else None
        if name and str(name).strip() and '型号' not in str(name):
            price = parse_price(row.iloc[5] if len(row) > 5 else 0)
            name_str = str(name).strip()
            if 'DDR' in name_str or '金' in name_str or '士顿' in name_str:
                product = Product(
                    category='memory',
                    name=name_str,
                    spec='',
                    price_1month=price,
                    price_1year=price,
                    cost=price * 0.9 if price > 0 else 0
                )
                db.add_product(product)
                count += 1
        
        # 散热器 - 列6是名称，列7是价格
        name = row.iloc[6] if len(row) > 6 and not pd.isna(row.iloc[6]) else None
        if name and str(name).strip() and '散热' not in str(name)[:3]:
            price = parse_price(row.iloc[7] if len(row) > 7 else 0)
            name_str = str(name).strip()
            if name_str and price > 0:
                product = Product(
                    category='cooler',
                    name=name_str,
                    spec='',
                    price_1month=price,
                    price_1year=price,
                    cost=price * 0.9 if price > 0 else 0
                )
                db.add_product(product)
                count += 1
        
        # 固态硬盘 - 列8是名称，列9是价格
        name = row.iloc[8] if len(row) > 8 and not pd.isna(row.iloc[8]) else None
        if name and str(name).strip() and '型号' not in str(name):
            price = parse_price(row.iloc[9] if len(row) > 9 else 0)
            name_str = str(name).strip()
            if ('G' in name_str or 'TB' in name_str or '固态' in name_str or 'NVME' in name_str or 'SSD' in name_str.upper()) and price > 0:
                product = Product(
                    category='ssd',
                    name=name_str,
                    spec='',
                    price_1month=price,
                    price_1year=price,
                    cost=price * 0.9 if price > 0 else 0
                )
                db.add_product(product)
                count += 1
        
        # 机械硬盘 - 列10是名称，列11是价格
        name = row.iloc[10] if len(row) > 10 and not pd.isna(row.iloc[10]) else None
        if name and str(name).strip() and '机械' not in str(name)[:3]:
            price = parse_price(row.iloc[11] if len(row) > 11 else 0)
            name_str = str(name).strip()
            if ('TB' in name_str or 'WD' in name_str or 'ST' in name_str) and price > 0:
                product = Product(
                    category='hdd',
                    name=name_str,
                    spec='',
                    price_1month=price,
                    price_1year=price,
                    cost=price * 0.9 if price > 0 else 0
                )
                db.add_product(product)
                count += 1
        
        # 显卡 - 列12是名称，列13是价格
        name = row.iloc[12] if len(row) > 12 and not pd.isna(row.iloc[12]) else None
        if name and str(name).strip() and '显卡' not in str(name)[:3]:
            price = parse_price(row.iloc[13] if len(row) > 13 else 0)
            name_str = str(name).strip()
            if price > 0 and ('华硕' in name_str or '七彩虹' in name_str or '索泰' in name_str or 'GTX' in name_str or 'RTX' in name_str or 'AMD' in name_str):
                product = Product(
                    category='gpu',
                    name=name_str,
                    spec='',
                    price_1month=price,
                    price_1year=price,
                    cost=price * 0.9 if price > 0 else 0
                )
                db.add_product(product)
                count += 1
        
        # 键盘鼠标 - 列14是名称，列15是价格
        name = row.iloc[14] if len(row) > 14 and not pd.isna(row.iloc[14]) else None
        if name and str(name).strip():
            price = parse_price(row.iloc[15] if len(row) > 15 else 0)
            name_str = str(name).strip()
            if price > 0 and name_str not in ['键盘鼠标']:
                product = Product(
                    category='keyboard_mouse',
                    name=name_str,
                    spec='',
                    price_1month=price,
                    price_1year=price,
                    cost=price * 0.9 if price > 0 else 0
                )
                db.add_product(product)
                count += 1
        
        # 机箱 - 列16是名称，列17是价格
        name = row.iloc[16] if len(row) > 16 and not pd.isna(row.iloc[16]) else None
        if name and str(name).strip():
            price = parse_price(row.iloc[17] if len(row) > 17 else 0)
            name_str = str(name).strip()
            if price > 0 and name_str not in ['机箱']:
                product = Product(
                    category='case',
                    name=name_str,
                    spec='',
                    price_1month=price,
                    price_1year=price,
                    cost=price * 0.9 if price > 0 else 0
                )
                db.add_product(product)
                count += 1
        
        # 电源 - 列18是名称，列19是价格
        name = row.iloc[18] if len(row) > 18 and not pd.isna(row.iloc[18]) else None
        if name and str(name).strip():
            price = parse_price(row.iloc[19] if len(row) > 19 else 0)
            name_str = str(name).strip()
            if price > 0 and '电源' not in name_str[:3] and ('航嘉' in name_str or '长城' in name_str or '额定' in name_str or 'W' in name_str):
                product = Product(
                    category='psu',
                    name=name_str,
                    spec='',
                    price_1month=price,
                    price_1year=price,
                    cost=price * 0.9 if price > 0 else 0
                )
                db.add_product(product)
                count += 1
        
        # 风扇 - 列20是名称，列21是价格
        name = row.iloc[20] if len(row) > 20 and not pd.isna(row.iloc[20]) else None
        if name and str(name).strip():
            price = parse_price(row.iloc[21] if len(row) > 21 else 0)
            name_str = str(name).strip()
            if price > 0 and '风扇' not in name_str[:3]:
                product = Product(
                    category='fan',
                    name=name_str,
                    spec='',
                    price_1month=price,
                    price_1year=price,
                    cost=price * 0.9 if price > 0 else 0
                )
                db.add_product(product)
                count += 1
        
        # 显示器 - 列22是名称，列23是价格
        name = row.iloc[22] if len(row) > 22 and not pd.isna(row.iloc[22]) else None
        if name and str(name).strip():
            price = parse_price(row.iloc[23] if len(row) > 23 else 0)
            name_str = str(name).strip()
            if price > 0 and '显示器' not in name_str[:4] and ('寸' in name_str or 'AOC' in name_str or '康佳' in name_str or '昂达' in name_str):
                product = Product(
                    category='monitor',
                    name=name_str,
                    spec='',
                    price_1month=price,
                    price_1year=price,
                    cost=price * 0.9 if price > 0 else 0
                )
                db.add_product(product)
                count += 1
        
        # 音箱 - 列24是名称，列25是价格
        if len(row) > 24:
            name = row.iloc[24] if not pd.isna(row.iloc[24]) else None
            if name and str(name).strip():
                price = parse_price(row.iloc[25] if len(row) > 25 else 0)
                name_str = str(name).strip()
                if price > 0 and '音箱' not in name_str[:3]:
                    product = Product(
                        category='speaker',
                        name=name_str,
                        spec='',
                        price_1month=price,
                        price_1year=price,
                        cost=price * 0.9 if price > 0 else 0
                    )
                    db.add_product(product)
                    count += 1
    
    print(f"产品数据导入完成，共导入 {count} 条记录")
    return count


def import_rental_prices(db: DatabaseManager, excel_path: str):
    """导入租赁价格数据"""
    print("正在导入租赁价格数据...")
    
    try:
        df = pd.read_excel(excel_path, sheet_name='电脑出租价格表')
        count = 0
        
        for idx, row in df.iterrows():
            if idx < 2:  # 跳过标题行
                continue
            
            config_name = row.iloc[2] if len(row) > 2 and not pd.isna(row.iloc[2]) else None
            if not config_name or not str(config_name).strip():
                continue
            
            config_type = '一体机' if '一体机' in str(row.iloc[1]) else '台式机'
            usage = row.iloc[4] if len(row) > 4 and not pd.isna(row.iloc[4]) else ''
            
            price_1m = parse_price(row.iloc[5] if len(row) > 5 else 0)
            price_3m = parse_price(row.iloc[7] if len(row) > 7 else 0)
            price_6m = parse_price(row.iloc[9] if len(row) > 9 else 0)
            
            if price_1m > 0 or price_3m > 0 or price_6m > 0:
                rental = RentalPrice(
                    config_type=config_type,
                    config_name=str(config_name).strip(),
                    spec='',
                    usage=str(usage).strip() if usage else '',
                    price_1month=price_1m,
                    price_3month=price_3m,
                    price_6month=price_6m
                )
                db.add_rental_price(rental)
                count += 1
        
        print(f"租赁价格导入完成，共导入 {count} 条记录")
        return count
    except Exception as e:
        print(f"导入租赁价格失败: {e}")
        return 0


def run_import(excel_path: str = None):
    """执行数据导入"""
    excel_path = excel_path or EXCEL_SOURCE_PATH
    
    if not os.path.exists(excel_path):
        print(f"Excel文件不存在: {excel_path}")
        return False
    
    print(f"开始从 {excel_path} 导入数据...")
    
    db = DatabaseManager()
    
    # 导入产品数据
    product_count = import_products_from_database_sheet(db, excel_path)
    
    # 导入租赁价格
    rental_count = import_rental_prices(db, excel_path)
    
    print(f"\n导入完成！")
    print(f"- 产品: {product_count} 条")
    print(f"- 租赁价格: {rental_count} 条")
    
    # 显示统计
    stats = db.get_statistics()
    print(f"\n当前数据库统计:")
    print(f"- 产品总数: {stats['product_count']}")
    print(f"- 分类统计: {stats['category_counts']}")
    
    return True


if __name__ == '__main__':
    run_import()
