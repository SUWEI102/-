# -*- coding: utf-8 -*-
"""
速维电脑报价管理系统
程序入口
"""
import sys
import os

# 确保可以导入项目模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def check_dependencies():
    """检查依赖"""
    missing = []
    
    try:
        import customtkinter
    except ImportError:
        missing.append("customtkinter")
    
    try:
        import pandas
    except ImportError:
        missing.append("pandas")
    
    try:
        import PIL
    except ImportError:
        missing.append("Pillow")
    
    if missing:
        print("缺少以下依赖，请先安装：")
        print(f"  pip install {' '.join(missing)}")
        return False
    
    return True


def init_data():
    """初始化数据"""
    from database.db_manager import DatabaseManager
    from config import EXCEL_SOURCE_PATH
    
    db = DatabaseManager()
    
    # 检查是否需要导入数据
    if db.get_product_count() == 0:
        print("首次运行，正在导入产品数据...")
        if os.path.exists(EXCEL_SOURCE_PATH):
            from utils.excel_import import run_import
            run_import()
            print("数据导入完成！")
        else:
            print(f"未找到Excel文件: {EXCEL_SOURCE_PATH}")
            print("请手动添加产品数据")


def main():
    """主函数"""
    print("=" * 50)
    print("  速维电脑报价管理系统")
    print("=" * 50)
    
    # 检查依赖
    if not check_dependencies():
        input("按回车键退出...")
        return
    
    # 初始化数据
    init_data()
    
    # 启动应用
    print("正在启动应用...")
    from ui.main_window import run_app
    run_app()


if __name__ == "__main__":
    main()
