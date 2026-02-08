from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QListWidget, 
    QListWidgetItem, QFrame, QToolButton, QMenu, QWidgetAction,
    QPushButton, QLabel, QMessageBox, QInputDialog, QLineEdit, QFileDialog,
    QScroller
)
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QPoint, QVariantAnimation
from PySide6.QtGui import QFont

# 兼容性导入：确保即使直接运行此文件或路径配置异常也能找到模块
import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

try:
    from app.utils.config import ConfigManager, LIGHT_THEME, DARK_THEME, TRANSLATIONS
    from app.utils.logger import LogManager
    from app.utils.session_manager import SessionManager
    from app.components.message_bubble import MessageBubble
    from app.components.chat_text_edit import ChatTextEdit
    from app.components.emoji_picker import EmojiPopup # 引入新组件
    from app.components.chat_list_item import ChatListItem
    from app.dialogs.settings_dialog import SettingsDialog
    from app.dialogs.feedback_dialog import FeedbackDialog
    from app.workers.chat_worker import ChatWorker
except ImportError:
    # 再次尝试相对导入（以防万一）
    from utils.config import ConfigManager, LIGHT_THEME, DARK_THEME, TRANSLATIONS
    from utils.logger import LogManager
    from utils.session_manager import SessionManager
    from components.message_bubble import MessageBubble
    from components.chat_text_edit import ChatTextEdit
    from components.emoji_picker import EmojiPopup # 引入新组件
    from components.chat_list_item import ChatListItem
    from dialogs.settings_dialog import SettingsDialog
    from dialogs.feedback_dialog import FeedbackDialog
    from workers.chat_worker import ChatWorker

class SmoothScrollListWidget(QListWidget):
    """支持平滑滚动的列表控件"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.target_value = 0
        self.scroll_anim = QVariantAnimation(self)
        self.scroll_anim.setDuration(250)
        self.scroll_anim.setEasingCurve(QEasingCurve.OutCubic)
        self.scroll_anim.valueChanged.connect(self._do_scroll)
        
    def wheelEvent(self, event):
        # 计算偏移量 (通常滚轮一次滚动 120 单位，我们映射到像素)
        delta = event.angleDelta().y()
        scrollbar = self.verticalScrollBar()
        
        # 如果动画正在运行，从当前目标值开始累加，防止抖动
        start_val = self.target_value if self.scroll_anim.state() == QVariantAnimation.Running else scrollbar.value()
        self.target_value = max(0, min(scrollbar.maximum(), start_val - delta))
        
        self.scroll_anim.stop()
        self.scroll_anim.setStartValue(scrollbar.value())
        self.scroll_anim.setEndValue(self.target_value)
        self.scroll_anim.start()
        
    def _do_scroll(self, value):
        self.verticalScrollBar().setValue(value)

class DebugWindow(QMainWindow):
    """调试窗口"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Developer Console")
        self.resize(800, 500)
        
        from PySide6.QtWidgets import QTextEdit, QVBoxLayout, QHBoxLayout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        
        # 日志显示
        self.log_display = QTextEdit()
        self.log_display.setReadOnly(True)
        self.log_display.setStyleSheet(
            "background-color: #1e1e1e; color: #d4d4d4; font-family: 'Consolas';"
        )
        layout.addWidget(self.log_display)
        
        # 按钮
        button_layout = QHBoxLayout()
        clear_button = QPushButton("Clear")
        clear_button.clicked.connect(self.log_display.clear)
        
        open_button = QPushButton("Open Log File")
        open_button.clicked.connect(self.open_log_file)
        
        button_layout.addWidget(clear_button)
        button_layout.addWidget(open_button)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        # 连接日志信号
        LogManager.get_instance().signal_handler.log_signal.connect(self.log_display.append)
    
    def open_log_file(self):
        """打开日志文件"""
        import os
        log_dir = "logs"
        if os.path.exists(log_dir):
            os.startfile(log_dir)

