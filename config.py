# -*- coding: utf-8 -*-
"""
速维电脑报价管理系统 - 配置文件
"""
import os

# 基础路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
IMAGES_DIR = os.path.join(ASSETS_DIR, "images")
ICONS_DIR = os.path.join(ASSETS_DIR, "icons")

# 数据库配置
DATABASE_PATH = os.path.join(DATA_DIR, "suwei.db")

# Excel源文件路径
EXCEL_SOURCE_PATH = os.path.join(BASE_DIR, "速维电脑报价表.xlsx")

# 公司信息
COMPANY_INFO = {
    "name": "龙岩速维电脑",
    "address": "交易城数码广场C-6",
    "phone": "18039808323",
    "sales": "连俊文",
    "business_phone": "18596676887",
    "business_contact": "戴阿梅"
}

# 默认配置
DEFAULT_SETTINGS = {
    "profit_rate": 0.05,  # 默认利润率 5%
    "labor_rate": 0.05,   # 人工费率 5%
    "base_shipping": 35.6,  # 基础运费
    "warranty_years": 3,    # 质保年限
}

# 产品分类
PRODUCT_CATEGORIES = [
    ("cpu", "CPU处理器"),
    ("motherboard", "主板"),
    ("memory", "内存"),
    ("cooler", "散热器"),
    ("ssd", "固态硬盘"),
    ("hdd", "机械硬盘"),
    ("gpu", "显卡"),
    ("keyboard_mouse", "键盘鼠标"),
    ("case", "机箱"),
    ("psu", "电源"),
    ("fan", "风扇"),
    ("monitor", "显示器"),
    ("speaker", "音箱"),
]

# UI配置
UI_CONFIG = {
    "window_title": "速维电脑报价管理系统",
    "window_size": "1400x900",
    "min_width": 1200,
    "min_height": 700,
    "theme": "dark",  # dark, light, system
    "color_theme": "blue",
}

# 确保目录存在
for dir_path in [DATA_DIR, IMAGES_DIR, ICONS_DIR]:
    os.makedirs(dir_path, exist_ok=True)
