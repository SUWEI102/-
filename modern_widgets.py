# -*- coding: utf-8 -*-
"""
现代化UI组件
玻璃卡片、渐变按钮、统计卡片、Toast通知等
"""
import customtkinter as ctk
from typing import Callable, Optional, Tuple
import math

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from ui.themes.modern_theme import Colors, Sizes, Fonts, Animation


class GlassCard(ctk.CTkFrame):
    """玻璃拟态卡片"""
    
    def __init__(
        self, 
        parent, 
        width: int = 200,
        height: int = 120,
        corner_radius: int = Sizes.RADIUS_LG,
        border_width: int = 1,
        **kwargs
    ):
        super().__init__(
            parent,
            width=width,
            height=height,
            corner_radius=corner_radius,
            border_width=border_width,
            fg_color=(Colors.BG_LIGHT_CARD, Colors.BG_DARK_CARD),
            border_color=(Colors.BORDER_LIGHT, Colors.BORDER_DARK),
            **kwargs
        )
        self.grid_propagate(False)


class GradientCard(ctk.CTkFrame):
    """渐变色卡片 - 用于统计数据展示"""
    
    def __init__(
        self,
        parent,
        title: str = "",
        value: str = "",
        icon: str = "",
        gradient_colors: Tuple[str, str] = Colors.CARD_GRADIENTS[0],
        width: int = 180,
        height: int = 100,
        **kwargs
    ):
        super().__init__(
            parent,
            width=width,
            height=height,
            corner_radius=Sizes.RADIUS_LG,
            fg_color=gradient_colors[0],
            **kwargs
        )
        self.grid_propagate(False)
        
        self._title = title
        self._value = value
        self._icon = icon
        
        self._create_content()
    
    def _create_content(self):
        """创建卡片内容"""
        # 图标
        if self._icon:
            icon_label = ctk.CTkLabel(
                self,
                text=self._icon,
                font=ctk.CTkFont(size=28),
                text_color="#FFFFFF"
            )
            icon_label.place(relx=0.1, rely=0.25, anchor="w")
        
        # 数值
        self.value_label = ctk.CTkLabel(
            self,
            text=self._value,
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_XXL, weight="bold"),
            text_color="#FFFFFF"
        )
        self.value_label.place(relx=0.5, rely=0.45, anchor="center")
        
        # 标题
        title_label = ctk.CTkLabel(
            self,
            text=self._title,
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_SM),
            text_color="rgba(255,255,255,0.85)"
        )
        title_label.place(relx=0.5, rely=0.75, anchor="center")
    
    def set_value(self, value: str):
        """更新数值"""
        self._value = value
        self.value_label.configure(text=value)


class ModernButton(ctk.CTkButton):
    """现代化按钮 - 带悬浮动画效果"""
    
    def __init__(
        self,
        parent,
        text: str = "",
        icon: str = "",
        command: Callable = None,
        style: str = "primary",  # primary, secondary, success, danger, ghost
        size: str = "md",  # sm, md, lg
        **kwargs
    ):
        # 样式配置
        styles = {
            "primary": {
                "fg_color": Colors.PRIMARY,
                "hover_color": Colors.PRIMARY_DARK,
                "text_color": "#FFFFFF"
            },
            "secondary": {
                "fg_color": (Colors.BG_LIGHT_SECONDARY, Colors.BG_DARK_TERTIARY),
                "hover_color": (Colors.BORDER_LIGHT, Colors.BORDER_DARK),
                "text_color": (Colors.TEXT_LIGHT, Colors.TEXT_DARK)
            },
            "success": {
                "fg_color": Colors.SUCCESS,
                "hover_color": "#059669",
                "text_color": "#FFFFFF"
            },
            "danger": {
                "fg_color": Colors.ERROR,
                "hover_color": "#DC2626",
                "text_color": "#FFFFFF"
            },
            "ghost": {
                "fg_color": "transparent",
                "hover_color": (Colors.BG_LIGHT_SECONDARY, Colors.BG_DARK_TERTIARY),
                "text_color": (Colors.TEXT_LIGHT, Colors.TEXT_DARK)
            }
        }
        
        sizes = {
            "sm": {"height": Sizes.BTN_HEIGHT_SM, "font_size": Fonts.SIZE_SM, "corner_radius": Sizes.RADIUS_SM},
            "md": {"height": Sizes.BTN_HEIGHT_MD, "font_size": Fonts.SIZE_MD, "corner_radius": Sizes.RADIUS_MD},
            "lg": {"height": Sizes.BTN_HEIGHT_LG, "font_size": Fonts.SIZE_LG, "corner_radius": Sizes.RADIUS_LG}
        }
        
        style_config = styles.get(style, styles["primary"])
        size_config = sizes.get(size, sizes["md"])
        
        display_text = f"{icon}  {text}" if icon else text
        
        super().__init__(
            parent,
            text=display_text,
            command=command,
            height=size_config["height"],
            corner_radius=size_config["corner_radius"],
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=size_config["font_size"]),
            fg_color=style_config["fg_color"],
            hover_color=style_config["hover_color"],
            text_color=style_config["text_color"],
            **kwargs
        )