class ChatBox(QMainWindow):
    """主窗口"""
    def __init__(self):
        super().__init__()
        
        # 初始化管理器
        self.log = LogManager.get_instance()
        self.config_manager = ConfigManager()
        self.session_manager = SessionManager()
        
        # 初始化状态
        self.init_state()
        
        # 设置窗口
        self.setMinimumSize(900, 600)
        self.resize(1100, 750)
        self.setWindowTitle(self.translations["window_title"])
        
        # 初始化 UI
        self.init_ui()
        
        # 应用主题
        self.apply_theme()
        
        # 加载会话列表
        self.load_sessions()
        
        # 创建默认会话
        self.current_session_id = None
        self.create_default_session()
        
        self.log.info("ChatBox initialized successfully")
    
    def init_state(self):
        """初始化状态"""
        self.lang = self.config_manager.get("lang")
        self.theme = self.config_manager.get("theme")
        self.translations = TRANSLATIONS[self.lang]
        self.theme_dict = LIGHT_THEME if self.theme == "light" else DARK_THEME
        self.history = []
    
    def init_ui(self):
        """初始化 UI"""
        # 中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 左侧边栏
        self.sidebar = QFrame()
        self.sidebar.setMinimumWidth(200)
        self.sidebar.setMaximumWidth(400)
        self.sidebar.setObjectName("side")
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        
        # 连接窗口大小变化事件
        self.resizeEvent = self.on_resize
        
        # 侧边栏标题和新建按钮
        sidebar_header = QFrame()
        sidebar_header.setFixedHeight(40)
        header_layout = QHBoxLayout(sidebar_header)
        header_layout.setContentsMargins(10, 0, 10, 0)
        
        self.sidebar_title = QLabel("会话")
        self.sidebar_title.setStyleSheet("font-weight: bold; font-size: 11pt;")
        
        self.new_session_button = QToolButton()
        self.new_session_button.setText("➕")
        self.new_session_button.setToolTip("新建会话")
        self.new_session_button.clicked.connect(self.create_new_session)
        
        header_layout.addWidget(self.sidebar_title)
        header_layout.addStretch()
        header_layout.addWidget(self.new_session_button)
        
        sidebar_layout.addWidget(sidebar_header)
        
        # 搜索框
        self.search_frame = QFrame()
        self.search_frame.setFixedHeight(40)
        search_layout = QHBoxLayout(self.search_frame)
        search_layout.setContentsMargins(10, 5, 10, 5)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("搜索会话...")
        self.search_input.textChanged.connect(self.on_search_text_changed)
        self.search_input.setStyleSheet(
            f"background: {self.theme_dict['input_bg']}; border: 1px solid {self.theme_dict['border']}; "
            f"border-radius: 15px; padding: 0 10px;"
        )
        
        search_layout.addWidget(self.search_input)
        sidebar_layout.addWidget(self.search_frame)
        
        # 会话列表
        self.sidebar_list = QListWidget()
        self.sidebar_list.setObjectName("side_list")
        self.sidebar_list.itemClicked.connect(self.on_session_clicked)
        self.sidebar_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.sidebar_list.customContextMenuRequested.connect(self.show_session_context_menu)
        
        sidebar_layout.addWidget(self.sidebar_list)
        
        # 底部栏
        bottom_bar = QFrame()
        bottom_bar.setFixedHeight(60)
        bottom_layout = QHBoxLayout(bottom_bar)
        
        # 用户信息
        user_label = QLabel("User")
        bottom_layout.addWidget(user_label)
        bottom_layout.addStretch()
        
        # 反馈按钮
        self.feedback_button = QToolButton()
        self.feedback_button.setText("💬")
        self.feedback_button.setToolTip("反馈建议")
        self.feedback_button.clicked.connect(self.show_feedback)
        bottom_layout.addWidget(self.feedback_button)
        
        # 调试按钮
        self.debug_button = QToolButton()
        self.debug_button.setText("🐞")
        self.debug_button.clicked.connect(self.show_debug)
        bottom_layout.addWidget(self.debug_button)
        
        # 设置按钮
        self.settings_button = QToolButton()
        self.settings_button.setText("⚙️")
        self.settings_button.clicked.connect(self.show_settings)
        bottom_layout.addWidget(self.settings_button)
        
        sidebar_layout.addWidget(bottom_bar)
        
        # 右侧聊天区域
        self.chat_container = QWidget()
        chat_layout = QVBoxLayout(self.chat_container)
        chat_layout.setContentsMargins(0, 0, 0, 0)
        chat_layout.setSpacing(0)
        
        # 顶部栏
        self.header = QFrame()
        self.header.setFixedHeight(50)
        self.header.setObjectName("hdr")
        header_layout = QHBoxLayout(self.header)
        
        # 会话标题
        self.session_title = QLabel("ChatBox Pro")
        self.session_title.setStyleSheet("font-weight: bold; font-size: 11pt;")
        header_layout.addWidget(self.session_title)
        header_layout.addStretch()
        
        # 主题切换按钮
        self.theme_button = QToolButton()
        self.theme_button.clicked.connect(self.toggle_theme)
        header_layout.addWidget(self.theme_button)
        
        # 搜索按钮
        self.search_button = QToolButton()
        self.search_button.setText("🔍")
        self.search_button.clicked.connect(self.toggle_search)
        header_layout.addWidget(self.search_button)
        
        chat_layout.addWidget(self.header)
        
        # 消息列表 - 使用自定义平滑滚动类
        self.messages_list = SmoothScrollListWidget()
        self.messages_list.setObjectName("msgs")
        self.messages_list.setVerticalScrollMode(QListWidget.ScrollPerPixel)
        # 启用惯性滚动
        QScroller.grabGesture(self.messages_list.viewport(), QScroller.LeftMouseButtonGesture)
        # 优化：对于高度不固定的项，不应设置 setUniformItemSizes(True)
        self.messages_list.setUniformItemSizes(False)
        self.messages_list.setResizeMode(QListWidget.Adjust)
        self.messages_list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        chat_layout.addWidget(self.messages_list, 1)
        
        # 输入区域
        self.input_frame = QFrame()
        self.input_frame.setFixedHeight(150)
        self.input_frame.setObjectName("inp")
        input_layout = QVBoxLayout(self.input_frame)
        
        # 文本编辑器
        self.text_edit = ChatTextEdit()
        self.text_edit.setObjectName("edt")
        self.text_edit.send_signal.connect(self.send_message)
        input_layout.addWidget(self.text_edit)
        
        # 底部工具条
        tool_layout = QHBoxLayout()
        
        # 附件按钮
        self.attach_button = QToolButton()
        self.attach_button.setText("📎")
        self.attach_button.setToolTip("添加附件")
        self.attach_button.clicked.connect(self.add_attachment)
        tool_layout.addWidget(self.attach_button)
        
        # 表情按钮
        self.emoji_button = QToolButton()
        self.emoji_button.setText("😄")
        self.emoji_button.setPopupMode(QToolButton.InstantPopup)
        tool_layout.addWidget(self.emoji_button)
        
        tool_layout.addStretch()
        
        # 发送按钮
        self.send_button = QPushButton(self.translations["send"])
        self.send_button.clicked.connect(self.send_message)
        tool_layout.addWidget(self.send_button)
        
        input_layout.addLayout(tool_layout)
        chat_layout.addWidget(self.input_frame)
        
        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.chat_container)
        
        # 调试窗口
        self.debug_window = DebugWindow(self)
        
        # 初始化表情选择器
        self.init_emoji_picker()
    
    def init_emoji_picker(self):
        """初始化表情选择器 (重构版：弃用 QMenu)"""
        # 实例化自定义 Popup
        self.emoji_popup = EmojiPopup(self.theme_dict, self)
        self.emoji_popup.emoji_selected.connect(
            lambda emoji: (
                self.text_edit.textCursor().insertText(emoji),
                self.text_edit.setFocus()
            )
        )
        
        # 将按钮点击事件重定向到显示 Popup
        self.emoji_button.clicked.disconnect() # 断开原有连接（如果有）
        self.emoji_button.clicked.connect(self.toggle_emoji_popup)

    def toggle_emoji_popup(self):
        """显示表情悬浮窗"""
        # 获取按钮的全局坐标
        button_pos = self.emoji_button.mapToGlobal(QPoint(0, 0))
        # 弹出位置：在按钮上方 10px
        popup_x = button_pos.x() - (self.emoji_popup.width() // 2) + (self.emoji_button.width() // 2)
        popup_y = button_pos.y() - self.emoji_popup.height() - 10
        
        self.emoji_popup.move(popup_x, popup_y)
        self.emoji_popup.show()
    
    def apply_theme(self):
        """应用主题"""
        t = self.theme_dict
        font_size = self.config_manager.get("font_size", 10)
        
        # 更新主题按钮
        self.theme_button.setText("🌞" if t['name'] == 'dark' else "🌙")
        
        # 更新搜索框样式
        if hasattr(self, 'search_input'):
            self.search_input.setStyleSheet(
                f"background: {t['input_bg']}; border: 1px solid {t['border']}; "
                f"border-radius: 15px; padding: 0 10px; color: {t['text']}; "
                f"font-size: {font_size}pt; font-family: 'Segoe UI', 'Microsoft YaHei UI';"
            )
        
        # 应用样式表
        self.setStyleSheet(f"""
            * {{ 
                font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei UI", sans-serif;
                font-size: {font_size}pt; 
                color: {t['text']}; 
            }}
            QMainWindow {{ background: {t['bg']}; }}
            #side, #hdr {{ 
                background: {t['sidebar']}; 
                border: none; 
            }}
            #inp {{
                background: {t['bg']};
                border-top: 1px solid {t['border']}; 
            }}
            #side {{ 
                border-right: 1px solid {t['border']}; 
            }}
            #hdr {{ 
                border-bottom: 1px solid {t['border']}; 
            }}
            #side_list, #msgs {{ 
                background: {t['bg']}; 
                border: none; 
            }}
            #side_list::item:selected {{ 
                background: {t['item_selected']}; 
                border-left: 3px solid #1A73E8; 
            }}
            #side_list::item:hover {{ 
                background: {t['item_hover']}; 
            }}
            #edt {{ 
                background: {t['input_bg']}; 
                color: {t['text']};
                border: 1px solid {t['border']}; 
                border-radius: 8px; 
                padding: 8px; 
                selection-background-color: #1A73E8;
            }}
            QPushButton {{ 
                background: #1A73E8; 
                color: white; 
                border-radius: 5px; 
                padding: 5px 15px; 
                font-weight: bold; 
            }}
            QPushButton:hover {{ 
                background: #1557b0; 
            }}
            QToolButton {{ 
                border: none; 
                background: transparent; 
                font-size: {font_size + 2}pt; 
            }}
            QToolButton:hover {{ 
                background: rgba(128, 128, 128, 0.2); 
                border-radius: 4px; 
            }}
            QScrollBar:vertical {{ 
                background: transparent; 
                width: 10px; 
                margin: 0px;
            }}
            QScrollBar::handle:vertical {{ 
                background: rgba(128, 128, 128, 0.3); 
                min-height: 30px;
                border-radius: 5px; 
                margin: 2px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: rgba(128, 128, 128, 0.5);
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)
        
        # 更新侧边栏项目
        for i in range(self.sidebar_list.count()):
            item = self.sidebar_list.item(i)
            widget = self.sidebar_list.itemWidget(item)
            if widget:
                widget.update_theme(t)
        
        # 更新消息气泡
        for i in range(self.messages_list.count()):
            item = self.messages_list.item(i)
            widget = self.messages_list.itemWidget(item)
            if isinstance(widget, MessageBubble):
                widget.update_theme(t)
    
    def toggle_theme(self):
        """切换主题"""
        new_theme = "dark" if self.theme == "light" else "light"
        self.config_manager.set("theme", new_theme)
        self.config_manager.save()
        self.init_state()
        self.apply_theme()
        
        self.log.info(f"Theme switched to {new_theme}")
    
    def load_sessions(self):
        """加载会话列表"""
        try:
            # 清空列表
            self.sidebar_list.clear()
            
            # 获取会话列表
            sessions = self.session_manager.get_sessions()
            
            # 添加到列表
            for session in sessions:
                item = QListWidgetItem(self.sidebar_list)
                widget = ChatListItem(
                    session["title"],
                    f"Updated: {session['updated_at'].split('T')[0]}",
                    session["icon"],
                    self.theme_dict,
                    self.lang
                )
                item.setSizeHint(widget.sizeHint())
                item.setData(Qt.UserRole, session["id"])
                self.sidebar_list.addItem(item)
                self.sidebar_list.setItemWidget(item, widget)
            
            self.log.info(f"Loaded {len(sessions)} sessions")
        except Exception as e:
            self.log.error(f"Failed to load sessions: {e}")
    
    def create_default_session(self):
        """创建默认会话"""
        # 检查是否有会话
        sessions = self.session_manager.get_sessions()
        if not sessions:
            # 创建默认会话
            session_id = self.session_manager.create_session(
                "AI Assistant",
                "Default chat",
                "AI"
            )
            if session_id:
                self.switch_session(session_id)
        elif self.current_session_id is None:
            # 切换到第一个会话
            self.switch_session(sessions[0]["id"])
    
    def create_new_session(self):
        """创建新会话"""
        try:
            # 显示输入对话框
            title, ok = QInputDialog.getText(
                self,
                "新建会话",
                "会话标题:"
            )
            
            if ok and title.strip():
                session_id = self.session_manager.create_session(
                    title.strip(),
                    "New session",
                    "AI"
                )
                
                if session_id:
                    # 重新加载会话列表
                    self.load_sessions()
                    # 切换到新会话
                    self.switch_session(session_id)
                    self.log.info(f"New session created: {session_id} - {title}")
        except Exception as e:
            self.log.error(f"Failed to create new session: {e}")
    
    def switch_session(self, session_id):
        """切换会话"""
        try:
            # 添加消息列表淡出动画
            self.fade_out_messages()
            
            # 更新当前会话 ID
            self.current_session_id = session_id
            
            # 获取会话信息
            session = self.session_manager.get_session(session_id)
            if not session:
                return
            
            # 更新会话标题
            self.session_title.setText(session["title"])
            
            # 清空消息列表
            self.messages_list.clear()
            self.history = []
            
            # 加载会话消息
            messages = self.session_manager.get_messages(session_id)
            for msg in messages:
                self.add_message(msg["content"], msg["is_self"])
                if msg["is_self"]:
                    self.history.append({"role": "user", "content": msg["content"]})
                else:
                    self.history.append({"role": "assistant", "content": msg["content"]})
            
            self.log.info(f"Switched to session: {session_id} - {session['title']}")
        except Exception as e:
            self.log.error(f"Failed to switch session: {e}")
    
    def fade_out_messages(self):
        """消息列表淡出动画"""
        # 为所有消息气泡添加淡出动画（使用 QGraphicsOpacityEffect）
        from PySide6.QtWidgets import QGraphicsOpacityEffect
        for i in range(self.messages_list.count()):
            item = self.messages_list.item(i)
            widget = self.messages_list.itemWidget(item)
            if widget and isinstance(widget, MessageBubble):
                # 如果已经有 opacity_effect，直接使用；否则创建新的
                if hasattr(widget, 'opacity_effect') and widget.opacity_effect:
                    effect = widget.opacity_effect
                else:
                    effect = QGraphicsOpacityEffect(widget)
                    widget.setGraphicsEffect(effect)
                    widget.opacity_effect = effect
                
                animation = QPropertyAnimation(effect, b"opacity")
                animation.setDuration(200)
                animation.setStartValue(1.0)
                animation.setEndValue(0.0)
                animation.start()
    
    def on_session_clicked(self, item):
        """会话点击事件"""
        session_id = item.data(Qt.UserRole)
        if session_id:
            self.switch_session(session_id)
    
    def show_session_context_menu(self, pos):
        """显示会话上下文菜单"""
        item = self.sidebar_list.itemAt(pos)
        if not item:
            # 如果没有选中会话，显示导入选项
            menu = QMenu(self)
            import_action = menu.addAction("导入会话")
            import_action.triggered.connect(self.import_session)
            menu.exec(self.sidebar_list.mapToGlobal(pos))
            return
        
        session_id = item.data(Qt.UserRole)
        if not session_id:
            return
        
        # 创建菜单
        menu = QMenu(self)
        
        # 重命名
        rename_action = menu.addAction("重命名")
        rename_action.triggered.connect(lambda: self.rename_session(session_id))
        
        # 归档
        archive_action = menu.addAction("归档")
        archive_action.triggered.connect(lambda: self.archive_session(session_id))
        
        # 删除
        delete_action = menu.addAction("删除")
        delete_action.triggered.connect(lambda: self.delete_session(session_id))
        
        # 导出
        export_action = menu.addAction("导出")
        export_action.triggered.connect(lambda: self.export_session(session_id))
        
        # 显示菜单
        menu.exec(self.sidebar_list.mapToGlobal(pos))
    
    def rename_session(self, session_id):
        """重命名会话"""
        try:
            session = self.session_manager.get_session(session_id)
            if not session:
                return
            
            title, ok = QInputDialog.getText(
                self,
                "重命名会话",
                "新标题:",
                text=session["title"]
            )
            
            if ok and title.strip():
                self.session_manager.update_session(session_id, title=title.strip())
                self.load_sessions()
                # 重新切换到当前会话以更新标题
                if self.current_session_id == session_id:
                    self.switch_session(session_id)
        except Exception as e:
            self.log.error(f"Failed to rename session: {e}")
    
    def archive_session(self, session_id):
        """归档会话"""
        try:
            if session_id == self.current_session_id:
                QMessageBox.warning(
                    self,
                    "警告",
                    "不能归档当前活跃会话！"
                )
                return
            
            if QMessageBox.question(
                self,
                "归档会话",
                "确定要归档此会话吗？"
            ) == QMessageBox.Yes:
                self.session_manager.archive_session(session_id)
                self.load_sessions()
        except Exception as e:
            self.log.error(f"Failed to archive session: {e}")
    
    def delete_session(self, session_id):
        """删除会话"""
        try:
            if session_id == self.current_session_id:
                QMessageBox.warning(
                    self,
                    "警告",
                    "不能删除当前活跃会话！"
                )
                return
            
            if QMessageBox.question(
                self,
                "删除会话",
                "确定要删除此会话吗？此操作不可恢复！"
            ) == QMessageBox.Yes:
                self.session_manager.delete_session(session_id)
                self.load_sessions()
        except Exception as e:
            self.log.error(f"Failed to delete session: {e}")
    
    def export_session(self, session_id):
        """导出会话"""
        try:
            export_path = self.session_manager.export_session(session_id)
            if export_path:
                QMessageBox.information(
                    self,
                    "导出成功",
                    f"会话已导出到: {export_path}"
                )
        except Exception as e:
            self.log.error(f"Failed to export session: {e}")
    
    def import_session(self):
        """导入会话"""
        try:
            # 打开文件选择对话框
            file_dialog = QFileDialog()
            file_dialog.setFileMode(QFileDialog.ExistingFile)
            file_dialog.setNameFilter("JSON Files (*.json)")
            
            if file_dialog.exec():
                import_path = file_dialog.selectedFiles()[0]
                
                # 调用会话管理器导入会话
                new_session_id = self.session_manager.import_session(import_path)
                
                if new_session_id:
                    # 重新加载会话列表
                    self.load_sessions()
                    # 切换到新导入的会话
                    self.switch_session(new_session_id)
                    
                    QMessageBox.information(
                        self,
                        "导入成功",
                        "会话已成功导入"
                    )
                else:
                    QMessageBox.warning(
                        self,
                        "导入失败",
                        "会话导入失败，请检查文件格式是否正确"
                    )
        except Exception as e:
            self.log.error(f"Failed to import session: {e}")
            QMessageBox.error(
                self,
                "错误",
                f"导入会话时发生错误: {str(e)}"
            )
    
    def stop_generation(self):
        """停止生成"""
        if hasattr(self, 'worker') and self.worker and self.worker.isRunning():
            self.worker.terminate() # 强制停止线程
            self.worker.wait()
            self.log.info("AI generation stopped by user")
            self.on_worker_finished()

    def send_message(self):
        """发送消息"""
        # 如果正在生成，则执行停止逻辑
        if hasattr(self, 'worker') and self.worker and self.worker.isRunning():
            self.stop_generation()
            return

        text = self.text_edit.toPlainText().strip()
        if not text:
            return
        
        # 获取配置
        api_url = self.config_manager.get("api_url")
        api_key = self.config_manager.get("api_key")
        model = self.config_manager.get("model")
        
        # 验证配置
        if not api_key:
            QMessageBox.warning(
                self,
                "配置错误",
                "请先在设置中配置 API Key！"
            )
            return
        
        if not api_url:
            QMessageBox.warning(
                self,
                "配置错误",
                "请先在设置中配置 API URL！"
            )
            return
        
        # 确保 URL 格式正确（包含 /chat/completions）
        if not api_url.endswith("/chat/completions"):
            api_url = api_url.rstrip("/") + "/chat/completions"
        
        # 添加用户消息
        self.add_message(text, True)
        self.text_edit.clear()
        
        # 添加到历史记录
        self.history.append({"role": "user", "content": text})
        
        # 优化：限制历史消息数量，减少内存使用
        max_history_length = 100  # 最多保留100条消息
        if len(self.history) > max_history_length:
            # 只保留最近的消息
            self.history = self.history[-max_history_length:]
        
        # 保存到数据库
        if self.current_session_id:
            self.session_manager.add_message(self.current_session_id, text, True)
        
        # 获取当前附件并清空列表
        attachments = getattr(self, 'current_attachments', [])
        self.current_attachments = []
        
        # 禁用发送按钮和输入框，防止重复发送
        self.send_button.setEnabled(False)
        self.text_edit.setEnabled(False)
        
        # 添加 AI 正在输入消息
        self.current_ai_bubble = self.add_message(self.translations["ai_typing"], False)
        
        # 启动聊天工作线程
        self.worker = ChatWorker(
            api_url,
            api_key,
            model,
            self.history,
            attachments=attachments
        )
        
        # 将发送按钮变为停止按钮
        self.send_button.setText("⏹ 停止")
        self.send_button.setStyleSheet("background-color: #D93025;") # 红色背景
        self.send_button.setEnabled(True)
        
        self.worker.signals.received_chunk.connect(self.on_chunk_received)
        self.worker.signals.error.connect(self.on_error)
        self.worker.signals.finished.connect(self.on_worker_finished)
        self.worker.start()
    
    def on_worker_finished(self):
        """工作线程完成时的处理"""
        # 保存 AI 回复到数据库
        if self.current_session_id and hasattr(self, 'current_ai_bubble'):
            ai_text = self.current_ai_bubble.get_content()
            if ai_text and ai_text != self.translations["ai_typing"]:
                self.session_manager.add_message(self.current_session_id, ai_text, False)
                # 添加到历史记录
                self.history.append({"role": "assistant", "content": ai_text})
        
        # 恢复发送按钮状态
        self.send_button.setText(self.translations["send"])
        self.send_button.setStyleSheet("") # 恢复默认样式
        self.send_button.setEnabled(True)
        self.text_edit.setEnabled(True)
        self.text_edit.setFocus()  # 自动聚焦回输入框
    
    def on_chunk_received(self, chunk_type, content):
        """接收消息块"""
        self.current_ai_bubble.append_chunk(chunk_type, content)
        
        # 优化：根据设置和当前位置决定是否自动滚动
        if self.config_manager.get("auto_scroll", True):
            scrollbar = self.messages_list.verticalScrollBar()
            if scrollbar.value() >= scrollbar.maximum() - 100:
                self.smooth_scroll_to_bottom()

    def smooth_scroll_to_bottom(self):
        """平滑滚动到底部"""
        scrollbar = self.messages_list.verticalScrollBar()
        target_value = scrollbar.maximum()
        
        if not hasattr(self, 'scroll_animation'):
            self.scroll_animation = QPropertyAnimation(scrollbar, b"value")
            self.scroll_animation.setEasingCurve(QEasingCurve.OutCubic)
            self.scroll_animation.setDuration(300)
            
        if self.scroll_animation.state() == QPropertyAnimation.Running:
            self.scroll_animation.stop()
            
        self.scroll_animation.setStartValue(scrollbar.value())
        self.scroll_animation.setEndValue(target_value)
        self.scroll_animation.start()
    
    def on_error(self, error_message):
        """处理错误"""
        if hasattr(self, 'current_ai_bubble') and self.current_ai_bubble:
            self.current_ai_bubble.set_text(f"<span style='color:red;'>{error_message}</span>")
        
        # 重新启用发送按钮
        self.send_button.setEnabled(True)
        self.text_edit.setEnabled(True)
    
    def add_message(self, text, is_self):
        """添加消息"""
        # 优化：在显示前稍微清理一下文本，如果是纯图片路径则美化显示
        display_text = text
        
        item = QListWidgetItem(self.messages_list)
        bubble = MessageBubble(display_text, is_self, self.theme_dict)
        
        # 保存 item 引用
        bubble.list_item = item
        
        # 设置大小
        item.setSizeHint(bubble.sizeHint())
        
        # 连接大小变化信号
        bubble.size_changed.connect(
            lambda: item.setSizeHint(bubble.sizeHint())
        )
        
        self.messages_list.addItem(item)
        self.messages_list.setItemWidget(item, bubble)
        self.messages_list.scrollToBottom()
        
        return bubble
    
    def show_settings(self):
        """显示设置对话框"""
        dialog = SettingsDialog(self.config_manager, self)
        if dialog.exec():
            self.init_state()
            self.apply_theme()
            self.messages_list.clear()
            self.history = []
            
            self.log.info("Settings updated")
    
    def show_debug(self):
        """显示调试窗口"""
        self.debug_window.show()
    
    def show_feedback(self):
        """显示反馈对话框"""
        dialog = FeedbackDialog(self)
        dialog.exec()
    
    def toggle_search(self):
        """切换搜索"""
        # 后续实现
        pass
    
    def on_search_text_changed(self, text):
        """搜索文本变化处理"""
        search_text = text.lower()
        
        # 遍历所有会话项
        for i in range(self.sidebar_list.count()):
            item = self.sidebar_list.item(i)
            widget = self.sidebar_list.itemWidget(item)
            
            if widget:
                # 获取会话标题
                session_title = widget.title_label.text().lower()
                # 显示或隐藏项
                item.setHidden(search_text not in session_title)
    
    def add_attachment(self):
        """添加附件"""
        try:
            # 打开文件选择对话框
            file_dialog = QFileDialog()
            file_dialog.setFileMode(QFileDialog.ExistingFiles)
            file_dialog.setNameFilters([
                "All Files (*.*)",
                "Image Files (*.png *.jpg *.jpeg *.gif)",
                "Document Files (*.txt *.pdf *.doc *.docx)",
                "Code Files (*.py *.js *.html *.css)"
            ])
            
            if file_dialog.exec():
                selected_files = file_dialog.selectedFiles()
                
                for file_path in selected_files:
                    import os
                    file_size = os.path.getsize(file_path) / (1024 * 1024)
                    if file_size > 10:
                        QMessageBox.warning(self, "文件过大", f"文件 {os.path.basename(file_path)} 超过10MB限制")
                        continue
                    
                    file_name = os.path.basename(file_path)
                    file_ext = os.path.splitext(file_name)[1].lower()
                    
                    if not hasattr(self, 'current_attachments'):
                        self.current_attachments = []
                    
                    # 使用标准 Markdown 语法引用图片或附件
                    if file_ext in ('.png', '.jpg', '.jpeg', '.gif'):
                        # 使用 file:// 协议确保本地路径能被渲染
                        attachment_text = f"![{file_name}](file:///{file_path.replace('\\', '/')})"
                    else:
                        attachment_text = f"📎 [{file_name}](file:///{file_path.replace('\\', '/')})"
                    
                    # 将附件信息添加到输入框
                    self.text_edit.append(attachment_text)
                    self.current_attachments.append(file_path)
                    self.log.info(f"Attachment added: {file_path}")
        except Exception as e:
            self.log.error(f"Failed to add attachment: {e}")
    
    def on_resize(self, event):
        """窗口大小变化处理"""
        # 获取窗口宽度
        window_width = self.width()
        
        # 动态调整侧边栏宽度
        sidebar_width = min(max(window_width * 0.25, 200), 400)
        self.sidebar.setFixedWidth(sidebar_width)
        
        # 调整输入框高度
        window_height = self.height()
        input_height = min(max(window_height * 0.2, 120), 250)
        self.input_frame.setFixedHeight(input_height)
        
        # 调用父类的resizeEvent
        super().resizeEvent(event)
