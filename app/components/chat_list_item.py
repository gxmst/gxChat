from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel
from PySide6.QtCore import Qt

class ChatListItem(QWidget):
    def __init__(self, title_key, subtitle, icon, theme, lang, parent=None):
        super().__init__(parent)
        self.theme = theme
        self.title_key = title_key
        self.lang = lang
        
        self.init_ui(title_key, subtitle, icon)
    
    def init_ui(self, title_key, subtitle, icon):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 5, 10, 5)
        
        # 图标
        self.icon_label = QLabel(icon)
        self.icon_label.setFixedSize(35, 35)
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.icon_label.setStyleSheet(
            "background: #0078D4; color: white; border-radius: 5px;"
        )
        
        # 文本内容
        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)
        
        from app.utils.config import TRANSLATIONS
        self.title_label = QLabel(TRANSLATIONS[self.lang].get(title_key, title_key))
        self.subtitle_label = QLabel(subtitle)
        
        text_layout.addWidget(self.title_label)
        text_layout.addWidget(self.subtitle_label)
        
        layout.addWidget(self.icon_label)
        layout.addLayout(text_layout)
        layout.addStretch()
        
        self.update_style()
    
    def update_style(self):
        """更新样式"""
        self.title_label.setStyleSheet(
            f"color: {self.theme['text']}; font-weight: bold;"
        )
        self.subtitle_label.setStyleSheet(
            f"color: {self.theme['text_grey']}; font-size: 9pt;"
        )
    
    def update_theme(self, theme):
        """更新主题"""
        self.theme = theme
        self.update_style()
    
    def get_title(self):
        """获取标题"""
        from app.utils.config import TRANSLATIONS
        return TRANSLATIONS[self.lang].get(self.title_key, self.title_key)
