# -*- coding: utf-8 -*-
"""
系统设置页面
"""
import customtkinter as ctk
from tkinter import messagebox

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from database.db_manager import DatabaseManager
from database.models import Settings


class SettingsPage(ctk.CTkFrame):
    """系统设置页面"""
    
    def __init__(self, parent, db: DatabaseManager, main_window):
        super().__init__(parent, fg_color="transparent")
        self.db = db
        self.main_window = main_window
        self.settings = self.db.get_settings()
        self._create_ui()
    
    def _create_ui(self):
        """创建界面"""
        self.grid_columnconfigure(0, weight=1)
        
        # 标题
        title = ctk.CTkLabel(self, text="⚙️ 系统设置", font=ctk.CTkFont(size=20, weight="bold"))
        title.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # 设置区域
        settings_frame = ctk.CTkScrollableFrame(self)
        settings_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        settings_frame.grid_columnconfigure(1, weight=1)
        
        # === 报价设置 ===
        section1 = ctk.CTkLabel(settings_frame, text="💰 报价设置", font=ctk.CTkFont(size=16, weight="bold"))
        section1.grid(row=0, column=0, columnspan=2, padx=10, pady=(15, 10), sticky="w")
        
        # 利润率
        ctk.CTkLabel(settings_frame, text="默认利润率 (%)：", font=ctk.CTkFont(size=13)).grid(
            row=1, column=0, padx=20, pady=10, sticky="w")
        self.profit_rate_var = ctk.StringVar(value=str(int(self.settings.profit_rate * 100)))
        ctk.CTkEntry(settings_frame, textvariable=self.profit_rate_var, width=100).grid(
            row=1, column=1, padx=20, pady=10, sticky="w")
        
        # 人工费率
        ctk.CTkLabel(settings_frame, text="人工费率 (%)：", font=ctk.CTkFont(size=13)).grid(
            row=2, column=0, padx=20, pady=10, sticky="w")
        self.labor_rate_var = ctk.StringVar(value=str(int(self.settings.labor_rate * 100)))
        ctk.CTkEntry(settings_frame, textvariable=self.labor_rate_var, width=100).grid(
            row=2, column=1, padx=20, pady=10, sticky="w")
        
        # 基础运费
        ctk.CTkLabel(settings_frame, text="基础运费 (元)：", font=ctk.CTkFont(size=13)).grid(
            row=3, column=0, padx=20, pady=10, sticky="w")
        self.shipping_var = ctk.StringVar(value=str(self.settings.base_shipping))
        ctk.CTkEntry(settings_frame, textvariable=self.shipping_var, width=100).grid(
            row=3, column=1, padx=20, pady=10, sticky="w")
        
        # 质保年限
        ctk.CTkLabel(settings_frame, text="质保年限 (年)：", font=ctk.CTkFont(size=13)).grid(
            row=4, column=0, padx=20, pady=10, sticky="w")
        self.warranty_var = ctk.StringVar(value=str(self.settings.warranty_years))
        ctk.CTkEntry(settings_frame, textvariable=self.warranty_var, width=100).grid(
            row=4, column=1, padx=20, pady=10, sticky="w")
        
        # === 公司信息 ===
        section2 = ctk.CTkLabel(settings_frame, text="🏢 公司信息", font=ctk.CTkFont(size=16, weight="bold"))
        section2.grid(row=5, column=0, columnspan=2, padx=10, pady=(25, 10), sticky="w")
        
        # 公司名称
        ctk.CTkLabel(settings_frame, text="公司名称：", font=ctk.CTkFont(size=13)).grid(
            row=6, column=0, padx=20, pady=10, sticky="w")
        self.company_name_var = ctk.StringVar(value=self.settings.company_name)
        ctk.CTkEntry(settings_frame, textvariable=self.company_name_var, width=300).grid(
            row=6, column=1, padx=20, pady=10, sticky="w")
        
        # 公司地址
        ctk.CTkLabel(settings_frame, text="公司地址：", font=ctk.CTkFont(size=13)).grid(
            row=7, column=0, padx=20, pady=10, sticky="w")
        self.company_address_var = ctk.StringVar(value=self.settings.company_address)
        ctk.CTkEntry(settings_frame, textvariable=self.company_address_var, width=300).grid(
            row=7, column=1, padx=20, pady=10, sticky="w")
        
        # 联系电话
        ctk.CTkLabel(settings_frame, text="联系电话：", font=ctk.CTkFont(size=13)).grid(
            row=8, column=0, padx=20, pady=10, sticky="w")
        self.company_phone_var = ctk.StringVar(value=self.settings.company_phone)
        ctk.CTkEntry(settings_frame, textvariable=self.company_phone_var, width=300).grid(
            row=8, column=1, padx=20, pady=10, sticky="w")
        
        # === 界面设置 ===
        section3 = ctk.CTkLabel(settings_frame, text="🎨 界面设置", font=ctk.CTkFont(size=16, weight="bold"))
        section3.grid(row=9, column=0, columnspan=2, padx=10, pady=(25, 10), sticky="w")
        
        # 主题
        ctk.CTkLabel(settings_frame, text="界面主题：", font=ctk.CTkFont(size=13)).grid(
            row=10, column=0, padx=20, pady=10, sticky="w")
        self.theme_var = ctk.StringVar(value=self.settings.theme)
        theme_menu = ctk.CTkOptionMenu(
            settings_frame,
            values=["dark", "light", "system"],
            variable=self.theme_var,
            width=150,
            command=self._on_theme_change
        )
        theme_menu.grid(row=10, column=1, padx=20, pady=10, sticky="w")
        
        # 保存按钮
        btn_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        btn_frame.grid(row=11, column=0, columnspan=2, pady=30)
        
        save_btn = ctk.CTkButton(btn_frame, text="💾 保存设置", width=150, height=40, 
                                 fg_color="#10B981", command=self._save_settings)
        save_btn.pack(side="left", padx=10)
        
        reset_btn = ctk.CTkButton(btn_frame, text="🔄 恢复默认", width=150, height=40, 
                                  fg_color="gray", command=self._reset_settings)
        reset_btn.pack(side="left", padx=10)
    
    def _on_theme_change(self, value):
        """主题切换"""
        self.main_window.change_theme(value)
    
    def _save_settings(self):
        """保存设置"""
        try:
            self.settings.profit_rate = float(self.profit_rate_var.get()) / 100
            self.settings.labor_rate = float(self.labor_rate_var.get()) / 100
            self.settings.base_shipping = float(self.shipping_var.get())
            self.settings.warranty_years = int(self.warranty_var.get())
            self.settings.company_name = self.company_name_var.get()
            self.settings.company_address = self.company_address_var.get()
            self.settings.company_phone = self.company_phone_var.get()
            self.settings.theme = self.theme_var.get()
            
            self.db.update_settings(self.settings)
            messagebox.showinfo("成功", "设置已保存！")
        except ValueError as e:
            messagebox.showerror("错误", f"请输入有效的数值：{str(e)}")
    
    def _reset_settings(self):
        """恢复默认设置"""
        if messagebox.askyesno("确认", "确定要恢复默认设置吗？"):
            self.profit_rate_var.set("5")
            self.labor_rate_var.set("5")
            self.shipping_var.set("35.6")
            self.warranty_var.set("3")
            self.company_name_var.set("龙岩速维电脑")
            self.company_address_var.set("交易城数码广场C-6")
            self.company_phone_var.set("18039808323")
            self.theme_var.set("dark")
    
    def refresh(self):
        """刷新页面"""
        self.settings = self.db.get_settings()
