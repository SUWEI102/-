# -*- coding: utf-8 -*-
"""
主窗口界面 - 现代化UI
"""
import customtkinter as ctk
from typing import Dict, Callable
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import UI_CONFIG, PRODUCT_CATEGORIES
from database.db_manager import DatabaseManager
from ui.themes.modern_theme import Colors, Sizes, Fonts, Icons


class MainWindow(ctk.CTk):
    """主窗口 - 现代化设计"""
    
    def __init__(self):
        super().__init__()
        
        # 数据库
        self.db = DatabaseManager()
        
        # 配置窗口
        self.title(UI_CONFIG["window_title"])
        self.geometry(UI_CONFIG["window_size"])
        self.minsize(UI_CONFIG["min_width"], UI_CONFIG["min_height"])
        
        # 设置主题
        ctk.set_appearance_mode(UI_CONFIG["theme"])
        ctk.set_default_color_theme(UI_CONFIG["color_theme"])
        
        # 设置窗口背景色
        self.configure(fg_color=Colors.BG_DARK)
        
        # 设置窗口图标
        self._set_window_icon()
        
        # 页面容器
        self.pages: Dict[str, ctk.CTkFrame] = {}
        self.current_page = None
        
        # 创建界面
        self._create_layout()
        self._create_navigation()
        self._create_pages()
        
        # 默认显示首页
        self.show_page("home")
    
    def _set_window_icon(self):
        """设置窗口图标"""
        try:
            # 尝试加载图标
            icon_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
                                     "assets", "icons", "app.ico")
            if os.path.exists(icon_path):
                self.iconbitmap(icon_path)
        except:
            pass
    
    def _create_layout(self):
        """创建主布局"""
        # 配置网格
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # 左侧导航栏 - 渐变背景
        self.nav_frame = ctk.CTkFrame(
            self, 
            width=Sizes.SIDEBAR_WIDTH, 
            corner_radius=0,
            fg_color=Colors.BG_DARK_SECONDARY
        )
        self.nav_frame.grid(row=0, column=0, sticky="nsew")
        self.nav_frame.grid_rowconfigure(12, weight=1)  # 弹性空间
        self.nav_frame.grid_propagate(False)
        
        # 右侧内容区 - 带圆角
        self.content_frame = ctk.CTkFrame(
            self, 
            corner_radius=Sizes.RADIUS_LG,
            fg_color=Colors.BG_DARK
        )
        self.content_frame.grid(row=0, column=1, sticky="nsew", padx=(0, 10), pady=10)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)
    
    def _create_navigation(self):
        """创建导航栏 - 现代化设计"""
        # Logo区域
        logo_frame = ctk.CTkFrame(self.nav_frame, fg_color="transparent")
        logo_frame.grid(row=0, column=0, padx=15, pady=(25, 10), sticky="ew")
        
        # Logo图标背景
        logo_icon_bg = ctk.CTkFrame(
            logo_frame, 
            width=50, height=50, 
            corner_radius=12,
            fg_color=Colors.PRIMARY
        )
        logo_icon_bg.pack(side="left")
        logo_icon_bg.pack_propagate(False)
        
        logo_icon = ctk.CTkLabel(
            logo_icon_bg,
            text="速",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=24, weight="bold"),
            text_color="#FFFFFF"
        )
        logo_icon.place(relx=0.5, rely=0.5, anchor="center")
        
        # 标题文字
        title_frame = ctk.CTkFrame(logo_frame, fg_color="transparent")
        title_frame.pack(side="left", padx=(12, 0))
        
        logo_label = ctk.CTkLabel(
            title_frame,
            text="速维电脑",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=20, weight="bold"),
            text_color=Colors.TEXT_DARK
        )
        logo_label.pack(anchor="w")
        
        subtitle = ctk.CTkLabel(
            title_frame,
            text="报价管理系统",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=11),
            text_color=Colors.TEXT_DARK_SECONDARY
        )
        subtitle.pack(anchor="w")
        
        # 分隔线
        separator = ctk.CTkFrame(
            self.nav_frame, 
            height=1, 
            fg_color=Colors.BORDER_DARK
        )
        separator.grid(row=1, column=0, sticky="ew", padx=15, pady=15)
        
        # 导航按钮
        nav_items = [
            (Icons.HOME, "首  页", "home"),
            (Icons.QUOTATION, "配置单", "quotation"),
            (Icons.PRODUCT, "产品管理", "products"),
            (Icons.SEARCH, "快速查询", "search"),
            (Icons.PRESET, "整机方案", "preset"),
            (Icons.HISTORY, "历史记录", "history"),
            (Icons.SETTINGS, "系统设置", "settings"),
        ]
        
        self.nav_buttons = {}
        for i, (icon, text, page_id) in enumerate(nav_items):
            btn = ctk.CTkButton(
                self.nav_frame,
                text=f"  {icon}   {text}",
                font=ctk.CTkFont(family=Fonts.FAMILY[0], size=14),
                anchor="w",
                height=45,
                corner_radius=Sizes.RADIUS_MD,
                fg_color="transparent",
                text_color=Colors.TEXT_DARK_SECONDARY,
                hover_color=Colors.BG_DARK_TERTIARY,
                command=lambda p=page_id: self.show_page(p)
            )
            btn.grid(row=i+2, column=0, padx=10, pady=3, sticky="ew")
            self.nav_buttons[page_id] = btn
        
        # 底部信息卡片
        footer_frame = ctk.CTkFrame(
            self.nav_frame,
            fg_color=Colors.BG_DARK_TERTIARY,
            corner_radius=Sizes.RADIUS_MD
        )
        footer_frame.grid(row=20, column=0, padx=10, pady=(10, 15), sticky="ew")
        
        version_label = ctk.CTkLabel(
            footer_frame,
            text=f"{Icons.SPARKLE} v2.0.0 现代版",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=11),
            text_color=Colors.TEXT_DARK_SECONDARY
        )
        version_label.pack(pady=12)
    
    def _create_pages(self):
        """创建各功能页面"""
        from ui.pages.home_page import HomePage
        from ui.pages.quotation_page import QuotationPage
        from ui.pages.product_page import ProductPage
        from ui.pages.search_page import SearchPage
        from ui.pages.preset_page import PresetPage
        from ui.pages.history_page import HistoryPage
        from ui.pages.settings_page import SettingsPage
        
        # 创建页面实例
        self.pages["home"] = HomePage(self.content_frame, self.db)
        self.pages["quotation"] = QuotationPage(self.content_frame, self.db)
        self.pages["products"] = ProductPage(self.content_frame, self.db)
        self.pages["search"] = SearchPage(self.content_frame, self.db)
        self.pages["preset"] = PresetPage(self.content_frame, self.db)
        self.pages["history"] = HistoryPage(self.content_frame, self.db)
        self.pages["settings"] = SettingsPage(self.content_frame, self.db, self)
    
    def show_page(self, page_id: str):
        """显示指定页面"""
        # 隐藏当前页面
        if self.current_page and self.current_page in self.pages:
            self.pages[self.current_page].grid_forget()
        
        # 显示新页面
        if page_id in self.pages:
            self.pages[page_id].grid(row=0, column=0, sticky="nsew")
            self.current_page = page_id
            
            # 刷新页面数据
            if hasattr(self.pages[page_id], 'refresh'):
                self.pages[page_id].refresh()
        
        # 更新导航按钮状态
        for btn_id, btn in self.nav_buttons.items():
            if btn_id == page_id:
                btn.configure(
                    fg_color=Colors.PRIMARY,
                    text_color="#FFFFFF"
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=Colors.TEXT_DARK_SECONDARY
                )
    
    def change_theme(self, theme: str):
        """切换主题"""
        ctk.set_appearance_mode(theme)


def run_app():
    """运行应用"""
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    run_app()
