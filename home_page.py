# -*- coding: utf-8 -*-
"""
首页 - 现代化仪表盘
"""
import customtkinter as ctk
from datetime import datetime

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from config import COMPANY_INFO, PRODUCT_CATEGORIES
from database.db_manager import DatabaseManager
from ui.themes.modern_theme import Colors, Sizes, Fonts, Icons
from ui.components.modern_widgets import StatCard, ModernButton, GlassCard


class HomePage(ctk.CTkFrame):
    """首页 - 现代化设计"""
    
    def __init__(self, parent, db: DatabaseManager):
        super().__init__(parent, fg_color="transparent")
        self.db = db
        self._create_ui()
    
    def _create_ui(self):
        """创建界面"""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        # 顶部欢迎区
        self._create_header()
        
        # 统计卡片区
        self._create_stats_cards()
        
        # 中部内容区
        self._create_middle_section()
        
        # 底部信息
        self._create_footer()
    
    def _create_header(self):
        """创建顶部欢迎区 - 现代化设计"""
        header_frame = ctk.CTkFrame(
            self,
            fg_color=Colors.BG_DARK_SECONDARY,
            corner_radius=Sizes.RADIUS_LG
        )
        header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        header_frame.grid_columnconfigure(1, weight=1)
        
        # 左侧内容
        left_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        left_frame.grid(row=0, column=0, padx=25, pady=25, sticky="w")
        
        # 问候语
        greeting = self._get_greeting()
        greeting_label = ctk.CTkLabel(
            left_frame,
            text=f"{greeting}，欢迎回来 {Icons.SPARKLE}",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_LG),
            text_color=Colors.TEXT_DARK_SECONDARY
        )
        greeting_label.pack(anchor="w")
        
        # 标题
        title_label = ctk.CTkLabel(
            left_frame,
            text=f"{COMPANY_INFO['name']} 报价系统",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_TITLE, weight="bold"),
            text_color=Colors.TEXT_DARK
        )
        title_label.pack(anchor="w", pady=(5, 0))
        
        # 日期时间
        self.time_label = ctk.CTkLabel(
            left_frame,
            text=datetime.now().strftime("%Y年%m月%d日 %A %H:%M:%S"),
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_SM),
            text_color=Colors.TEXT_DARK_SECONDARY
        )
        self.time_label.pack(anchor="w", pady=(8, 0))
        
        # 右侧装饰图标
        deco_frame = ctk.CTkFrame(
            header_frame,
            width=100, height=100,
            corner_radius=50,
            fg_color=Colors.PRIMARY
        )
        deco_frame.grid(row=0, column=1, padx=30, pady=20, sticky="e")
        deco_frame.grid_propagate(False)
        
        deco_icon = ctk.CTkLabel(
            deco_frame,
            text="💻",
            font=ctk.CTkFont(size=48)
        )
        deco_icon.place(relx=0.5, rely=0.5, anchor="center")
        
        # 启动时间更新
        self._update_time()
    
    def _get_greeting(self):
        """根据时间获取问候语"""
        hour = datetime.now().hour
        if 5 <= hour < 12:
            return "早上好"
        elif 12 <= hour < 18:
            return "下午好"
        else:
            return "晚上好"
    
    def _update_time(self):
        """更新时间显示"""
        weekdays = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
        now = datetime.now()
        weekday = weekdays[now.weekday()]
        self.time_label.configure(text=now.strftime(f"%Y年%m月%d日 {weekday} %H:%M:%S"))
        self.after(1000, self._update_time)
    
    def _create_stats_cards(self):
        """创建统计卡片 - 渐变色卡片"""
        cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        cards_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        
        for i in range(4):
            cards_frame.grid_columnconfigure(i, weight=1)
        
        # 获取统计数据
        stats = self.db.get_statistics()
        
        # 卡片配置
        cards_config = [
            {
                "icon": Icons.PRODUCT,
                "title": "产品总数",
                "value": str(stats['product_count']),
                "color": Colors.CARD_GRADIENTS[0][0],
            },
            {
                "icon": Icons.QUOTATION,
                "title": "今日报价",
                "value": str(stats['today_quotations']),
                "color": Colors.CARD_GRADIENTS[1][0],
            },
            {
                "icon": Icons.CHART,
                "title": "产品分类",
                "value": str(len(PRODUCT_CATEGORIES)),
                "color": Colors.CARD_GRADIENTS[2][0],
            },
            {
                "icon": Icons.CALENDAR,
                "title": "最近更新",
                "value": datetime.now().strftime("%m-%d"),
                "color": Colors.CARD_GRADIENTS[4][0],
            },
        ]
        
        self.stat_cards = {}
        for i, config in enumerate(cards_config):
            card = StatCard(
                cards_frame,
                title=config["title"],
                value=config["value"],
                icon=config["icon"],
                color=config["color"],
            )
            card.grid(row=0, column=i, padx=8, pady=5, sticky="nsew")
            self.stat_cards[config["title"]] = card
    
    def _create_middle_section(self):
        """创建中部内容区"""
        middle_frame = ctk.CTkFrame(self, fg_color="transparent")
        middle_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=10)
        middle_frame.grid_columnconfigure(0, weight=2)
        middle_frame.grid_columnconfigure(1, weight=1)
        middle_frame.grid_rowconfigure(0, weight=1)
        
        # 左侧：快捷操作
        self._create_quick_actions(middle_frame)
        
        # 右侧：公司信息
        self._create_company_info(middle_frame)
    
    def _create_quick_actions(self, parent):
        """创建快捷操作区"""
        actions_frame = ctk.CTkFrame(
            parent,
            fg_color=Colors.BG_DARK_SECONDARY,
            corner_radius=Sizes.RADIUS_LG
        )
        actions_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        # 标题
        title_frame = ctk.CTkFrame(actions_frame, fg_color="transparent")
        title_frame.pack(fill="x", padx=20, pady=(20, 15))
        
        title_label = ctk.CTkLabel(
            title_frame,
            text=f"{Icons.LIGHTNING} 快捷操作",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_XL, weight="bold"),
            text_color=Colors.TEXT_DARK
        )
        title_label.pack(side="left")
        
        # 操作按钮区域
        btns_frame = ctk.CTkFrame(actions_frame, fg_color="transparent")
        btns_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        actions = [
            (Icons.QUOTATION, "新建报价单", "创建新的电脑配置报价单", "primary", self._goto_quotation),
            (Icons.SEARCH, "快速查价", "搜索产品价格信息", "secondary", self._goto_search),
            (Icons.PRODUCT, "产品管理", "管理产品库和价格", "secondary", self._goto_products),
            (Icons.PRESET, "整机方案", "查看预设整机配置", "secondary", self._goto_preset),
        ]
        
        for i, (icon, title, desc, style, cmd) in enumerate(actions):
            btn_container = ctk.CTkFrame(btns_frame, fg_color="transparent")
            btn_container.pack(fill="x", pady=8)
            
            btn = ModernButton(
                btn_container,
                text=title,
                icon=icon,
                style=style,
                size="lg",
                command=cmd
            )
            btn.pack(side="left", fill="x", expand=True)
            
            desc_label = ctk.CTkLabel(
                btn_container,
                text=desc,
                font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_XS),
                text_color=Colors.TEXT_DARK_SECONDARY,
                width=150
            )
            desc_label.pack(side="right", padx=(15, 0))
    
    def _create_company_info(self, parent):
        """创建公司信息区"""
        info_frame = ctk.CTkFrame(
            parent,
            fg_color=Colors.BG_DARK_SECONDARY,
            corner_radius=Sizes.RADIUS_LG
        )
        info_frame.grid(row=0, column=1, sticky="nsew")
        
        # 标题
        title_label = ctk.CTkLabel(
            info_frame,
            text=f"{Icons.PHONE} 联系信息",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_XL, weight="bold"),
            text_color=Colors.TEXT_DARK
        )
        title_label.pack(anchor="w", padx=20, pady=(20, 15))
        
        # 信息列表
        info_items = [
            (Icons.LOCATION, "地址", COMPANY_INFO['address']),
            (Icons.PHONE, "电话", f"{COMPANY_INFO['phone']}"),
            (Icons.USER, "销售", COMPANY_INFO['sales']),
            (Icons.MONEY, "商务", f"{COMPANY_INFO['business_phone']}"),
            (Icons.USER, "商务联系", COMPANY_INFO['business_contact']),
        ]
        
        for icon, label, value in info_items:
            item_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
            item_frame.pack(fill="x", padx=20, pady=6)
            
            icon_label = ctk.CTkLabel(
                item_frame,
                text=icon,
                font=ctk.CTkFont(size=14),
                width=25
            )
            icon_label.pack(side="left")
            
            label_text = ctk.CTkLabel(
                item_frame,
                text=label,
                font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_SM),
                text_color=Colors.TEXT_DARK_SECONDARY,
                width=50
            )
            label_text.pack(side="left", padx=(5, 10))
            
            value_text = ctk.CTkLabel(
                item_frame,
                text=value,
                font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_SM),
                text_color=Colors.TEXT_DARK
            )
            value_text.pack(side="left")
    
    def _create_footer(self):
        """创建底部信息"""
        footer_frame = ctk.CTkFrame(self, fg_color="transparent", height=30)
        footer_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=(5, 10))
        
        footer_label = ctk.CTkLabel(
            footer_frame,
            text=f"{Icons.STAR} 速维电脑报价系统 v2.0 - 专业电脑报价解决方案",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_XS),
            text_color=Colors.TEXT_DARK_SECONDARY
        )
        footer_label.pack()
    
    def _goto_quotation(self):
        """跳转到配置单页面"""
        self.master.master.show_page("quotation")
    
    def _goto_search(self):
        """跳转到搜索页面"""
        self.master.master.show_page("search")
    
    def _goto_products(self):
        """跳转到产品管理页面"""
        self.master.master.show_page("products")
    
    def _goto_preset(self):
        """跳转到整机方案页面"""
        self.master.master.show_page("preset")
    
    def refresh(self):
        """刷新页面数据"""
        stats = self.db.get_statistics()
        if "产品总数" in self.stat_cards:
            self.stat_cards["产品总数"].set_value(str(stats['product_count']))
        if "今日报价" in self.stat_cards:
            self.stat_cards["今日报价"].set_value(str(stats['today_quotations']))
