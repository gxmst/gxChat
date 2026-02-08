from PySide6.QtWidgets import QTextEdit
from PySide6.QtCore import Qt, Signal

class ChatTextEdit(QTextEdit):
    send_signal = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setPlaceholderText("输入消息... (Enter 发送, Shift+Enter 换行)")
        self.setAcceptRichText(False)  # 只接受纯文本
        self.setTabChangesFocus(False)  # Tab 键不切换焦点
    
    def keyPressEvent(self, event):
        # Enter 发送消息
        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            if event.modifiers() != Qt.ShiftModifier:
                self.send_signal.emit()
                event.accept()
                return
        
        # Tab 键插入制表符
        elif event.key() == Qt.Key_Tab:
            self.insertPlainText("    ")  # 插入4个空格
            event.accept()
            return
        
        super().keyPressEvent(event)
    
    def focusInEvent(self, event):
        """获得焦点时的处理"""
        super().focusInEvent(event)
    
    def focusOutEvent(self, event):
        """失去焦点时的处理"""
        super().focusOutEvent(event)
