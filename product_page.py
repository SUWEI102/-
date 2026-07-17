# -*- coding: utf-8 -*-
"""
产品管理页面 - 现代化UI
"""
import customtkinter as ctk
from tkinter import filedialog, messagebox
from typing import List, Optional
import os

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from config import PRODUCT_CATEGORIES, IMAGES_DIR
from database.db_manager import DatabaseManager
from database.models import Product
from ui.themes.modern_theme import Colors, Sizes, Fonts, Icons
from ui.components.modern_widgets import ModernButton, SearchEntry


class ProductPage(ctk.CTkFrame):
    """产品管理页面 - 现代化设计"""
    
    def __init__(self, parent, db: DatabaseManager):
        super().__init__(parent, fg_color="transparent")
        self.db = db
        self.current_category = "cpu"
        self.selected_product: Optional[Product] = None
        self.selected_row_frame = None  # 当前选中的行框架
        self._create_ui()
    
    def _create_ui(self):
        """创建界面"""
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # 顶部工具栏
        self._create_toolbar()
        
        # 左侧分类列表
        self._create_category_list()
        
        # 右侧产品列表
        self._create_product_list()
    
    def _create_toolbar(self):
        """创建工具栏 - 现代化设计"""
        toolbar = ctk.CTkFrame(
            self,
            fg_color=Colors.BG_DARK_SECONDARY,
            corner_radius=Sizes.RADIUS_LG
        )
        toolbar.grid(row=0, column=0, columnspan=2, sticky="ew", padx=15, pady=(15, 10))
        
        # 标题
        title = ctk.CTkLabel(
            toolbar, 
            text=f"{Icons.PRODUCT} 产品管理", 
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_XL, weight="bold"),
            text_color=Colors.TEXT_DARK
        )
        title.pack(side="left", padx=20, pady=15)
        
        # 搜索框 - 带防抖
        self.search_entry = SearchEntry(
            toolbar,
            placeholder="搜索产品名称...",
            width=280,
            debounce=350,  # 350ms防抖
            on_search=lambda v: self._load_products()
        )
        self.search_entry.pack(side="left", padx=15, pady=10)
        
        # 操作按钮组
        btn_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        btn_frame.pack(side="right", padx=15, pady=10)
        
        # AI批量规范化按钮
        ai_btn = ctk.CTkButton(
            btn_frame, text="🤖 AI规范",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_SM),
            width=90, height=32,
            fg_color="#8B5CF6",
            hover_color="#7C3AED",
            command=self._batch_normalize
        )
        ai_btn.pack(side="left", padx=5)
        
        # 淘宝行情调研按钮
        research_btn = ctk.CTkButton(
            btn_frame, text="📈 淘宝价",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_SM),
            width=90, height=32,
            fg_color="#F59E0B",
            hover_color="#D97706",
            command=self._market_research
        )
        research_btn.pack(side="left", padx=5)
        
        # 好生意进货价调研按钮
        hsy_btn = ctk.CTkButton(
            btn_frame, text="💰 好生意",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_SM),
            width=90, height=32,
            fg_color="#10B981",
            hover_color="#059669",
            command=self._hsy_research
        )
        hsy_btn.pack(side="left", padx=5)
        
        import_btn = ModernButton(
            btn_frame, text="导入", icon=Icons.IMPORT,
            style="secondary", size="md", width=90,
            command=self._import_excel
        )
        import_btn.pack(side="left", padx=5)
        
        add_btn = ModernButton(
            btn_frame, text="添加", icon=Icons.ADD,
            style="primary", size="md", width=90,
            command=self._add_product
        )
        add_btn.pack(side="left", padx=5)
        
        edit_btn = ModernButton(
            btn_frame, text="编辑", icon=Icons.EDIT,
            style="secondary", size="md", width=90,
            command=self._edit_product
        )
        edit_btn.pack(side="left", padx=5)
        
        delete_btn = ModernButton(
            btn_frame, text="删除", icon=Icons.DELETE,
            style="danger", size="md", width=90,
            command=self._delete_product
        )
        delete_btn.pack(side="left", padx=5)
    
    def _create_category_list(self):
        """创建分类列表 - 现代化设计"""
        category_frame = ctk.CTkFrame(
            self, 
            width=200,
            fg_color=Colors.BG_DARK_SECONDARY,
            corner_radius=Sizes.RADIUS_LG
        )
        category_frame.grid(row=1, column=0, sticky="ns", padx=(15, 8), pady=(0, 15))
        category_frame.grid_propagate(False)
        
        # 分类标题
        title = ctk.CTkLabel(
            category_frame, 
            text=f"{Icons.CHART} 产品分类", 
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_MD, weight="bold"),
            text_color=Colors.TEXT_DARK
        )
        title.pack(padx=15, pady=(15, 10), anchor="w")
        
        # 分类按钮
        self.category_buttons = {}
        for cat_id, cat_name in PRODUCT_CATEGORIES:
            btn = ctk.CTkButton(
                category_frame,
                text=f"  {cat_name}",
                font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_SM),
                anchor="w",
                height=38,
                corner_radius=Sizes.RADIUS_SM,
                fg_color=Colors.PRIMARY if cat_id == self.current_category else "transparent",
                text_color="#FFFFFF" if cat_id == self.current_category else Colors.TEXT_DARK_SECONDARY,
                hover_color=Colors.BG_DARK_TERTIARY,
                command=lambda c=cat_id: self._select_category(c)
            )
            btn.pack(padx=8, pady=2, fill="x")
            self.category_buttons[cat_id] = btn
    
    def _create_product_list(self):
        """创建产品列表 - 现代化设计"""
        list_frame = ctk.CTkFrame(
            self,
            fg_color=Colors.BG_DARK_SECONDARY,
            corner_radius=Sizes.RADIUS_LG
        )
        list_frame.grid(row=1, column=1, sticky="nsew", padx=(0, 15), pady=(0, 15))
        list_frame.grid_columnconfigure(0, weight=1)
        list_frame.grid_rowconfigure(1, weight=1)
        
        # 列表头
        header_frame = ctk.CTkFrame(
            list_frame, 
            height=45, 
            fg_color=Colors.BG_DARK_TERTIARY,
            corner_radius=0
        )
        header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 0))
        header_frame.grid_columnconfigure((0, 1, 2, 3, 4, 5, 6), weight=1)
        header_frame.grid_propagate(False)
        
        headers = ["产品名称", "规格", "1年保价", "1月保价", "成本价", "淘宝价", "好生意价"]
        header_colors = {"淘宝价": "#F59E0B", "好生意价": "#10B981"}
        for i, h in enumerate(headers):
            label = ctk.CTkLabel(
                header_frame, 
                text=h, 
                font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_SM, weight="bold"),
                text_color=header_colors.get(h, Colors.TEXT_DARK)
            )
            label.grid(row=0, column=i, padx=8, pady=12, sticky="w")
        
        # 可滚动产品列表
        self.scrollable_frame = ctk.CTkScrollableFrame(
            list_frame,
            fg_color="transparent"
        )
        self.scrollable_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(5, 10))
        self.scrollable_frame.grid_columnconfigure((0, 1, 2, 3, 4, 5, 6), weight=1)
        
        # 加载产品
        self._load_products()
    
    def _select_category(self, category: str):
        """选择分类"""
        self.current_category = category
        self.selected_product = None
        
        # 更新按钮状态
        for cat_id, btn in self.category_buttons.items():
            if cat_id == category:
                btn.configure(
                    fg_color=Colors.PRIMARY,
                    text_color="#FFFFFF"
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=Colors.TEXT_DARK_SECONDARY
                )
        
        # 重新加载产品
        self._load_products()
    
    def _load_products(self):
        """加载产品列表 - 优化版本"""
        # 获取产品
        keyword = self.search_entry.get().strip() if hasattr(self, 'search_entry') else ""
        if keyword:
            products = self.db.search_products(keyword, self.current_category)
        else:
            products = self.db.get_products_by_category(self.current_category)
        
        # 批量清除旧组件
        children = self.scrollable_frame.winfo_children()
        for widget in children:
            widget.destroy()
        
        # 重置选中状态
        self.selected_row_frame = None
        
        # 显示产品
        if products:
            for i, product in enumerate(products):
                self._create_product_row(i, product)
        else:
            empty_label = ctk.CTkLabel(
                self.scrollable_frame,
                text=f"{Icons.PRODUCT} 暂无产品数据",
                font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_MD),
                text_color=Colors.TEXT_DARK_SECONDARY
            )
            empty_label.grid(row=0, column=0, columnspan=7, pady=80)
    
    def _create_product_row(self, row: int, product: Product):
        """创建产品行 - 现代化样式"""
        bg_color = Colors.BG_DARK_CARD if row % 2 == 0 else Colors.BG_DARK_SECONDARY
        
        row_frame = ctk.CTkFrame(
            self.scrollable_frame, 
            fg_color=bg_color, 
            corner_radius=Sizes.RADIUS_SM, 
            height=48
        )
        row_frame.grid(row=row, column=0, columnspan=7, sticky="ew", pady=2)
        row_frame.grid_columnconfigure((0, 1, 2, 3, 4, 5, 6), weight=1)
        row_frame.grid_propagate(False)
        
        # 保存原始背景色用于恢复
        row_frame._bg_color = bg_color
        row_frame._product = product
        
        row_frame.bind("<Button-1>", lambda e, rf=row_frame, p=product: self._select_product(p, rf))
        row_frame.bind("<Enter>", lambda e, rf=row_frame: self._on_row_enter(rf))
        row_frame.bind("<Leave>", lambda e, rf=row_frame: self._on_row_leave(rf))
        
        # 名称
        name_label = ctk.CTkLabel(
            row_frame, 
            text=product.name[:30], 
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_SM), 
            text_color=Colors.TEXT_DARK,
            anchor="w"
        )
        name_label.grid(row=0, column=0, padx=8, pady=12, sticky="w")
        name_label.bind("<Button-1>", lambda e, rf=row_frame, p=product: self._select_product(p, rf))
        name_label.bind("<Double-Button-1>", lambda e, p=product: self._quick_edit(p))
        
        # 规格
        spec_label = ctk.CTkLabel(
            row_frame, 
            text=product.spec[:15] if product.spec else "-", 
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_SM),
            text_color=Colors.TEXT_DARK_SECONDARY,
            anchor="w"
        )
        spec_label.grid(row=0, column=1, padx=8, pady=12, sticky="w")
        spec_label.bind("<Button-1>", lambda e, rf=row_frame, p=product: self._select_product(p, rf))
        
        # 1年保价
        price1y = ctk.CTkLabel(
            row_frame, 
            text=f"¥{product.price_1year:.0f}" if product.price_1year else "-",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_SM, weight="bold"),
            text_color=Colors.SUCCESS
        )
        price1y.grid(row=0, column=2, padx=8, pady=12, sticky="w")
        price1y.bind("<Button-1>", lambda e, rf=row_frame, p=product: self._select_product(p, rf))
        
        # 1月保价
        price1m = ctk.CTkLabel(
            row_frame, 
            text=f"¥{product.price_1month:.0f}" if product.price_1month else "-",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_SM, weight="bold"),
            text_color=Colors.PRIMARY
        )
        price1m.grid(row=0, column=3, padx=8, pady=12, sticky="w")
        price1m.bind("<Button-1>", lambda e, rf=row_frame, p=product: self._select_product(p, rf))
        
        # 成本价
        cost = ctk.CTkLabel(
            row_frame, 
            text=f"¥{product.cost:.0f}" if product.cost else "-",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_SM),
            text_color=Colors.TEXT_DARK_SECONDARY
        )
        cost.grid(row=0, column=4, padx=8, pady=12, sticky="w")
        cost.bind("<Button-1>", lambda e, rf=row_frame, p=product: self._select_product(p, rf))
        
        # 淘宝价
        taobao_price = getattr(product, 'taobao_price', 0) or 0
        taobao = ctk.CTkLabel(
            row_frame, 
            text=f"¥{taobao_price:.0f}" if taobao_price > 0 else "-",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_SM, weight="bold"),
            text_color="#F59E0B"  # 橙色
        )
        taobao.grid(row=0, column=5, padx=8, pady=12, sticky="w")
        taobao.bind("<Button-1>", lambda e, rf=row_frame, p=product: self._select_product(p, rf))
        
        # 好生意进货价
        hsy_price = getattr(product, 'hsy_price', 0) or 0
        hsy = ctk.CTkLabel(
            row_frame, 
            text=f"¥{hsy_price:.0f}" if hsy_price > 0 else "-",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=Fonts.SIZE_SM, weight="bold"),
            text_color="#10B981"  # 绿色
        )
        hsy.grid(row=0, column=6, padx=8, pady=12, sticky="w")
        hsy.bind("<Button-1>", lambda e, rf=row_frame, p=product: self._select_product(p, rf))
    
    def _on_row_enter(self, row_frame):
        """鼠标进入行"""
        if row_frame != self.selected_row_frame:
            row_frame.configure(fg_color=Colors.BG_DARK_TERTIARY)
    
    def _on_row_leave(self, row_frame):
        """鼠标离开行"""
        if row_frame != self.selected_row_frame:
            row_frame.configure(fg_color=row_frame._bg_color)
    
    def _select_product(self, product: Product, row_frame=None):
        """选择产品"""
        # 取消之前选中行的高亮
        if self.selected_row_frame and self.selected_row_frame.winfo_exists():
            self.selected_row_frame.configure(fg_color=self.selected_row_frame._bg_color)
        
        self.selected_product = product
        self.selected_row_frame = row_frame
        
        # 高亮选中行 (蓝色边框效果)
        if row_frame:
            row_frame.configure(fg_color=Colors.PRIMARY)
    
    
    def _add_product(self):
        """添加产品"""
        self._show_product_dialog(None)
    
    def _edit_product(self):
        """编辑产品"""
        if not self.selected_product:
            messagebox.showwarning("提示", "请先选择要编辑的产品")
            return
        self._show_product_dialog(self.selected_product)
    
    def _quick_edit(self, product: Product):
        """快速编辑产品"""
        self._show_product_dialog(product)
    
    def _delete_product(self):
        """删除产品"""
        if not self.selected_product:
            messagebox.showwarning("提示", "请先选择要删除的产品")
            return
        
        if messagebox.askyesno("确认删除", f"确定要删除产品 '{self.selected_product.name}' 吗？"):
            self.db.delete_product(self.selected_product.id)
            self.selected_product = None
            self._load_products()
    
    def _import_excel(self):
        """导入Excel数据"""
        from utils.excel_import import run_import
        if messagebox.askyesno("导入确认", "是否从Excel文件重新导入产品数据？\n这将添加新的产品记录。"):
            try:
                run_import()
                self._load_products()
                messagebox.showinfo("成功", "数据导入完成！")
            except Exception as e:
                messagebox.showerror("错误", f"导入失败：{str(e)}")
    
    def _market_research(self):
        """市场行情调研 - 采集淘宝价格"""
        products = self.db.get_products_by_category(self.current_category)
        if not products:
            messagebox.showinfo("提示", "当前分类没有产品")
            return
        
        # 显示确认对话框
        cat_name = self.current_category
        for cid, cname in PRODUCT_CATEGORIES:
            if cid == self.current_category:
                cat_name = cname
                break
        
        # 计算预计时间 (每个产品8-12秒 + 每10个产品休息20秒)
        est_time = len(products) * 10 + (len(products) // 10) * 20
        est_min = est_time // 60
        est_sec = est_time % 60
        
        if not messagebox.askyesno(
            "行情调研",
            f"即将对 [{cat_name}] 分类下的 {len(products)} 个产品进行淘宝价格调研。\n\n"
            f"预计耗时: {est_min}分{est_sec}秒 (已含防封延迟)\n\n"
            f"防封机制: 每次搜索间隔5-10秒，每10次休息15-25秒\n\n"
            f"注意：如需登录或滑块验证，请在浏览器中手动完成\n\n"
            f"是否开始调研？"
        ):
            return
        
        # 显示进度窗口
        self._show_research_progress(products)
    
    def _show_research_progress(self, products):
        """显示调研进度窗口"""
        # 创建进度窗口
        progress_window = ctk.CTkToplevel(self)
        progress_window.title("📈 行情调研进度")
        progress_window.geometry("500x400")
        progress_window.resizable(False, False)
        progress_window.grab_set()
        
        # 标题
        ctk.CTkLabel(
            progress_window,
            text="淘宝价格调研中...",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(20, 10))
        
        # 进度条
        progress_var = ctk.DoubleVar(value=0)
        progress_bar = ctk.CTkProgressBar(progress_window, width=400, variable=progress_var)
        progress_bar.pack(pady=10)
        
        # 进度文字
        progress_label = ctk.CTkLabel(progress_window, text="准备中...")
        progress_label.pack(pady=5)
        
        # 结果列表
        result_frame = ctk.CTkScrollableFrame(progress_window, width=460, height=200)
        result_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        # 结果统计
        stats_label = ctk.CTkLabel(progress_window, text="")
        stats_label.pack(pady=10)
        
        # 取消按钮
        cancel_flag = {"cancelled": False}
        
        def on_cancel():
            cancel_flag["cancelled"] = True
            progress_window.destroy()
        
        cancel_btn = ctk.CTkButton(
            progress_window, text="取消", width=100,
            fg_color="gray", command=on_cancel
        )
        cancel_btn.pack(pady=10)
        
        # 开始调研
        def run_research():
            try:
                from ai.market_research import get_researcher
                researcher = get_researcher()
            except ImportError as e:
                messagebox.showerror("错误", f"调研模块加载失败：{e}\n\n请安装 DrissionPage: pip install DrissionPage")
                progress_window.destroy()
                return
            
            success_count = 0
            fail_count = 0
            
            def update_progress(current, total, name, status):
                if cancel_flag["cancelled"]:
                    return
                progress_var.set(current / total)
                progress_label.configure(text=f"[{current}/{total}] {name[:30]}... {status}")
                
                # 添加结果行
                color = "#10B981" if "¥" in status else "#EF4444"
                row = ctk.CTkLabel(
                    result_frame,
                    text=f"{name[:25]:25} {status}",
                    font=ctk.CTkFont(size=11),
                    text_color=color,
                    anchor="w"
                )
                row.pack(anchor="w", pady=1)
                
                # 刷新UI
                progress_window.update()
            
            researcher.set_progress_callback(update_progress)
            
            for i, product in enumerate(products):
                if cancel_flag["cancelled"]:
                    break
                
                update_progress(i + 1, len(products), product.name, "调研中...")
                
                result = researcher.search_taobao_price(product.name)
                
                if result.get("reference_price", 0) > 0:
                    # 更新数据库
                    from datetime import datetime
                    now = datetime.now().strftime("%Y-%m-%d %H:%M")
                    try:
                        with self.db.get_connection() as conn:
                            cursor = conn.cursor()
                            cursor.execute(
                                'UPDATE products SET taobao_price=?, taobao_update=? WHERE id=?',
                                (result["reference_price"], now, product.id)
                            )
                        success_count += 1
                        update_progress(i + 1, len(products), product.name, f"¥{result['reference_price']:.0f}")
                    except Exception as e:
                        fail_count += 1
                        update_progress(i + 1, len(products), product.name, f"失败: {e}")
                else:
                    fail_count += 1
                    error = result.get("error", "未找到价格")
                    update_progress(i + 1, len(products), product.name, f"失败: {error[:20]}")
                
                # 延迟
                if i < len(products) - 1:
                    import time
                    time.sleep(3)
            
            researcher.close()
            
            # 显示结果
            stats_label.configure(text=f"✅ 成功: {success_count}  ❌ 失败: {fail_count}")
            cancel_btn.configure(text="关闭", command=lambda: [progress_window.destroy(), self._load_products()])
            progress_label.configure(text="调研完成！")
        
        # 在后台线程运行
        import threading
        thread = threading.Thread(target=run_research, daemon=True)
        thread.start()
    
    def _hsy_research(self):
        """好生意进货价调研 - 支持单品/全部调研"""
        # 显示选择对话框
        self._show_hsy_choice_dialog()
    
    def _show_hsy_choice_dialog(self):
        """显示好生意调研选择对话框"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("💰 好生意进货价调研")
        dialog.geometry("400x280")
        dialog.resizable(False, False)
        dialog.grab_set()
        
        # 居中显示
        dialog.transient(self)
        
        # 标题
        ctk.CTkLabel(
            dialog,
            text="请选择调研方式",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=18, weight="bold"),
            text_color=Colors.TEXT_DARK
        ).pack(pady=(25, 20))
        
        # 单品调研按钮
        single_btn = ctk.CTkButton(
            dialog,
            text="🔍 单品调研",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=14),
            width=200, height=45,
            fg_color="#10B981",
            hover_color="#059669",
            command=lambda: [dialog.destroy(), self._hsy_single_research()]
        )
        single_btn.pack(pady=8)
        
        ctk.CTkLabel(
            dialog,
            text="仅调研当前选中的产品",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=11),
            text_color=Colors.TEXT_DARK_SECONDARY
        ).pack()
        
        # 全部调研按钮
        all_btn = ctk.CTkButton(
            dialog,
            text="📦 全部调研",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=14),
            width=200, height=45,
            fg_color="#3B82F6",
            hover_color="#2563EB",
            command=lambda: [dialog.destroy(), self._hsy_batch_research()]
        )
        all_btn.pack(pady=(15, 8))
        
        # 获取分类名称
        cat_name = self.current_category
        for cid, cname in PRODUCT_CATEGORIES:
            if cid == self.current_category:
                cat_name = cname
                break
        
        products = self.db.get_products_by_category(self.current_category)
        ctk.CTkLabel(
            dialog,
            text=f"调研当前分类 [{cat_name}] 的 {len(products)} 个产品",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=11),
            text_color=Colors.TEXT_DARK_SECONDARY
        ).pack()
        
        # 取消按钮
        ctk.CTkButton(
            dialog,
            text="取消",
            font=ctk.CTkFont(family=Fonts.FAMILY[0], size=12),
            width=80, height=30,
            fg_color="gray",
            command=dialog.destroy
        ).pack(pady=15)
    
    def _hsy_single_research(self):
        """好生意单品调研 - 仅调研选中的产品"""
        if not self.selected_product:
            messagebox.showwarning("提示", "请先选择要调研的产品")
            return
        
        # 单个产品调研
        self._show_hsy_progress([self.selected_product])
    
    def _hsy_batch_research(self):
        """好生意批量调研 - 调研当前分类所有产品"""
        products = self.db.get_products_by_category(self.current_category)
        if not products:
            messagebox.showinfo("提示", "当前分类没有产品")
            return
        
        # 获取分类名称
        cat_name = self.current_category
        for cid, cname in PRODUCT_CATEGORIES:
            if cid == self.current_category:
                cat_name = cname
                break
        
        if not messagebox.askyesno(
            "好生意批量调研",
            f"即将调研 [{cat_name}] 分类下的 {len(products)} 个产品\n\n"
            f"说明：\n"
            f"• 在好生意搜索框输入产品型号\n"
            f"• 自动提取平均成本价\n"
            f"• 未找到则跳过\n\n"
            f"是否开始？"
        ):
            return
        
        self._show_hsy_progress(products)
    
    def _show_hsy_progress(self, products):
        """显示好生意调研进度窗口"""
        progress_window = ctk.CTkToplevel(self)
        progress_window.title("💰 好生意进货价调研")
        progress_window.geometry("550x450")
        progress_window.resizable(False, False)
        progress_window.grab_set()
        
        # 标题
        ctk.CTkLabel(
            progress_window,
            text="好生意进货价调研中...",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(20, 10))
        
        # 进度条
        progress_var = ctk.DoubleVar(value=0)
        progress_bar = ctk.CTkProgressBar(progress_window, width=450, variable=progress_var)
        progress_bar.pack(pady=10)
        
        # 进度文字
        progress_label = ctk.CTkLabel(progress_window, text="正在加载好生意商品列表...")
        progress_label.pack(pady=5)
        
        # 结果列表
        result_frame = ctk.CTkScrollableFrame(progress_window, width=510, height=220)
        result_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        # 结果统计
        stats_label = ctk.CTkLabel(progress_window, text="")
        stats_label.pack(pady=10)
        
        # 取消按钮
        cancel_flag = {"cancelled": False}
        
        def on_cancel():
            cancel_flag["cancelled"] = True
            progress_window.destroy()
        
        cancel_btn = ctk.CTkButton(
            progress_window, text="取消", width=100,
            fg_color="gray", command=on_cancel
        )
        cancel_btn.pack(pady=10)
        
        def run_hsy_research():
            try:
                from ai.hsy_research import get_hsy_researcher
                researcher = get_hsy_researcher()
            except ImportError as e:
                messagebox.showerror("错误", f"好生意模块加载失败：{e}")
                progress_window.destroy()
                return
            
            success_count = 0
            fail_count = 0
            
            def update_ui(current, total, name, status, color="#AAAAAA"):
                if cancel_flag["cancelled"]:
                    return
                progress_var.set(current / total if total > 0 else 0)
                progress_label.configure(text=f"[{current}/{total}] {name[:30]}...")
                
                # 添加结果行
                row = ctk.CTkLabel(
                    result_frame,
                    text=f"{name[:25]:25} {status}",
                    font=ctk.CTkFont(size=11),
                    text_color=color,
                    anchor="w"
                )
                row.pack(anchor="w", pady=1)
                progress_window.update()
            
            # 遍历产品进行匹配
            for i, product in enumerate(products):
                if cancel_flag["cancelled"]:
                    break
                
                update_ui(i + 1, len(products), product.name, "匹配中...")
                
                result = researcher.find_matching_price(product.name)
                
                if result.get("found"):
                    # 更新数据库
                    from datetime import datetime
                    now = datetime.now().strftime("%Y-%m-%d %H:%M")
                    try:
                        with self.db.get_connection() as conn:
                            cursor = conn.cursor()
                            cursor.execute(
                                'UPDATE products SET hsy_price=?, hsy_update=? WHERE id=?',
                                (result["hsy_price"], now, product.id)
                            )
                        success_count += 1
                        similarity = result.get("similarity", 0) * 100
                        update_ui(
                            i + 1, len(products), product.name,
                            f"¥{result['hsy_price']:.0f} ({similarity:.0f}%)",
                            "#10B981"
                        )
                    except Exception as e:
                        fail_count += 1
                        update_ui(i + 1, len(products), product.name, f"失败: {e}", "#EF4444")
                else:
                    fail_count += 1
                    error = result.get("error", "未找到匹配")[:25]
                    update_ui(i + 1, len(products), product.name, error, "#EF4444")
            
            researcher.close()
            
            # 显示结果
            stats_label.configure(text=f"✅ 匹配成功: {success_count}  ❌ 未匹配: {fail_count}")
            cancel_btn.configure(text="关闭", command=lambda: [progress_window.destroy(), self._load_products()])
            progress_label.configure(text="调研完成！")
        
        # 后台线程运行
        import threading
        thread = threading.Thread(target=run_hsy_research, daemon=True)
        thread.start()
    
    def _batch_normalize(self):
        """批量AI规范化当前分类的所有产品名称"""
        try:
            from ai.name_normalizer import get_normalizer
            normalizer = get_normalizer()
        except:
            messagebox.showerror("错误", "AI规范化模块未加载")
            return
        
        # 获取当前分类的所有产品
        products = self.db.get_products_by_category(self.current_category)
        if not products:
            messagebox.showinfo("提示", "当前分类没有产品")
            return
        
        # 统计需要规范化的产品
        changes = []
        for p in products:
            normalized, changed = normalizer.suggest_correction(p.name, self.current_category)
            if changed:
                changes.append((p, normalized))
        
        if not changes:
            messagebox.showinfo("提示", "所有产品名称已符合规范！")
            return
        
        # 显示确认对话框
        preview = "\n".join([f"• {p.name} → {new}" for p, new in changes[:10]])
        if len(changes) > 10:
            preview += f"\n...等共 {len(changes)} 个产品"
        
        if messagebox.askyesno(
            "AI批量规范化", 
            f"发现 {len(changes)} 个产品名称可以规范化：\n\n{preview}\n\n是否应用这些更改？"
        ):
            # 执行批量更新
            updated = 0
            for product, new_name in changes:
                try:
                    # 更新产品名称
                    product.name = new_name
                    self.db.update_product(product)
                    updated += 1
                except Exception as e:
                    print(f"更新失败: {e}")
            
            self._load_products()
            messagebox.showinfo("完成", f"已成功规范化 {updated} 个产品名称！")
    
    def _show_product_dialog(self, product: Optional[Product]):
        """显示产品编辑对话框"""
        dialog = ProductDialog(self, self.db, product, self.current_category)
        dialog.grab_set()
        self.wait_window(dialog)
        self._load_products()
    
    def refresh(self):
        """刷新页面"""
        self._load_products()


class ProductDialog(ctk.CTkToplevel):
    """产品编辑对话框 - 支持AI名称规范化"""
    
    def __init__(self, parent, db: DatabaseManager, product: Optional[Product], category: str):
        super().__init__(parent)
        self.db = db
        self.product = product
        self.category = category
        
        # 导入AI规范化器
        try:
            from ai.name_normalizer import get_normalizer
            self.normalizer = get_normalizer()
        except:
            self.normalizer = None
        
        self.title("编辑产品" if product else "添加产品")
        self.geometry("550x520")
        self.resizable(False, False)
        
        self._create_ui()
        
        if product:
            self._load_product_data()
    
    def _create_ui(self):
        """创建界面"""
        self.grid_columnconfigure(1, weight=1)
        
        # 分类
        ctk.CTkLabel(self, text="分类：").grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        self.category_var = ctk.StringVar(value=self.category)
        category_menu = ctk.CTkOptionMenu(
            self,
            values=[name for _, name in PRODUCT_CATEGORIES],
            variable=self.category_var,
            width=300,
            command=self._on_category_change
        )
        category_menu.grid(row=0, column=1, padx=20, pady=(20, 10), sticky="w")
        # 设置当前分类名称
        for cat_id, cat_name in PRODUCT_CATEGORIES:
            if cat_id == self.category:
                self.category_var.set(cat_name)
                break
        
        # 名称输入框 + AI规范按钮
        ctk.CTkLabel(self, text="名称：").grid(row=1, column=0, padx=20, pady=10, sticky="w")
        name_frame = ctk.CTkFrame(self, fg_color="transparent")
        name_frame.grid(row=1, column=1, padx=20, pady=10, sticky="w")
        
        self.name_entry = ctk.CTkEntry(name_frame, width=230, placeholder_text="产品名称/型号")
        self.name_entry.pack(side="left")
        
        # AI规范化按钮
        self.ai_btn = ctk.CTkButton(
            name_frame, 
            text="🤖 AI规范", 
            width=70,
            fg_color="#8B5CF6",
            hover_color="#7C3AED",
            command=self._normalize_name
        )
        self.ai_btn.pack(side="left", padx=(5, 0))
        
        # AI规范化提示
        self.ai_hint_label = ctk.CTkLabel(
            self, 
            text="", 
            font=ctk.CTkFont(size=11),
            text_color="#10B981"
        )
        self.ai_hint_label.grid(row=2, column=1, padx=20, pady=(0, 5), sticky="w")
        
        # 规格
        ctk.CTkLabel(self, text="规格：").grid(row=3, column=0, padx=20, pady=10, sticky="w")
        self.spec_entry = ctk.CTkEntry(self, width=300, placeholder_text="规格参数（可选）")
        self.spec_entry.grid(row=3, column=1, padx=20, pady=10, sticky="w")
        
        # 1年保价
        ctk.CTkLabel(self, text="1年保价：").grid(row=4, column=0, padx=20, pady=10, sticky="w")
        self.price_1year_entry = ctk.CTkEntry(self, width=300, placeholder_text="0")
        self.price_1year_entry.grid(row=4, column=1, padx=20, pady=10, sticky="w")
        
        # 1月保价
        ctk.CTkLabel(self, text="1月保价：").grid(row=5, column=0, padx=20, pady=10, sticky="w")
        self.price_1month_entry = ctk.CTkEntry(self, width=300, placeholder_text="0")
        self.price_1month_entry.grid(row=5, column=1, padx=20, pady=10, sticky="w")
        
        # 成本价
        ctk.CTkLabel(self, text="成本价：").grid(row=6, column=0, padx=20, pady=10, sticky="w")
        self.cost_entry = ctk.CTkEntry(self, width=300, placeholder_text="0")
        self.cost_entry.grid(row=6, column=1, padx=20, pady=10, sticky="w")
        
        # 图片
        ctk.CTkLabel(self, text="图片：").grid(row=7, column=0, padx=20, pady=10, sticky="w")
        img_frame = ctk.CTkFrame(self, fg_color="transparent")
        img_frame.grid(row=7, column=1, padx=20, pady=10, sticky="w")
        
        self.image_label = ctk.CTkLabel(img_frame, text="未选择图片", text_color="gray")
        self.image_label.pack(side="left")
        
        ctk.CTkButton(img_frame, text="选择图片", width=80, command=self._select_image).pack(side="left", padx=10)
        
        self.image_path = ""
        
        # 按钮
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=8, column=0, columnspan=2, pady=30)
        
        ctk.CTkButton(btn_frame, text="💾 保存", width=100, fg_color="#10B981", command=self._save).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="取消", width=100, fg_color="gray", command=self.destroy).pack(side="left", padx=10)
    
    def _on_category_change(self, value):
        """分类变更时清除AI提示"""
        self.ai_hint_label.configure(text="")
    
    def _get_category_id(self) -> str:
        """获取当前选中的分类ID"""
        category_name = self.category_var.get()
        for cat_id, cat_name in PRODUCT_CATEGORIES:
            if cat_name == category_name:
                return cat_id
        return self.category
    
    def _normalize_name(self):
        """使用AI规范化产品名称"""
        if not self.normalizer:
            messagebox.showinfo("提示", "AI规范化模块未加载")
            return
        
        name = self.name_entry.get().strip()
        if not name:
            return
        
        category_id = self._get_category_id()
        normalized, changed = self.normalizer.suggest_correction(name, category_id)
        
        if changed:
            # 更新名称
            self.name_entry.delete(0, 'end')
            self.name_entry.insert(0, normalized)
            self.ai_hint_label.configure(
                text=f"✓ 已规范：{name} → {normalized}",
                text_color="#10B981"
            )
        else:
            self.ai_hint_label.configure(
                text="✓ 名称已符合规范",
                text_color="#3B82F6"
            )
    
    def _load_product_data(self):
        """加载产品数据"""
        self.name_entry.insert(0, self.product.name)
        self.spec_entry.insert(0, self.product.spec or "")
        self.price_1year_entry.insert(0, str(self.product.price_1year or ""))
        self.price_1month_entry.insert(0, str(self.product.price_1month or ""))
        self.cost_entry.insert(0, str(self.product.cost or ""))
        
        images = self.product.get_images()
        if images:
            self.image_path = images[0]
            self.image_label.configure(text=os.path.basename(self.image_path))
    
    def _select_image(self):
        """选择图片"""
        filetypes = [("图片文件", "*.png *.jpg *.jpeg *.gif *.bmp")]
        filepath = filedialog.askopenfilename(filetypes=filetypes)
        if filepath:
            self.image_path = filepath
            self.image_label.configure(text=os.path.basename(filepath))
    
    def _save(self):
        """保存产品"""
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("提示", "请输入产品名称")
            return
        
        # 获取分类ID
        category_name = self.category_var.get()
        category_id = self.category
        for cat_id, cat_name in PRODUCT_CATEGORIES:
            if cat_name == category_name:
                category_id = cat_id
                break
        
        try:
            price_1year = float(self.price_1year_entry.get() or 0)
            price_1month = float(self.price_1month_entry.get() or 0)
            cost = float(self.cost_entry.get() or 0)
        except ValueError:
            messagebox.showwarning("提示", "请输入有效的价格数字")
            return
        
        if self.product:
            # 更新
            self.product.category = category_id
            self.product.name = name
            self.product.spec = self.spec_entry.get().strip()
            self.product.price_1year = price_1year
            self.product.price_1month = price_1month
            self.product.cost = cost
            if self.image_path:
                self.product.set_images([self.image_path])
            self.db.update_product(self.product)
        else:
            # 新增
            product = Product(
                category=category_id,
                name=name,
                spec=self.spec_entry.get().strip(),
                price_1year=price_1year,
                price_1month=price_1month,
                cost=cost
            )
            if self.image_path:
                product.set_images([self.image_path])
            self.db.add_product(product)
        
        self.destroy()
