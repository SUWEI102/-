# -*- coding: utf-8 -*-
"""
生成应用图标
"""
import os
import sys

def create_icon():
    """使用PIL生成应用图标"""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        print("需要安装Pillow: pip install Pillow")
        return False
    
    # 图标尺寸
    sizes = [256, 128, 64, 48, 32, 16]
    images = []
    
    for size in sizes:
        # 创建图像
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 绘制渐变背景圆角矩形
        padding = int(size * 0.05)
        radius = int(size * 0.2)
        
        # 背景色 - 靛蓝色渐变
        bg_color = (99, 102, 241)  # #6366F1
        
        # 绘制圆角矩形
        draw.rounded_rectangle(
            [padding, padding, size - padding, size - padding],
            radius=radius,
            fill=bg_color
        )
        
        # 绘制文字 "速"
        try:
            # 尝试使用微软雅黑
            font_size = int(size * 0.55)
            font = ImageFont.truetype("msyh.ttc", font_size)
        except:
            try:
                font = ImageFont.truetype("simhei.ttf", font_size)
            except:
                font = ImageFont.load_default()
        
        text = "速"
        
        # 获取文字边界框
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # 居中绘制
        x = (size - text_width) // 2
        y = (size - text_height) // 2 - int(size * 0.05)
        
        draw.text((x, y), text, fill=(255, 255, 255), font=font)
        
        images.append(img)
    
    # 保存为ICO文件
    icon_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
                           "assets", "icons")
    os.makedirs(icon_dir, exist_ok=True)
    
    icon_path = os.path.join(icon_dir, "app.ico")
    
    # 保存多尺寸ICO
    images[0].save(
        icon_path,
        format='ICO',
        sizes=[(s, s) for s in sizes],
        append_images=images[1:]
    )
    
    print(f"图标已生成: {icon_path}")
    return icon_path


if __name__ == '__main__':
    create_icon()
