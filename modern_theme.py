# -*- coding: utf-8 -*-
"""
现代化主题配置
玻璃拟态风格 + 渐变色彩
"""

# ============ 颜色方案 ============
class Colors:
    """颜色常量"""
    # 主色调 - 科技蓝紫渐变
    PRIMARY = "#6366F1"       # 靛蓝
    PRIMARY_LIGHT = "#818CF8"
    PRIMARY_DARK = "#4F46E5"
    
    # 强调色
    ACCENT = "#8B5CF6"        # 紫色
    ACCENT_LIGHT = "#A78BFA"
    
    # 成功/警告/错误
    SUCCESS = "#10B981"
    SUCCESS_LIGHT = "#34D399"
    WARNING = "#F59E0B"
    WARNING_LIGHT = "#FBBF24"
    ERROR = "#EF4444"
    ERROR_LIGHT = "#F87171"
    
    # 背景色 - 深色模式
    BG_DARK = "#0F172A"       # 深蓝黑
    BG_DARK_SECONDARY = "#1E293B"
    BG_DARK_TERTIARY = "#334155"
    BG_DARK_CARD = "#1E293B"
    
    # 背景色 - 浅色模式  
    BG_LIGHT = "#F8FAFC"
    BG_LIGHT_SECONDARY = "#F1F5F9"
    BG_LIGHT_CARD = "#FFFFFF"
    
    # 文字颜色
    TEXT_DARK = "#F8FAFC"
    TEXT_DARK_SECONDARY = "#94A3B8"
    TEXT_LIGHT = "#1E293B"
    TEXT_LIGHT_SECONDARY = "#64748B"
    
    # 边框
    BORDER_DARK = "#334155"
    BORDER_LIGHT = "#E2E8F0"
    
    # 渐变色组
    GRADIENT_1 = ("#6366F1", "#8B5CF6")  # 蓝紫
    GRADIENT_2 = ("#06B6D4", "#3B82F6")  # 青蓝
    GRADIENT_3 = ("#10B981", "#06B6D4")  # 青绿
    GRADIENT_4 = ("#F59E0B", "#EF4444")  # 橙红
    
    # 卡片渐变背景
    CARD_GRADIENTS = [
        ("#3B82F6", "#1D4ED8"),  # 蓝色卡片
        ("#10B981", "#059669"),  # 绿色卡片
        ("#F59E0B", "#D97706"),  # 橙色卡片
        ("#EF4444", "#DC2626"),  # 红色卡片
        ("#8B5CF6", "#7C3AED"),  # 紫色卡片
        ("#06B6D4", "#0891B2"),  # 青色卡片
    ]


# ============ 尺寸配置 ============
class Sizes:
    """尺寸常量"""
    # 圆角
    RADIUS_SM = 6
    RADIUS_MD = 10
    RADIUS_LG = 16
    RADIUS_XL = 24
    
    # 间距
    PADDING_SM = 8
    PADDING_MD = 16
    PADDING_LG = 24
    PADDING_XL = 32
    
    # 侧边栏
    SIDEBAR_WIDTH = 220
    SIDEBAR_COLLAPSED = 70
    
    # 卡片
    CARD_MIN_HEIGHT = 120
    
    # 按钮
    BTN_HEIGHT_SM = 32
    BTN_HEIGHT_MD = 40
    BTN_HEIGHT_LG = 48


# ============ 字体配置 ============
class Fonts:
    """字体配置"""
    # Windows 中文字体优先级
    FAMILY = ("Microsoft YaHei UI", "微软雅黑", "Segoe UI", "Arial")
    
    # 字号
    SIZE_XS = 11
    SIZE_SM = 12
    SIZE_MD = 14
    SIZE_LG = 16
    SIZE_XL = 20
    SIZE_XXL = 26
    SIZE_TITLE = 32


# ============ 图标 (Emoji/Unicode) ============
class Icons:
    """图标字符"""
    HOME = "🏠"
    QUOTATION = "📝"
    PRODUCT = "📦"
    SEARCH = "🔍"
    PRESET = "💻"
    HISTORY = "📋"
    SETTINGS = "⚙️"
    
    ADD = "➕"
    EDIT = "✏️"
    DELETE = "🗑️"
    SAVE = "💾"
    EXPORT = "📤"
    IMPORT = "📥"
    REFRESH = "🔄"
    
    SUCCESS = "✅"
    WARNING = "⚠️"
    ERROR = "❌"
    INFO = "ℹ️"
    
    MONEY = "💰"
    CHART = "📊"
    CALENDAR = "📅"
    USER = "👤"
    PHONE = "📞"
    LOCATION = "📍"
    
    ARROW_RIGHT = "→"
    ARROW_LEFT = "←"
    ARROW_UP = "↑"
    ARROW_DOWN = "↓"
    
    STAR = "⭐"
    FIRE = "🔥"
    LIGHTNING = "⚡"
    SPARKLE = "✨"


# ============ 动画配置 ============
class Animation:
    """动画参数"""
    DURATION_FAST = 150    # ms
    DURATION_NORMAL = 250
    DURATION_SLOW = 400
    
    # 缓动函数模拟步数
    STEPS = 20


# ============ 阴影配置 ============
class Shadows:
    """阴影效果"""
    # CustomTkinter 不直接支持阴影，但可以用多层frame模拟
    CARD = {"offset": 4, "blur": 8, "color": "#00000033"}
    BUTTON = {"offset": 2, "blur": 4, "color": "#00000022"}
    POPUP = {"offset": 8, "blur": 16, "color": "#00000044"}


def get_theme_colors(mode: str = "dark") -> dict:
    """获取主题颜色配置"""
    if mode == "dark":
        return {
            "bg": Colors.BG_DARK,
            "bg_secondary": Colors.BG_DARK_SECONDARY,
            "bg_tertiary": Colors.BG_DARK_TERTIARY,
            "bg_card": Colors.BG_DARK_CARD,
            "text": Colors.TEXT_DARK,
            "text_secondary": Colors.TEXT_DARK_SECONDARY,
            "border": Colors.BORDER_DARK,
            "primary": Colors.PRIMARY,
            "accent": Colors.ACCENT,
        }
    else:
        return {
            "bg": Colors.BG_LIGHT,
            "bg_secondary": Colors.BG_LIGHT_SECONDARY,
            "bg_tertiary": Colors.BG_LIGHT_SECONDARY,
            "bg_card": Colors.BG_LIGHT_CARD,
            "text": Colors.TEXT_LIGHT,
            "text_secondary": Colors.TEXT_LIGHT_SECONDARY,
            "border": Colors.BORDER_LIGHT,
            "primary": Colors.PRIMARY,
            "accent": Colors.ACCENT,
        }