class StatCard(ctk.CTkFrame):
    """统计卡片 - 带图标和动画"""
    
    def __init__(
        self,
        parent,
        title: str = "",
        value: str = "0",
        icon: str = "📊",
        color: str = Colors.PRIMARY,
        trend: str = "",  # "+5%" 或 "-3%"
        **kwargs
    ):
        super().__init__(
            parent,
            corner_radius=Sizes.RADIUS_LG,
            fg_color=(Colors.BG_LIGHT_CARD, Colors.BG_DARK_CARD),
            border_width=1,
            border_color=(Colors.BORDER_LIGHT, Colors.BORDER_DARK),
            **kwargs
        )
        
        self._title = title
        self._value = value
        self._icon = icon
        self._color = color
        self._trend = trend
        
        self._create_content()
        
        # 绑定悬浮效果
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
    
    def _create_content(self):
        """创建内容"""
        self.grid_columnconfigure(0, weight=1)
        
        # 顶部：图标
        icon_frame = ctk.CTkFrame(self, fg_color=self._color, corner_radius=Sizes.RADIUS_MD, width=50, height=50)
        icon_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        icon_frame.grid_propagate(False)
        
        icon_label = ctk.CTkLabel(icon_frame, text=self._icon, font=ctk.CTkFont(size=24))
        icon_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # 数值
        self.value_label = ctk.CTkLabel(
            self,
            text=self._value,
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_XXL, weight="bold"),
            text_color=(Colors.TEXT_LIGHT, Colors.TEXT_DARK)
        )
        self.value_label.grid(row=1, column=0, padx=20, pady=(5, 0), sticky="w")
        
        # 底部：标题和趋势
        bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        bottom_frame.grid(row=2, column=0, padx=20, pady=(5, 20), sticky="ew")
        
        title_label = ctk.CTkLabel(
            bottom_frame,
            text=self._title,
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_SM),
            text_color=(Colors.TEXT_LIGHT_SECONDARY, Colors.TEXT_DARK_SECONDARY)
        )
        title_label.pack(side="left")
        
        if self._trend:
            trend_color = Colors.SUCCESS if self._trend.startswith("+") else Colors.ERROR
            trend_label = ctk.CTkLabel(
                bottom_frame,
                text=self._trend,
                font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_XS),
                text_color=trend_color
            )
            trend_label.pack(side="right")
    
    def _on_enter(self, event):
        """鼠标进入效果"""
        self.configure(border_color=self._color)
    
    def _on_leave(self, event):
        """鼠标离开效果"""
        self.configure(border_color=(Colors.BORDER_LIGHT, Colors.BORDER_DARK))
    
    def set_value(self, value: str):
        """更新数值"""
        self._value = value
        self.value_label.configure(text=value)


class Toast(ctk.CTkFrame):
    """Toast通知组件"""
    
    def __init__(
        self,
        parent,
        message: str = "",
        toast_type: str = "info",  # info, success, warning, error
        duration: int = 3000,  # 显示时长(ms)
        **kwargs
    ):
        type_config = {
            "info": {"icon": "ℹ️", "color": Colors.PRIMARY},
            "success": {"icon": "✅", "color": Colors.SUCCESS},
            "warning": {"icon": "⚠️", "color": Colors.WARNING},
            "error": {"icon": "❌", "color": Colors.ERROR}
        }
        
        config = type_config.get(toast_type, type_config["info"])
        
        super().__init__(
            parent,
            corner_radius=Sizes.RADIUS_MD,
            fg_color=(Colors.BG_LIGHT_CARD, Colors.BG_DARK_SECONDARY),
            border_width=1,
            border_color=config["color"],
            **kwargs
        )
        
        # 内容
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(padx=15, pady=10, fill="x")
        
        # 图标
        icon_label = ctk.CTkLabel(
            content_frame,
            text=config["icon"],
            font=ctk.CTkFont(size=18)
        )
        icon_label.pack(side="left", padx=(0, 10))
        
        # 消息
        msg_label = ctk.CTkLabel(
            content_frame,
            text=message,
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_MD),
            text_color=(Colors.TEXT_LIGHT, Colors.TEXT_DARK)
        )
        msg_label.pack(side="left", fill="x", expand=True)
        
        # 关闭按钮
        close_btn = ctk.CTkButton(
            content_frame,
            text="×",
            width=24,
            height=24,
            corner_radius=12,
            fg_color="transparent",
            hover_color=(Colors.BG_LIGHT_SECONDARY, Colors.BG_DARK_TERTIARY),
            text_color=(Colors.TEXT_LIGHT_SECONDARY, Colors.TEXT_DARK_SECONDARY),
            command=self.destroy
        )
        close_btn.pack(side="right")
        
        # 自动消失
        if duration > 0:
            self.after(duration, self._fade_out)
    
    def _fade_out(self):
        """淡出效果"""
        try:
            self.destroy()
        except:
            pass


