# -*- coding: utf-8 -*-
"""
整机方案页面
"""
import customtkinter as ctk
from tkinter import messagebox

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from database.db_manager import DatabaseManager
from database.models import PresetConfig


class PresetPage(ctk.CTkFrame):
    """整机方案页面"""
    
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
        
        title = ctk.CTkLabel(header, text="💻 整机方案", font=ctk.CTkFont(size=20, weight="bold"))
        title.pack(side="left", padx=15, pady=10)
        
        add_btn = ctk.CTkButton(header, text="➕ 新建方案", width=100, command=self._add_preset)
        add_btn.pack(side="right", padx=15, pady=10)
        
        # 方案列表
        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        
        self._load_presets()
    
    def _load_presets(self):
        """加载预设方案"""
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        
        presets = self.db.get_preset_configs()
        
        if not presets:
            # 显示默认方案
            default_presets = [
                {"name": "办公基础配置", "desc": "I5-10400 + 8G + 240G SSD", "sale": 1500, "batch": 1200},
                {"name": "游戏入门配置", "desc": "I5-12400F + 16G + 512G + GTX1650", "sale": 3200, "batch": 2800},
                {"name": "游戏高配方案", "desc": "I5-13400F + 32G + 1TB + RTX4060", "sale": 5500, "batch": 4800},
            ]
            
            for preset in default_presets:
                self._create_preset_card(preset)
        else:
            for preset in presets:
                self._create_preset_card({
                    "name": preset.name,
                    "desc": preset.description,
                    "sale": preset.sale_price,
                    "batch": preset.batch_price,
                    "id": preset.id
                })
    
    def _create_preset_card(self, preset: dict):
        """创建方案卡片"""
        card = ctk.CTkFrame(self.list_frame, corner_radius=10)
        card.pack(fill="x", padx=10, pady=5)
        card.grid_columnconfigure(1, weight=1)
        
        # 方案名称
        name_label = ctk.CTkLabel(card, text=preset["name"], 
                                   font=ctk.CTkFont(size=16, weight="bold"))
        name_label.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 5), sticky="w")
        
        # 描述
        desc_label = ctk.CTkLabel(card, text=preset["desc"], 
                                   font=ctk.CTkFont(size=13), text_color="gray")
        desc_label.grid(row=1, column=0, columnspan=2, padx=15, pady=2, sticky="w")
        
        # 价格
        price_frame = ctk.CTkFrame(card, fg_color="transparent")
        price_frame.grid(row=2, column=0, padx=15, pady=(5, 15), sticky="w")
        
        ctk.CTkLabel(price_frame, text="零售价:", font=ctk.CTkFont(size=12), text_color="gray").pack(side="left")
        ctk.CTkLabel(price_frame, text=f"¥{preset['sale']:.0f}", 
                    font=ctk.CTkFont(size=14, weight="bold"), text_color="#EF4444").pack(side="left", padx=(5, 20))
        
        ctk.CTkLabel(price_frame, text="批发价:", font=ctk.CTkFont(size=12), text_color="gray").pack(side="left")
        ctk.CTkLabel(price_frame, text=f"¥{preset['batch']:.0f}", 
                    font=ctk.CTkFont(size=14, weight="bold"), text_color="#10B981").pack(side="left", padx=5)
        
        # 操作按钮
        btn_frame = ctk.CTkFrame(card, fg_color="transparent")
        btn_frame.grid(row=2, column=1, padx=15, pady=(5, 15), sticky="e")
        
        use_btn = ctk.CTkButton(btn_frame, text="使用方案", width=80, height=30,
                                command=lambda: self._use_preset(preset))
        use_btn.pack(side="left", padx=5)
    
    def _add_preset(self):
        """添加新方案"""
        messagebox.showinfo("提示", "请在配置单页面创建配置后保存为方案")
    
    def _use_preset(self, preset: dict):
        """使用方案"""
        messagebox.showinfo("提示", f"已选择方案: {preset['name']}\n请前往配置单页面查看")
    
    def refresh(self):
        """刷新页面"""
        self._load_presets()
