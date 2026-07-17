# -*- coding: utf-8 -*-
"""
配置单生成页面 - 核心报价功能
"""
import customtkinter as ctk
from tkinter import messagebox
from typing import Dict, Optional
from datetime import datetime

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from config import PRODUCT_CATEGORIES, DEFAULT_SETTINGS, COMPANY_INFO
from database.db_manager import DatabaseManager
from database.models import Product, Quotation, QuotationItem


class QuotationPage(ctk.CTkFrame):
    """配置单生成页面 - 支持AI智能匹配"""
    
    DEBOUNCE_MS = 200  # 防抖延迟(ms)
    
    def __init__(self, parent, db: DatabaseManager):
        super().__init__(parent, fg_color="transparent")
        self.db = db
        self.quotation_items: Dict[str, QuotationItem] = {}  # category -> item
        self.settings = self.db.get_settings()
        
        # 防抖定时器
        self._update_debounce_id = None
        
        # 导入兼容性匹配器
        try:
            from ai.compatibility import get_matcher
            self.compatibility_matcher = get_matcher()
        except:
            self.compatibility_matcher = None
        
        # 保存原始产品列表（用于重置筛选）
        self._all_products = {}
        
        self._create_ui()
    
    def _create_ui(self):
        """创建界面"""
        self.grid_columnconfigure(0, weight=2)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # 顶部信息栏
        self._create_header()
        
        # 左侧配置选择区
        self._create_config_area()
        
        # 右侧汇总区
        self._create_summary_area()
    
    def _create_header(self):
        """创建顶部信息栏"""
        header = ctk.CTkFrame(self)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=(10, 5))
        header.grid_columnconfigure(1, weight=1)
        
        # 标题
        title = ctk.CTkLabel(header, text="📝 配置单生成", font=ctk.CTkFont(size=20, weight="bold"))
        title.pack(side="left", padx=15, pady=10)
        
        # 客户信息输入
        info_frame = ctk.CTkFrame(header, fg_color="transparent")
        info_frame.pack(side="left", padx=20, pady=5)
        
        ctk.CTkLabel(info_frame, text="预算：").pack(side="left", padx=5)
        self.budget_var = ctk.StringVar(value="4-5K")
        budget_menu = ctk.CTkOptionMenu(info_frame, values=["2-3K", "3-4K", "4-5K", "5-6K", "6-8K", "8K+"],
                                        variable=self.budget_var, width=80)
        budget_menu.pack(side="left", padx=5)
        
        ctk.CTkLabel(info_frame, text="用途：").pack(side="left", padx=5)
        self.usage_var = ctk.StringVar(value="游戏")
        usage_menu = ctk.CTkOptionMenu(info_frame, values=["办公", "游戏", "设计", "开发", "直播", "其他"],
                                       variable=self.usage_var, width=80)
        usage_menu.pack(side="left", padx=5)
        
        ctk.CTkLabel(info_frame, text="风格：").pack(side="left", padx=5)
        self.style_var = ctk.StringVar(value="办公机箱")
        style_menu = ctk.CTkOptionMenu(info_frame, values=["办公机箱", "游戏机箱", "海景房", "侧透RGB"],
                                       variable=self.style_var, width=100)
        style_menu.pack(side="left", padx=5)
        
        # 操作按钮
        btn_frame = ctk.CTkFrame(header, fg_color="transparent")
        btn_frame.pack(side="right", padx=10, pady=5)
        
        clear_btn = ctk.CTkButton(btn_frame, text="🗑️ 清空", width=80, fg_color="gray", command=self._clear_all)
        clear_btn.pack(side="left", padx=5)
        
        export_btn = ctk.CTkButton(btn_frame, text="📤 导出", width=80, command=self._export_quotation)
        export_btn.pack(side="left", padx=5)
        
        save_btn = ctk.CTkButton(btn_frame, text="💾 保存", width=80, fg_color="#10B981", command=self._save_quotation)
        save_btn.pack(side="left", padx=5)
    
    def _create_config_area(self):
        """创建配置选择区"""
        config_frame = ctk.CTkScrollableFrame(self)
        config_frame.grid(row=1, column=0, sticky="nsew", padx=(10, 5), pady=5)
        config_frame.grid_columnconfigure(1, weight=1)
        
        # 配置项选择器
        self.config_widgets = {}
        
        config_items = [
            ("cpu", "处理器", "CPU处理器"),
            ("motherboard", "主板", "主板"),
            ("memory", "内存", "内存"),
            ("cooler", "散热器", "散热器"),
            ("ssd", "固态硬盘", "固态硬盘"),
            ("hdd", "机械硬盘", "机械硬盘"),
            ("gpu", "显卡", "显卡"),
            ("case", "机箱", "机箱"),
            ("psu", "电源", "电源"),
            ("fan", "风扇", "风扇"),
            ("monitor", "显示器", "显示器"),
            ("keyboard_mouse", "外设", "键盘鼠标"),
            ("speaker", "音箱", "音箱"),
        ]
        
        for i, (cat_id, label, cat_name) in enumerate(config_items):
            self._create_config_row(config_frame, i, cat_id, label)
    
    def _create_config_row(self, parent, row: int, category: str, label: str):
        """创建配置行"""
        row_frame = ctk.CTkFrame(parent)
        row_frame.grid(row=row, column=0, columnspan=2, sticky="ew", padx=5, pady=3)
        row_frame.grid_columnconfigure(1, weight=1)
        
        # 标签
        label_widget = ctk.CTkLabel(row_frame, text=label, width=80, anchor="w",
                                     font=ctk.CTkFont(size=13, weight="bold"))
        label_widget.grid(row=0, column=0, padx=10, pady=8, sticky="w")
        
        # 产品选择 - 使用ComboBox（可输入+可选择）
        products = self.db.get_products_by_category(category)
        product_names = ["-- 请选择 --"] + [p.name for p in products]
        
        product_var = ctk.StringVar(value="-- 请选择 --")
        product_combo = ctk.CTkComboBox(
            row_frame,
            values=product_names,
            variable=product_var,
            width=400,
            command=lambda v, c=category: self._on_product_select(c, v)
        )
        product_combo.grid(row=0, column=1, padx=5, pady=8, sticky="w")
        # 绑定回车键和失去焦点事件，支持手动输入
        product_combo.bind("<Return>", lambda e, c=category: self._on_product_input(c))
        product_combo.bind("<FocusOut>", lambda e, c=category: self._on_product_input(c))
        
        # 单价输入框（手动输入时用）
        price_var = ctk.StringVar(value="0")
        price_entry = ctk.CTkEntry(row_frame, width=70, textvariable=price_var, 
                                   placeholder_text="单价")
        price_entry.grid(row=0, column=2, padx=5, pady=8)
        price_var.trace_add("write", lambda *args, c=category: self._on_price_change(c))
        
        # 数量
        qty_var = ctk.StringVar(value="1")
        qty_entry = ctk.CTkEntry(row_frame, width=50, textvariable=qty_var)
        qty_entry.grid(row=0, column=3, padx=5, pady=8)
        qty_var.trace_add("write", lambda *args, c=category: self._on_qty_change(c))
        
        # 小计显示
        subtotal_label = ctk.CTkLabel(row_frame, text="¥0", width=80, text_color="#10B981",
                                       font=ctk.CTkFont(size=13, weight="bold"))
        subtotal_label.grid(row=0, column=4, padx=10, pady=8)
        
        # 保存控件引用
        self.config_widgets[category] = {
            'product_var': product_var,
            'product_combo': product_combo,
            'price_var': price_var,
            'qty_var': qty_var,
            'subtotal_label': subtotal_label,
            'products': {p.name: p for p in products}
        }
        
        # 保存原始产品列表
        self._all_products[category] = products
    
    def _create_summary_area(self):
        """创建汇总区"""
        summary_frame = ctk.CTkFrame(self)
        summary_frame.grid(row=1, column=1, sticky="nsew", padx=(5, 10), pady=5)
        
        # 标题
        title = ctk.CTkLabel(summary_frame, text="💰 报价汇总", font=ctk.CTkFont(size=16, weight="bold"))
        title.pack(padx=15, pady=(15, 10), anchor="w")
        
        # 分隔线
        ctk.CTkFrame(summary_frame, height=2, fg_color="gray30").pack(fill="x", padx=10, pady=5)
        
        # 配件明细
        self.detail_frame = ctk.CTkScrollableFrame(summary_frame, height=300)
        self.detail_frame.pack(fill="x", padx=10, pady=5)
        
        # 费用明细
        fee_frame = ctk.CTkFrame(summary_frame)
        fee_frame.pack(fill="x", padx=10, pady=10)
        
        # 配件总价
        row1 = ctk.CTkFrame(fee_frame, fg_color="transparent")
        row1.pack(fill="x", padx=10, pady=3)
        ctk.CTkLabel(row1, text="配件总价：", font=ctk.CTkFont(size=13)).pack(side="left")
        self.total_cost_label = ctk.CTkLabel(row1, text="¥0", font=ctk.CTkFont(size=13), text_color="#3B82F6")
        self.total_cost_label.pack(side="right")
        
        # 利润设置
        row2 = ctk.CTkFrame(fee_frame, fg_color="transparent")
        row2.pack(fill="x", padx=10, pady=3)
        ctk.CTkLabel(row2, text="利润率：", font=ctk.CTkFont(size=13)).pack(side="left")
        self.profit_rate_var = ctk.StringVar(value=str(int(self.settings.profit_rate * 100)))
        profit_entry = ctk.CTkEntry(row2, width=50, textvariable=self.profit_rate_var)
        profit_entry.pack(side="right")
        ctk.CTkLabel(row2, text="%", font=ctk.CTkFont(size=13)).pack(side="right", padx=2)
        self.profit_rate_var.trace_add("write", lambda *args: self._schedule_update_summary())
        
        # 利润金额
        row3 = ctk.CTkFrame(fee_frame, fg_color="transparent")
        row3.pack(fill="x", padx=10, pady=3)
        ctk.CTkLabel(row3, text="利润金额：", font=ctk.CTkFont(size=13)).pack(side="left")
        self.profit_label = ctk.CTkLabel(row3, text="¥0", font=ctk.CTkFont(size=13), text_color="#F59E0B")
        self.profit_label.pack(side="right")
        
        # 运费
        row4 = ctk.CTkFrame(fee_frame, fg_color="transparent")
        row4.pack(fill="x", padx=10, pady=3)
        ctk.CTkLabel(row4, text="运费+人工：", font=ctk.CTkFont(size=13)).pack(side="left")
        self.shipping_var = ctk.StringVar(value=str(self.settings.base_shipping))
        shipping_entry = ctk.CTkEntry(row4, width=80, textvariable=self.shipping_var)
        shipping_entry.pack(side="right")
        self.shipping_var.trace_add("write", lambda *args: self._schedule_update_summary())
        
        # 分隔线
        ctk.CTkFrame(fee_frame, height=2, fg_color="gray30").pack(fill="x", padx=5, pady=10)
        
        # 最终报价
        row5 = ctk.CTkFrame(fee_frame, fg_color="transparent")
        row5.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(row5, text="最终报价：", font=ctk.CTkFont(size=16, weight="bold")).pack(side="left")
        self.final_price_label = ctk.CTkLabel(row5, text="¥0", 
                                               font=ctk.CTkFont(size=24, weight="bold"), 
                                               text_color="#EF4444")
        self.final_price_label.pack(side="right")
        
        # 质保说明
        warranty_label = ctk.CTkLabel(
            summary_frame,
            text=f"包邮+{self.settings.warranty_years}年质保+装机+系统（龙岩发货）",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        warranty_label.pack(padx=15, pady=10)
        
        # 公司信息
        company_label = ctk.CTkLabel(
            summary_frame,
            text=f"{COMPANY_INFO['name']}\n{COMPANY_INFO['phone']}",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        company_label.pack(padx=15, pady=(5, 15))
    
    def _on_product_select(self, category: str, value: str):
        """产品选择回调（从下拉列表选择）"""
        widgets = self.config_widgets.get(category)
        if not widgets:
            return
        
        if value == "-- 请选择 --":
            # 清除选择
            if category in self.quotation_items:
                del self.quotation_items[category]
            widgets['price_var'].set("0")
            widgets['subtotal_label'].configure(text="¥0")
            
            # 重置关联列表
            if category == 'cpu':
                self._reset_motherboard_list()
            elif category == 'motherboard':
                self._reset_cpu_list()
        else:
            # 获取产品
            product = widgets['products'].get(value)
            if product:
                price = product.price_1month or product.price_1year or 0
                widgets['price_var'].set(str(int(price)))
                self._update_item(category)
            
            # AI智能匹配：CPU和主板互相筛选
            if self.compatibility_matcher:
                if category == 'cpu':
                    self._filter_motherboards_by_cpu(value)
                elif category == 'motherboard':
                    self._filter_cpus_by_motherboard(value)
        
        self._update_summary()
    
    def _filter_motherboards_by_cpu(self, cpu_name: str):
        """根据CPU筛选兼容的主板"""
        if not self.compatibility_matcher or 'motherboard' not in self._all_products:
            return
        
        all_motherboards = self._all_products.get('motherboard', [])
        compatible = self.compatibility_matcher.filter_compatible_motherboards(cpu_name, all_motherboards)
        
        # 更新主板下拉列表
        self._update_combo_values('motherboard', compatible)
        
        # 显示提示
        chipsets = self.compatibility_matcher.get_compatible_chipsets(cpu_name)
        if chipsets:
            print(f"[AI匹配] {cpu_name} 兼容芯片组: {', '.join(chipsets)}，已筛选 {len(compatible)} 款主板")
    
    def _filter_cpus_by_motherboard(self, motherboard_name: str):
        """根据主板筛选兼容的CPU"""
        if not self.compatibility_matcher or 'cpu' not in self._all_products:
            return
        
        all_cpus = self._all_products.get('cpu', [])
        compatible = self.compatibility_matcher.filter_compatible_cpus(motherboard_name, all_cpus)
        
        # 更新CPU下拉列表
        self._update_combo_values('cpu', compatible)
        
        print(f"[AI匹配] {motherboard_name} 已筛选 {len(compatible)} 款兼容CPU")
    
    def _update_combo_values(self, category: str, products: list):
        """更新下拉列表的选项"""
        widgets = self.config_widgets.get(category)
        if not widgets:
            return
        
        # 更新选项
        product_names = ["-- 请选择 --"] + [p.name for p in products]
        widgets['product_combo'].configure(values=product_names)
        
        # 更新products字典（用于价格查找）
        widgets['products'] = {p.name: p for p in products}
    
    def _reset_motherboard_list(self):
        """重置主板列表为全部"""
        if 'motherboard' in self._all_products:
            self._update_combo_values('motherboard', self._all_products['motherboard'])
    
    def _reset_cpu_list(self):
        """重置CPU列表为全部"""
        if 'cpu' in self._all_products:
            self._update_combo_values('cpu', self._all_products['cpu'])
    
    def _on_product_input(self, category: str):
        """手动输入产品名称回调"""
        widgets = self.config_widgets.get(category)
        if not widgets:
            return
        
        product_name = widgets['product_var'].get().strip()
        if not product_name or product_name == "-- 请选择 --":
            return
        
        # 检查是否在数据库中
        product = widgets['products'].get(product_name)
        if product:
            # 如果是已有产品，自动填充价格
            price = product.price_1month or product.price_1year or 0
            widgets['price_var'].set(str(int(price)))
        
        # 无论如何都更新项目
        self._update_item(category)
        self._update_summary()
    
    def _on_price_change(self, category: str):
        """单价变化回调 - 带防抖"""
        self._update_item(category)
        self._schedule_update_summary()
    
    def _on_qty_change(self, category: str):
        """数量变化回调 - 带防抖"""
        self._update_item(category)
        self._schedule_update_summary()
    
    def _schedule_update_summary(self):
        """调度汇总更新(防抖)"""
        if self._update_debounce_id:
            self.after_cancel(self._update_debounce_id)
        self._update_debounce_id = self.after(self.DEBOUNCE_MS, self._do_update_summary)
    
    def _do_update_summary(self):
        """执行汇总更新"""
        self._update_debounce_id = None
        self._update_summary()
    
    def _update_item(self, category: str):
        """更新单个配置项"""
        widgets = self.config_widgets.get(category)
        if not widgets:
            return
        
        product_name = widgets['product_var'].get().strip()
        if not product_name or product_name == "-- 请选择 --":
            # 清除该项
            if category in self.quotation_items:
                del self.quotation_items[category]
            widgets['subtotal_label'].configure(text="¥0")
            return
        
        # 获取价格和数量
        try:
            price = float(widgets['price_var'].get() or 0)
        except ValueError:
            price = 0
        
        try:
            qty = int(widgets['qty_var'].get() or 1)
        except ValueError:
            qty = 1
        
        subtotal = price * qty
        widgets['subtotal_label'].configure(text=f"¥{subtotal:.0f}")
        
        # 获取规格（如果是数据库产品）
        product = widgets['products'].get(product_name)
        spec = product.spec if product else ""
        
        # 保存到报价项
        self.quotation_items[category] = QuotationItem(
            category=category,
            name=product_name,
            spec=spec,
            quantity=qty,
            unit_price=price,
            subtotal=subtotal
        )
    
    def _update_summary(self):
        """更新汇总信息"""
        # 清空明细
        for widget in self.detail_frame.winfo_children():
            widget.destroy()
        
        # 计算总价
        total_cost = 0
        for category, item in self.quotation_items.items():
            total_cost += item.subtotal
            
            # 显示明细
            row = ctk.CTkFrame(self.detail_frame, fg_color="transparent")
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(row, text=item.name[:20], font=ctk.CTkFont(size=11), anchor="w").pack(side="left")
            ctk.CTkLabel(row, text=f"×{item.quantity}", font=ctk.CTkFont(size=11), text_color="gray").pack(side="left", padx=5)
            ctk.CTkLabel(row, text=f"¥{item.subtotal:.0f}", font=ctk.CTkFont(size=11), text_color="#3B82F6").pack(side="right")
        
        self.total_cost_label.configure(text=f"¥{total_cost:.0f}")
        
        # 计算利润
        try:
            profit_rate = float(self.profit_rate_var.get() or 5) / 100
        except ValueError:
            profit_rate = 0.05
        profit = total_cost * profit_rate
        self.profit_label.configure(text=f"¥{profit:.2f}")
        
        # 计算运费
        try:
            shipping = float(self.shipping_var.get() or 0)
        except ValueError:
            shipping = 0
        
        # 最终报价
        final_price = total_cost + profit + shipping
        self.final_price_label.configure(text=f"¥{final_price:.2f}")
    
    def _clear_all(self):
        """清空所有配置"""
        self.quotation_items.clear()
        
        for category, widgets in self.config_widgets.items():
            widgets['product_var'].set("-- 请选择 --")
            widgets['price_var'].set("0")
            widgets['qty_var'].set("1")
            widgets['subtotal_label'].configure(text="¥0")
        
        self._update_summary()
    
    def _save_quotation(self):
        """保存报价单"""
        if not self.quotation_items:
            messagebox.showwarning("提示", "请先选择配置")
            return
        
        # 计算总价
        total_cost = sum(item.subtotal for item in self.quotation_items.values())
        try:
            profit_rate = float(self.profit_rate_var.get() or 5) / 100
        except ValueError:
            profit_rate = 0.05
        profit = total_cost * profit_rate
        try:
            shipping = float(self.shipping_var.get() or 0)
        except ValueError:
            shipping = 0
        final_price = total_cost + profit + shipping
        
        # 创建报价单
        quotation = Quotation(
            budget=self.budget_var.get(),
            usage=self.usage_var.get(),
            style=self.style_var.get(),
            items=list(self.quotation_items.values()),
            total_cost=total_cost,
            profit_rate=profit_rate,
            profit=profit,
            shipping=shipping,
            final_price=final_price
        )
        
        self.db.add_quotation(quotation)
        messagebox.showinfo("成功", "报价单已保存！")
    
    def _export_quotation(self):
        """导出报价单"""
        if not self.quotation_items:
            messagebox.showwarning("提示", "请先选择配置")
            return
        
        try:
            from utils.export import export_quotation_image
            
            # 构建报价数据
            total_cost = sum(item.subtotal for item in self.quotation_items.values())
            try:
                profit_rate = float(self.profit_rate_var.get() or 5) / 100
            except ValueError:
                profit_rate = 0.05
            profit = total_cost * profit_rate
            try:
                shipping = float(self.shipping_var.get() or 0)
            except ValueError:
                shipping = 0
            final_price = total_cost + profit + shipping
            
            quotation = Quotation(
                budget=self.budget_var.get(),
                usage=self.usage_var.get(),
                style=self.style_var.get(),
                items=list(self.quotation_items.values()),
                total_cost=total_cost,
                profit_rate=profit_rate,
                profit=profit,
                shipping=shipping,
                final_price=final_price
            )
            
            filepath = export_quotation_image(quotation)
            messagebox.showinfo("成功", f"报价单已导出到：\n{filepath}")
        except Exception as e:
            messagebox.showerror("错误", f"导出失败：{str(e)}")
    
    def refresh(self):
        """刷新页面"""
        self.settings = self.db.get_settings()
        self._update_summary()