class SearchEntry(ctk.CTkFrame):
    """现代搜索框 - 带图标、清除按钮和防抖"""
    
    DEBOUNCE_MS = 300  # 防抖延迟(ms)
    
    def __init__(
        self,
        parent,
        placeholder: str = "搜索...",
        width: int = 300,
        on_search: Callable = None,
        debounce: int = 300,  # 防抖延迟(ms)
        **kwargs
    ):
        super().__init__(
            parent,
            corner_radius=Sizes.RADIUS_MD,
            fg_color=(Colors.BG_LIGHT_SECONDARY, Colors.BG_DARK_TERTIARY),
            height=40,
            **kwargs
        )
        
        self._on_search = on_search
        self._debounce_ms = debounce
        self._debounce_id = None  # 防抖定时器ID
        self.grid_propagate(False)
        
        # 搜索图标
        icon_label = ctk.CTkLabel(
            self,
            text="🔍",
            font=ctk.CTkFont(size=14),
            width=30
        )
        icon_label.pack(side="left", padx=(10, 0))
        
        # 输入框
        self.entry = ctk.CTkEntry(
            self,
            placeholder_text=placeholder,
            border_width=0,
            fg_color="transparent",
            width=width - 80,
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_MD)
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=5)
        
        # 绑定回车搜索
        self.entry.bind("<Return>", self._do_search)
        self.entry.bind("<KeyRelease>", self._on_key)
        
        # 清除按钮
        self.clear_btn = ctk.CTkButton(
            self,
            text="×",
            width=24,
            height=24,
            corner_radius=12,
            fg_color="transparent",
            hover_color=(Colors.BORDER_LIGHT, Colors.BORDER_DARK),
            text_color=(Colors.TEXT_LIGHT_SECONDARY, Colors.TEXT_DARK_SECONDARY),
            command=self._clear
        )
        # 初始隐藏
        self._update_clear_btn()
    
    def _on_key(self, event):
        """键入时检查是否显示清除按钮 - 带防抖"""
        self._update_clear_btn()
        
        # 取消之前的延迟搜索
        if self._debounce_id:
            self.after_cancel(self._debounce_id)
        
        # 设置新的延迟搜索
        if self._on_search:
            self._debounce_id = self.after(self._debounce_ms, self._debounced_search)
    
    def _debounced_search(self):
        """防抖后的搜索"""
        self._debounce_id = None
        if self._on_search:
            self._on_search(self.entry.get())
    
    def _update_clear_btn(self):
        """更新清除按钮显示状态"""
        if self.entry.get():
            self.clear_btn.pack(side="right", padx=(0, 5))
        else:
            self.clear_btn.pack_forget()
    
    def _clear(self):
        """清除输入"""
        # 取消延迟搜索
        if self._debounce_id:
            self.after_cancel(self._debounce_id)
            self._debounce_id = None
        
        self.entry.delete(0, "end")
        self._update_clear_btn()
        if self._on_search:
            self._on_search("")
    
    def _do_search(self, event=None):
        """执行搜索(回车触发，立即搜索)"""
        # 取消延迟搜索
        if self._debounce_id:
            self.after_cancel(self._debounce_id)
            self._debounce_id = None
        
        if self._on_search:
            self._on_search(self.entry.get())
    
    def get(self) -> str:
        """获取输入值"""
        return self.entry.get()
    
    def set(self, value: str):
        """设置输入值"""
        self.entry.delete(0, "end")
        self.entry.insert(0, value)
        self._update_clear_btn()


