from PySide6.QtWidgets import QWidget, QGridLayout, QToolButton, QGraphicsDropShadowEffect, QFrame, QVBoxLayout
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QColor, QFont

class EmojiPopup(QWidget):
    """自定义表情悬浮面板，彻底解决 QMenu 的显示问题"""
    emoji_selected = Signal(str)
    
    def __init__(self, theme, parent=None):
        super().__init__(parent)
        self.theme = theme
        
        # 核心设置：设置为 Popup 模式，点击外部自动隐藏
        self.setWindowFlags(Qt.Popup | Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        self.init_ui()
        self.setup_shadow()
    
    def init_ui(self):
        # 使用容器来实现背景和边框
        self.container = QFrame(self)
        bg_color = self.theme.get('sidebar', "#2D2D30")
        border_color = self.theme.get('border', "#3E3E42")
        text_color = self.theme.get('text', "#FFFFFF")
        
        self.container.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border: 1px solid {border_color};
                border-radius: 8px;
            }}
        """)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.addWidget(self.container)
        
        grid_layout = QGridLayout(self.container)
        grid_layout.setSpacing(5)
        
        # 精选表情列表
        emojis = [
            "👍", "😂", "🤔", "👀", "🔥", "🚀", "❤️", "✨",
            "😭", "🎉", "🙏", "💪", "😊", "😮", "😴", "💻",
            "🎨", "📚", "🍕", "☕", "🎵", "🎬", "🏠", "🌍",
            "⚡", "⭐", "💯", "🎯", "🤩", "😎", "😍", "🤗",
            "💡", "📍", "🔔", "✅", "❌", "🌈", "🎈", "🐱"
        ]
        
        for i, emoji in enumerate(emojis):
            btn = QToolButton()
            btn.setText(emoji)
            btn.setFixedSize(40, 40)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet(f"""
                QToolButton {{
                    background: transparent;
                    border: none;
                    border-radius: 4px;
                    font-family: "Segoe UI Emoji", "Apple Color Emoji";
                    font-size: 20px;
                    color: {text_color};
                }}
                QToolButton:hover {{
                    background-color: rgba(26, 115, 232, 0.2);
                }}
            """)
            btn.clicked.connect(lambda checked=False, e=emoji: self.on_click(e))
            grid_layout.addWidget(btn, i // 8, i % 8)
            
        # 设置固定大小
        self.setFixedSize(360, 280)
        
    def setup_shadow(self):
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 100))
        shadow.setOffset(0, 5)
        self.container.setGraphicsEffect(shadow)
        
    def on_click(self, emoji):
        self.emoji_selected.emit(emoji)
        self.hide()
