# -*- coding: utf-8 -*-
"""
快速报价查询页面
"""
import customtkinter as ctk
from typing import List

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from config import PRODUCT_CATEGORIES
from database.db_manager import DatabaseManager
from database.models import Product


class SearchPage(ctk.CTkFrame):
    """快速查询页面"""
    
    def __init__(self, parent, db: DatabaseManager):
        super().__init__(parent, fg_color="transparent")
        self.db = db
        self._create_ui()
    
    def _create_ui(self):
        """创建界面"""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        # 标题
        title = ctk.CTkLabel(self, text="🔍 快速报价查询", font=ctk.CTkFont(size=20, weight="bold"))
        title.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # 搜索框
        search_frame = ctk.CTkFrame(self)
        search_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", self._on_search)
        
        search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="输入产品名称、型号或关键词搜索...",
            textvariable=self.search_var,
            width=500,
            height=45,
            font=ctk.CTkFont(size=15)
        )
        search_entry.pack(side="left", padx=15, pady=15)
        
        # 分类筛选
        ctk.CTkLabel(search_frame, text="分类：", font=ctk.CTkFont(size=13)).pack(side="left", padx=5)
        self.category_var = ctk.StringVar(value="全部")
        category_values = ["全部"] + [name for _, name in PRODUCT_CATEGORIES]
        category_menu = ctk.CTkOptionMenu(
            search_frame,
            values=category_values,
            variable=self.category_var,
            width=120,
            command=lambda v: self._on_search()
        )
        category_menu.pack(side="left", padx=5)
        
        # 结果统计
        self.result_label = ctk.CTkLabel(search_frame, text="", font=ctk.CTkFont(size=13), text_color="gray")
        self.result_label.pack(side="right", padx=15)
        
        # 搜索结果
        self.results_frame = ctk.CTkScrollableFrame(self)
        self.results_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=10)
        self.results_frame.grid_columnconfigure(0, weight=1)
        
        # 显示提示
        self._show_hint()
    
    def _show_hint(self):
        """显示搜索提示"""
        for widget in self.results_frame.winfo_children():
            widget.destroy()
        
        hint_frame = ctk.CTkFrame(self.results_frame, fg_color="transparent")
        hint_frame.pack(pady=100)
        
        ctk.CTkLabel(hint_frame, text="🔍", font=ctk.CTkFont(size=48)).pack()
        ctk.CTkLabel(hint_frame, text="输入关键词搜索产品", 
                     font=ctk.CTkFont(size=16), text_color="gray").pack(pady=10)
        ctk.CTkLabel(hint_frame, text="支持搜索：产品名称、型号、规格参数", 
                     font=ctk.CTkFont(size=13), text_color="gray").pack()
    
    def _on_search(self, *args):
        """搜索回调"""
        keyword = self.search_var.get().strip()
        
        if not keyword:
            self._show_hint()
            self.result_label.configure(text="")
            return
        
        # 获取分类
        category_name = self.category_var.get()
        category = None
        if category_name != "全部":
            for cat_id, cat_name in PRODUCT_CATEGORIES:
                if cat_name == category_name:
                    category = cat_id
                    break
        
        # 搜索
        products = self.db.search_products(keyword, category)
        self._show_results(products)
    
    def _show_results(self, products: List[Product]):
        """显示搜索结果"""
        for widget in self.results_frame.winfo_children():
            widget.destroy()
        
        if not products:
            empty_frame = ctk.CTkFrame(self.results_frame, fg_color="transparent")
            empty_frame.pack(pady=100)
            ctk.CTkLabel(empty_frame, text="😕", font=ctk.CTkFont(size=48)).pack()
            ctk.CTkLabel(empty_frame, text="未找到匹配的产品", 
                        font=ctk.CTkFont(size=16), text_color="gray").pack(pady=10)
            self.result_label.configure(text="找到 0 个产品")
            return
        
        self.result_label.configure(text=f"找到 {len(products)} 个产品")
        
        for i, product in enumerate(products):
            self._create_result_card(i, product)
    
    def _create_result_card(self, index: int, product: Product):
        """创建结果卡片"""
        card = ctk.CTkFrame(self.results_frame, corner_radius=10)
        card.pack(fill="x", padx=5, pady=5)
        card.grid_columnconfigure(1, weight=1)
        
        # 分类标签
        cat_name = "未分类"
        for cat_id, name in PRODUCT_CATEGORIES:
            if cat_id == product.category:
                cat_name = name
                break
        
        cat_label = ctk.CTkLabel(
            card,
            text=cat_name,
            font=ctk.CTkFont(size=11),
            fg_color=("gray80", "gray30"),
            corner_radius=4,
            width=70
        )
        cat_label.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="w")
        
        # 产品名称
        name_label = ctk.CTkLabel(
            card,
            text=product.name,
            font=ctk.CTkFont(size=15, weight="bold"),
            anchor="w"
        )
        name_label.grid(row=0, column=1, padx=10, pady=(10, 5), sticky="w")
        
        # 规格
        if product.spec:
            spec_label = ctk.CTkLabel(
                card,
                text=product.spec,
                font=ctk.CTkFont(size=12),
                text_color="gray",
                anchor="w"
            )
            spec_label.grid(row=1, column=0, columnspan=2, padx=10, pady=2, sticky="w")
        
        # 价格信息
        price_frame = ctk.CTkFrame(card, fg_color="transparent")
        price_frame.grid(row=2, column=0, columnspan=2, padx=10, pady=(5, 10), sticky="w")
        
        if product.price_1year:
            ctk.CTkLabel(price_frame, text="1年保:", font=ctk.CTkFont(size=12), text_color="gray").pack(side="left")
            ctk.CTkLabel(price_frame, text=f"¥{product.price_1year:.0f}", 
                        font=ctk.CTkFont(size=14, weight="bold"), text_color="#10B981").pack(side="left", padx=(5, 15))
        
        if product.price_1month:
            ctk.CTkLabel(price_frame, text="1月保:", font=ctk.CTkFont(size=12), text_color="gray").pack(side="left")
            ctk.CTkLabel(price_frame, text=f"¥{product.price_1month:.0f}", 
                        font=ctk.CTkFont(size=14, weight="bold"), text_color="#3B82F6").pack(side="left", padx=(5, 15))
        
        if product.cost:
            ctk.CTkLabel(price_frame, text="成本:", font=ctk.CTkFont(size=12), text_color="gray").pack(side="left")
            ctk.CTkLabel(price_frame, text=f"¥{product.cost:.0f}", 
                        font=ctk.CTkFont(size=14), text_color="gray").pack(side="left", padx=5)
    
    def refresh(self):
        """刷新页面"""
        self._on_search()
