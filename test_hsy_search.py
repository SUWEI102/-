# -*- coding: utf-8 -*-
"""
测试好生意搜索功能 - 调试脚本
"""
import time
from DrissionPage import Chromium, ChromiumOptions
import os

# 配置
HSY_URL = "https://cloud.chanjet.com/hsy/ugnykp7lx2sm/t90uxu5lv7/index.html#/product"
BROWSER_DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "hsy_profile")

def test_search():
    print("=" * 50)
    print("好生意搜索测试")
    print("=" * 50)
    
    # 启动浏览器
    co = ChromiumOptions()
    co.set_local_port(9335)
    
    edge_paths = [
        r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
        r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
    ]
    for ep in edge_paths:
        if os.path.exists(ep):
            co.set_browser_path(ep)
            break
    
    co.set_user_data_path(BROWSER_DATA_DIR)
    
    browser = Chromium(co)
    tab = browser.latest_tab
    
    print(f"\n当前URL: {tab.url}")
    
    # 如果不在商品页，访问商品页
    if "product" not in (tab.url or ""):
        print("访问商品页...")
        tab.get(HSY_URL)
        time.sleep(3)
    
    print(f"当前URL: {tab.url}")
    
    # 查找搜索框
    print("\n" + "=" * 50)
    print("查找搜索框...")
    print("=" * 50)
    
    # 列出所有input元素
    inputs = tab.eles('tag:input')
    print(f"\n找到 {len(inputs)} 个input元素:")
    
    search_input = None
    for i, inp in enumerate(inputs):
        try:
            placeholder = inp.attr('placeholder') or ""
            inp_type = inp.attr('type') or ""
            inp_class = inp.attr('class') or ""
            value = inp.attr('value') or ""
            print(f"  [{i}] type={inp_type}, placeholder='{placeholder}', class='{inp_class[:30]}', value='{value}'")
            
            if '搜索' in placeholder or '编码' in placeholder or '名称' in placeholder:
                search_input = inp
                print(f"      ^^^^ 这是搜索框!")
        except Exception as e:
            print(f"  [{i}] 获取属性失败: {e}")
    
    if not search_input:
        print("\n未找到搜索框!")
        print("\n尝试其他方式...")
        
        # 尝试直接用CSS选择器
        try:
            search_input = tab.ele('css:input[placeholder*="搜索"]')
            if search_input:
                print(f"CSS选择器找到搜索框!")
        except:
            pass
    
    if not search_input:
        print("\n还是没找到，请检查页面...")
        input("按回车继续...")
        return
    
    # 测试输入
    print("\n" + "=" * 50)
    print("测试输入搜索...")
    print("=" * 50)
    
    search_term = "7400"
    print(f"\n准备输入: {search_term}")
    
    try:
        # 点击搜索框
        print("1. 点击搜索框...")
        search_input.click()
        time.sleep(0.5)
        
        # 清空
        print("2. 清空搜索框...")
        search_input.clear()
        time.sleep(0.3)
        
        # 输入
        print(f"3. 输入 '{search_term}'...")
        search_input.input(search_term)
        time.sleep(0.5)
        
        # 按回车
        print("4. 按回车搜索...")
        search_input.input('\n')
        time.sleep(3)
        
        print("\n搜索完成!")
        print(f"当前URL: {tab.url}")
        
        # 检查结果
        html = tab.html
        if "暂无数据" in html or "共 0" in html:
            print("搜索结果: 无数据")
        else:
            print("搜索结果: 有数据")
            
            # 尝试提取平均成本
            import re
            # 从表格提取
            rows = tab.eles('tag:tr')
            print(f"\n表格行数: {len(rows)}")
            for row in rows[:5]:  # 只看前5行
                text = row.text or ""
                if text and len(text) > 10:
                    print(f"  行内容: {text[:100]}...")
        
    except Exception as e:
        print(f"输入异常: {e}")
        import traceback
        traceback.print_exc()
    
    input("\n按回车退出...")

if __name__ == "__main__":
    test_search()