class ModernTable(ctk.CTkScrollableFrame):
    """现代化表格组件"""
    
    def __init__(
        self,
        parent,
        columns: list,
        column_widths: list = None,
        on_select: Callable = None,
        on_double_click: Callable = None,
        **kwargs
    ):
        super().__init__(parent, **kwargs)
        
        self._columns = columns
        self._column_widths = column_widths or [150] * len(columns)
        self._on_select = on_select
        self._on_double_click = on_double_click
        self._rows = []
        self._selected_row = None
        self._row_frames = []
        
        # 配置列权重
        for i in range(len(columns)):
            self.grid_columnconfigure(i, weight=1, minsize=self._column_widths[i])
        
        # 创建表头
        self._create_header()
    
    def _create_header(self):
        """创建表头"""
        header_frame = ctk.CTkFrame(
            self,
            fg_color=(Colors.BG_LIGHT_SECONDARY, Colors.BG_DARK_TERTIARY),
            corner_radius=0,
            height=40
        )
        header_frame.grid(row=0, column=0, columnspan=len(self._columns), sticky="ew", pady=(0, 2))
        
        for i, col in enumerate(self._columns):
            header_frame.grid_columnconfigure(i, weight=1, minsize=self._column_widths[i])
            label = ctk.CTkLabel(
                header_frame,
                text=col,
                font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_SM, weight="bold"),
                text_color=(Colors.TEXT_LIGHT, Colors.TEXT_DARK)
            )
            label.grid(row=0, column=i, padx=10, pady=10, sticky="w")
    
    def add_row(self, values: list, data: any = None):
        """添加一行数据"""
        row_idx = len(self._row_frames) + 1
        
        bg_color = (Colors.BG_LIGHT_CARD, Colors.BG_DARK_CARD) if row_idx % 2 == 0 else \
                   (Colors.BG_LIGHT_SECONDARY, Colors.BG_DARK_SECONDARY)
        
        row_frame = ctk.CTkFrame(
            self,
            fg_color=bg_color,
            corner_radius=0,
            height=45
        )
        row_frame.grid(row=row_idx, column=0, columnspan=len(self._columns), sticky="ew", pady=1)
        row_frame.grid_propagate(False)
        
        for i in range(len(self._columns)):
            row_frame.grid_columnconfigure(i, weight=1, minsize=self._column_widths[i])
        
        # 存储数据
        row_frame._data = data
        row_frame._values = values
        
        # 绑定事件
        row_frame.bind("<Button-1>", lambda e, rf=row_frame: self._select_row(rf))
        row_frame.bind("<Double-Button-1>", lambda e, rf=row_frame: self._double_click(rf))
        row_frame.bind("<Enter>", lambda e, rf=row_frame: self._on_row_enter(rf))
        row_frame.bind("<Leave>", lambda e, rf=row_frame: self._on_row_leave(rf))
        
        # 添加单元格
        for i, val in enumerate(values):
            cell = ctk.CTkLabel(
                row_frame,
                text=str(val)[:30] if val else "-",
                font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_SM),
                text_color=(Colors.TEXT_LIGHT, Colors.TEXT_DARK),
                anchor="w"
            )
            cell.grid(row=0, column=i, padx=10, pady=10, sticky="w")
            cell.bind("<Button-1>", lambda e, rf=row_frame: self._select_row(rf))
            cell.bind("<Double-Button-1>", lambda e, rf=row_frame: self._double_click(rf))
        
        self._row_frames.append(row_frame)
    
    def _select_row(self, row_frame):
        """选择行"""
        # 取消之前的选择
        if self._selected_row:
            self._selected_row.configure(
                fg_color=(Colors.BG_LIGHT_CARD, Colors.BG_DARK_CARD) 
                if self._row_frames.index(self._selected_row) % 2 == 1 else 
                (Colors.BG_LIGHT_SECONDARY, Colors.BG_DARK_SECONDARY)
            )
        
        # 选中当前行
        self._selected_row = row_frame
        row_frame.configure(fg_color=(Colors.PRIMARY_LIGHT, Colors.PRIMARY_DARK))
        
        if self._on_select:
            self._on_select(row_frame._data)
    
    def _double_click(self, row_frame):
        """双击行"""
        if self._on_double_click:
            self._on_double_click(row_frame._data)
    
    def _on_row_enter(self, row_frame):
        """鼠标进入行"""
        if row_frame != self._selected_row:
            row_frame.configure(fg_color=(Colors.BG_LIGHT_SECONDARY, Colors.BG_DARK_TERTIARY))
    
    def _on_row_leave(self, row_frame):
        """鼠标离开行"""
        if row_frame != self._selected_row:
            idx = self._row_frames.index(row_frame)
            bg_color = (Colors.BG_LIGHT_CARD, Colors.BG_DARK_CARD) if idx % 2 == 1 else \
                       (Colors.BG_LIGHT_SECONDARY, Colors.BG_DARK_SECONDARY)
            row_frame.configure(fg_color=bg_color)
    
    def clear(self):
        """清空表格"""
        for row_frame in self._row_frames:
            row_frame.destroy()
        self._row_frames = []
        self._selected_row = None
    
    def get_selected(self):
        """获取选中的数据"""
        if self._selected_row:
            return self._selected_row._data
        return None
