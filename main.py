#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChatBox Pro - 智能聊天软件

一个基于 PySide6 开发的 AI 聊天软件，支持多模型、多会话管理等功能。
"""

import sys
import os

# 禁用未验证 HTTPS 请求的警告
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication
from app.main_window import ChatBox

if __name__ == "__main__":
    # 启用高 DPI 缩放
    os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "1"
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
    
    # 先创建 QApplication
    qapp = QApplication(sys.argv)
    
    # 设置全局默认字体以改善显示
    from PySide6.QtGui import QFont
    default_font = QFont("Microsoft YaHei UI", 10)
    default_font.setStyleStrategy(QFont.PreferAntialias)
    qapp.setFont(default_font)
    
    # 设置全局属性以优化字体渲染
    qapp.setStyle("Fusion")
    
    # 然后创建主窗口
    window = ChatBox()
    window.show()
    sys.exit(qapp.exec())
