# -*- coding: utf-8 -*-
"""
报价单导出功能
"""
from datetime import datetime
import os

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import BASE_DIR, COMPANY_INFO
from database.models import Quotation


def export_quotation_image(quotation: Quotation) -> str:
    """
    导出报价单为图片
    返回保存的文件路径
    """
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        raise ImportError("请安装 Pillow 库: pip install Pillow")
    
    # 创建图片
    width = 800
    row_height = 35
    header_height = 120
    footer_height = 100
    item_count = len(quotation.items)
    height = header_height + (item_count + 3) * row_height + footer_height + 150
    
    img = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(img)
    
    # 尝试加载字体
    try:
        # Windows字体
        font_path = "C:/Windows/Fonts/msyh.ttc"
        if os.path.exists(font_path):
            title_font = ImageFont.truetype(font_path, 24)
            header_font = ImageFont.truetype(font_path, 14)
            normal_font = ImageFont.truetype(font_path, 12)
            small_font = ImageFont.truetype(font_path, 10)
        else:
            title_font = ImageFont.load_default()
            header_font = ImageFont.load_default()
            normal_font = ImageFont.load_default()
            small_font = ImageFont.load_default()
    except:
        title_font = ImageFont.load_default()
        header_font = ImageFont.load_default()
        normal_font = ImageFont.load_default()
        small_font = ImageFont.load_default()
    
    y = 20
    
    # 标题
    title = f"{COMPANY_INFO['name']}装机报价"
    draw.text((width//2 - 120, y), title, fill='#1a1a1a', font=title_font)
    y += 40
    
    # 日期
    date_str = datetime.now().strftime("%Y年%m月%d日 %H:%M:%S")
    draw.text((width - 200, y), date_str, fill='#666666', font=small_font)
    y += 25
    
    # 标签信息
    info_text = f"预算: {quotation.budget}    用途: {quotation.usage}    风格: {quotation.style}"
    draw.text((30, y), info_text, fill='#333333', font=normal_font)
    y += 35
    
    # 表格线
    draw.line([(20, y), (width-20, y)], fill='#cccccc', width=1)
    y += 5
    
    # 表头
    headers = ["配件名", "规格", "数量", "单价", "合计"]
    col_widths = [200, 280, 60, 80, 80]
    x = 30
    for i, header in enumerate(headers):
        draw.text((x, y), header, fill='#333333', font=header_font)
        x += col_widths[i]
    y += row_height
    
    # 表格线
    draw.line([(20, y-5), (width-20, y-5)], fill='#eeeeee', width=1)
    
    # 配件列表
    for item in quotation.items:
        x = 30
        draw.text((x, y), item.name[:20], fill='#1a1a1a', font=normal_font)
        x += col_widths[0]
        draw.text((x, y), (item.spec[:25] if item.spec else "-"), fill='#666666', font=normal_font)
        x += col_widths[1]
        draw.text((x, y), str(item.quantity), fill='#1a1a1a', font=normal_font)
        x += col_widths[2]
        draw.text((x, y), f"¥{item.unit_price:.0f}", fill='#1a1a1a', font=normal_font)
        x += col_widths[3]
        draw.text((x, y), f"¥{item.subtotal:.0f}", fill='#10B981', font=normal_font)
        y += row_height
        
        # 行分隔线
        draw.line([(20, y-5), (width-20, y-5)], fill='#f5f5f5', width=1)
    
    y += 10
    draw.line([(20, y), (width-20, y)], fill='#cccccc', width=1)
    y += 15
    
    # 费用汇总
    summary_x = width - 250
    
    draw.text((summary_x, y), f"配件总价:", fill='#666666', font=normal_font)
    draw.text((summary_x + 100, y), f"¥{quotation.total_cost:.0f}", fill='#333333', font=normal_font)
    y += 25
    
    draw.text((summary_x, y), f"利润({int(quotation.profit_rate*100)}%):", fill='#666666', font=normal_font)
    draw.text((summary_x + 100, y), f"¥{quotation.profit:.2f}", fill='#333333', font=normal_font)
    y += 25
    
    draw.text((summary_x, y), f"运费+人工:", fill='#666666', font=normal_font)
    draw.text((summary_x + 100, y), f"¥{quotation.shipping:.2f}", fill='#333333', font=normal_font)
    y += 30
    
    # 最终报价
    draw.line([(summary_x, y), (width-30, y)], fill='#cccccc', width=1)
    y += 10
    draw.text((summary_x, y), f"最终报价:", fill='#1a1a1a', font=header_font)
    draw.text((summary_x + 100, y), f"¥{quotation.final_price:.2f}", fill='#EF4444', font=title_font)
    y += 45
    
    # 质保说明
    warranty_text = "包邮+三年质保+装机+系统（龙岩发货）"
    draw.text((30, y), warranty_text, fill='#666666', font=normal_font)
    y += 25
    
    draw.text((30, y), "随行就市，涨跌不补，订单以当天为准", fill='#999999', font=small_font)
    y += 35
    
    # 联系信息
    draw.line([(20, y), (width-20, y)], fill='#eeeeee', width=1)
    y += 15
    
    contact_text = f"地址: {COMPANY_INFO['address']}    电话: {COMPANY_INFO['phone']}({COMPANY_INFO['sales']})"
    draw.text((30, y), contact_text, fill='#666666', font=small_font)
    
    # 保存图片
    export_dir = os.path.join(BASE_DIR, "exports")
    os.makedirs(export_dir, exist_ok=True)
    
    filename = f"报价单_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    filepath = os.path.join(export_dir, filename)
    img.save(filepath, 'PNG')
    
    return filepath


def export_quotation_excel(quotation: Quotation) -> str:
    """
    导出报价单为Excel
    """
    try:
        import pandas as pd
    except ImportError:
        raise ImportError("请安装 pandas 库: pip install pandas openpyxl")
    
    # 准备数据
    data = []
    for item in quotation.items:
        data.append({
            '配件名': item.name,
            '规格': item.spec or '',
            '数量': item.quantity,
            '单价': item.unit_price,
            '合计': item.subtotal
        })
    
    df = pd.DataFrame(data)
    
    # 添加汇总行
    summary_data = [
        {'配件名': '配件总价', '规格': '', '数量': '', '单价': '', '合计': quotation.total_cost},
        {'配件名': f'利润({int(quotation.profit_rate*100)}%)', '规格': '', '数量': '', '单价': '', '合计': quotation.profit},
        {'配件名': '运费+人工', '规格': '', '数量': '', '单价': '', '合计': quotation.shipping},
        {'配件名': '最终报价', '规格': '', '数量': '', '单价': '', '合计': quotation.final_price},
    ]
    summary_df = pd.DataFrame(summary_data)
    df = pd.concat([df, summary_df], ignore_index=True)
    
    # 保存
    export_dir = os.path.join(BASE_DIR, "exports")
    os.makedirs(export_dir, exist_ok=True)
    
    filename = f"报价单_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    filepath = os.path.join(export_dir, filename)
    df.to_excel(filepath, index=False, sheet_name='报价单')
    
    return filepath
