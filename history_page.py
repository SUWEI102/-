# -*- coding: utf-8 -*-
"""
历史记录页面
"""
import customtkinter as ctk
from tkinter import messagebox

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from database.db_manager import DatabaseManager
from database.models import Quotation


class HistoryPage(ctk.CTkFrame):
    """历史记录页面"""
    
    def __init__(self, parent, db: DatabaseManager):
        super().__init__(parent, fg_color="transparent")
        self.db = db
        self._create_ui()
    
    def _create_ui(self):
        """创建界面"""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # 标题栏
        header = ctk.CTkFrame(self)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        
        title = ctk.CTkLabel(header, text="📋 历史记录", font=ctk.CTkFont(size=20, weight="bold"))
        title.pack(side="left", padx=15, pady=10)
        
        # 统计信息
        self.stats_label = ctk.CTkLabel(header, text="", font=ctk.CTkFont(size=13), text_color="gray")
        self.stats_label.pack(side="right", padx=15, pady=10)
        
        # 列表
        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        
        self._load_history()
    
    def _load_history(self):
        """加载历史记录"""
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        
        quotations = self.db.get_quotations(100)
        
        self.stats_label.configure(text=f"共 {len(quotations)} 条记录")
        
        if not quotations:
            empty_frame = ctk.CTkFrame(self.list_frame, fg_color="transparent")
            empty_frame.pack(pady=100)
            ctk.CTkLabel(empty_frame, text="📋", font=ctk.CTkFont(size=48)).pack()
            ctk.CTkLabel(empty_frame, text="暂无历史记录", 
                        font=ctk.CTkFont(size=16), text_color="gray").pack(pady=10)
            return
        
        for quotation in quotations:
            self._create_history_card(quotation)
    
    def _create_history_card(self, quotation: Quotation):
        """创建历史记录卡片"""
        card = ctk.CTkFrame(self.list_frame, corner_radius=10)
        card.pack(fill="x", padx=10, pady=5)
        card.grid_columnconfigure(1, weight=1)
        
        # 时间
        time_label = ctk.CTkLabel(
            card,
            text=quotation.create_time[:16] if quotation.create_time else "未知时间",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        time_label.grid(row=0, column=0, padx=15, pady=(10, 5), sticky="w")
        
        # 标签
        tags_frame = ctk.CTkFrame(card, fg_color="transparent")
        tags_frame.grid(row=0, column=1, padx=10, pady=(10, 5), sticky="w")
        
        if quotation.budget:
            ctk.CTkLabel(tags_frame, text=quotation.budget, 
                        font=ctk.CTkFont(size=11),
                        fg_color=("gray80", "gray30"),
                        corner_radius=4).pack(side="left", padx=2)
        
        if quotation.usage:
            ctk.CTkLabel(tags_frame, text=quotation.usage, 
                        font=ctk.CTkFont(size=11),
                        fg_color=("gray80", "gray30"),
                        corner_radius=4).pack(side="left", padx=2)
        
        # 配件列表
        items_text = ", ".join([item.name[:15] for item in quotation.items[:5]])
        if len(quotation.items) > 5:
            items_text += f" 等{len(quotation.items)}项"
        
        items_label = ctk.CTkLabel(
            card,
            text=items_text or "无配件",
            font=ctk.CTkFont(size=13),
            anchor="w"
        )
        items_label.grid(row=1, column=0, columnspan=2, padx=15, pady=2, sticky="w")
        
        # 价格信息
        price_frame = ctk.CTkFrame(card, fg_color="transparent")
        price_frame.grid(row=2, column=0, padx=15, pady=(5, 10), sticky="w")
        
        ctk.CTkLabel(price_frame, text="配件:", font=ctk.CTkFont(size=12), text_color="gray").pack(side="left")
        ctk.CTkLabel(price_frame, text=f"¥{quotation.total_cost:.0f}", 
                    font=ctk.CTkFont(size=13)).pack(side="left", padx=(5, 15))
        
        ctk.CTkLabel(price_frame, text="最终:", font=ctk.CTkFont(size=12), text_color="gray").pack(side="left")
        ctk.CTkLabel(price_frame, text=f"¥{quotation.final_price:.0f}", 
                    font=ctk.CTkFont(size=14, weight="bold"), text_color="#EF4444").pack(side="left", padx=5)
        
        # 操作按钮
        btn_frame = ctk.CTkFrame(card, fg_color="transparent")
        btn_frame.grid(row=2, column=1, padx=15, pady=(5, 10), sticky="e")
        
        delete_btn = ctk.CTkButton(
            btn_frame, text="删除", width=60, height=28,
            fg_color="#EF4444", hover_color="#DC2626",
            command=lambda q=quotation: self._delete_quotation(q)
        )
        delete_btn.pack(side="right", padx=5)
    
    def _delete_quotation(self, quotation: Quotation):
        """删除报价单"""
        if messagebox.askyesno("确认删除", "确定要删除这条报价记录吗？"):
            self.db.delete_quotation(quotation.id)
            self._load_history()
    
    def refresh(self):
        """刷新页面"""
        self._load_history()
