from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit, QComboBox, 
    QPushButton, QMessageBox, QLabel, QSpinBox, QCheckBox
)
from PySide6.QtCore import Qt
from app.workers.api_worker import ApiWorker
from app.utils.logger import LogManager

class SettingsDialog(QDialog):
    def __init__(self, config_manager, parent=None):
        super().__init__(parent)
        self.config_manager = config_manager
        self.log = LogManager.get_instance()
        
        # 初始化状态
        self.lang = config_manager.get("lang")
        self.theme = config_manager.get("theme")
        
        from app.utils.config import TRANSLATIONS, LIGHT_THEME, DARK_THEME
        self.translations = TRANSLATIONS[self.lang]
        self.theme_dict = LIGHT_THEME if self.theme == "light" else DARK_THEME
        
        self.setFixedSize(500, 600)
        self.setWindowTitle(self.translations["settings"])
        
        self.init_ui()
        self.apply_theme_styles()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # 表单布局
        form_layout = QFormLayout()
        
        # API 地址
        self.api_url_edit = QLineEdit(self.config_manager.get("api_url"))
        form_layout.addRow(self.translations["api_host"], self.api_url_edit)
        
        # API 密钥
        self.api_key_edit = QLineEdit(self.config_manager.get("api_key"))
        self.api_key_edit.setEchoMode(QLineEdit.Password)
        form_layout.addRow(self.translations["api_key"], self.api_key_edit)
        
        # 模型选择
        from PySide6.QtWidgets import QHBoxLayout
        model_layout = QHBoxLayout()
        self.model_combo = QComboBox()
        self.model_combo.setEditable(True)
        self.model_combo.addItem(self.config_manager.get("model"))
        model_layout.addWidget(self.model_combo, 1)
        
        # 刷新模型按钮
        self.refresh_button = QPushButton("🔄")
        self.refresh_button.setCursor(Qt.PointingHandCursor)
        self.refresh_button.clicked.connect(self.fetch_models)
        model_layout.addWidget(self.refresh_button)
        form_layout.addRow(self.translations["model"], model_layout)
        
        # 语言设置
        self.language_combo = QComboBox()
        self.language_combo.addItems(["简体中文", "English"])
        self.language_combo.setCurrentIndex(0 if self.lang == "zh" else 1)
        form_layout.addRow(self.translations["lang"], self.language_combo)
        
        # 主题设置
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Light", "Dark"])
        self.theme_combo.setCurrentIndex(0 if self.theme == "light" else 1)
        form_layout.addRow(self.translations["appearance"], self.theme_combo)
        
        # 字体大小设置
        font_size_layout = QHBoxLayout()
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setMinimum(8)
        self.font_size_spin.setMaximum(24)
        self.font_size_spin.setValue(self.config_manager.get("font_size", 10))
        
        self.font_size_label = QLabel(f"{self.font_size_spin.value()}px")
        self.font_size_label.setStyleSheet("font-family: 'Segoe UI', Arial; font-weight: bold;")
        self.font_size_spin.valueChanged.connect(
            lambda v: self.font_size_label.setText(f"{v}px")
        )
        
        font_size_layout.addWidget(self.font_size_spin, 1)
        font_size_layout.addWidget(self.font_size_label)
        form_layout.addRow("字体大小", font_size_layout)
        
        # 消息显示设置
        self.show_timestamp_check = QCheckBox("显示消息时间戳")
        self.show_timestamp_check.setChecked(self.config_manager.get("show_timestamp", True))
        form_layout.addRow("", self.show_timestamp_check)
        
        # 自动滚动设置
        self.auto_scroll_check = QCheckBox("消息自动滚动到底部")
        self.auto_scroll_check.setChecked(self.config_manager.get("auto_scroll", True))
        form_layout.addRow("", self.auto_scroll_check)
        
        # 日志级别设置
        self.log_level_combo = QComboBox()
        self.log_level_combo.addItems(["DEBUG", "INFO", "WARNING", "ERROR"])
        current_log_level = self.config_manager.get("log_level", "INFO")
        self.log_level_combo.setCurrentText(current_log_level)
        form_layout.addRow("日志级别", self.log_level_combo)
        
        layout.addLayout(form_layout)
        
        # 测试连接按钮
        self.test_button = QPushButton(self.translations["test_conn"])
        self.test_button.setCursor(Qt.PointingHandCursor)
        self.test_button.clicked.connect(self.test_connection)
        layout.addWidget(self.test_button)
        
        layout.addStretch()
        
        # 保存按钮
        self.save_button = QPushButton(self.translations["save"])
        self.save_button.setCursor(Qt.PointingHandCursor)
        self.save_button.clicked.connect(self.save_settings)
        layout.addWidget(self.save_button)
    
    def apply_theme_styles(self):
        """应用主题样式"""
        t = self.theme_dict
        self.setStyleSheet(f"""
            QDialog, QWidget {{ 
                background: {t['bg']}; 
                color: {t['text']};
                font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei UI", sans-serif;
            }}
            QLabel {{ background: transparent; color: {t['text']}; }}
            QLineEdit, QComboBox, QSpinBox {{
                background: {t['input_bg']};
                color: {t['text']};
                border: 1px solid {t['border']};
                border-radius: 6px;
                padding: 6px;
            }}
            QComboBox::drop-down {{
                border: none;
            }}
            QCheckBox {{
                background: transparent;
                color: {t['text']};
            }}
            QPushButton {{
                background: #1A73E8;
                color: white;
                border-radius: 5px;
                padding: 8px;
                font-weight: bold;
                border: none;
            }}
            QPushButton:hover {{
                background: #1557b0;
            }}
        """)
    
    def fetch_models(self):
        """获取模型列表"""
        api_url = self.api_url_edit.text().strip()
        api_key = self.api_key_edit.text().strip()
        
        if not api_url or not api_key:
            QMessageBox.warning(
                self, 
                "Warning", 
                "Please enter API URL and API Key first!"
            )
            return
        
        self.log.info("Fetching models...")
        
        self.worker = ApiWorker("fetch_models", api_url, api_key)
        self.worker.result_signal.connect(self.on_models_fetched)
        self.worker.start()
    
    def on_models_fetched(self, success, data):
        """模型列表获取完成"""
        if success:
            self.model_combo.clear()
            for model in data:
                self.model_combo.addItem(model)
            self.log.info(f"Models fetched successfully: {len(data)} models")
        else:
            self.log.error(f"Failed to fetch models: {data}")
            QMessageBox.warning(
                self, 
                "Error", 
                f"Failed to fetch models: {data}"
            )
    
    def test_connection(self):
        """测试连接"""
        api_url = self.api_url_edit.text().strip()
        api_key = self.api_key_edit.text().strip()
        
        if not api_url or not api_key:
            QMessageBox.warning(
                self, 
                "Warning", 
                "Please enter API URL and API Key first!"
            )
            return
        
        self.log.info("Testing connection...")
        
        self.worker = ApiWorker("test", api_url, api_key)
        self.worker.result_signal.connect(self.on_connection_tested)
        self.worker.start()
    
    def on_connection_tested(self, success, message):
        """连接测试完成"""
        if success:
            self.log.info("Connection test successful")
            QMessageBox.information(
                self, 
                "Connection Test", 
                message
            )
        else:
            self.log.error(f"Connection test failed: {message}")
            QMessageBox.warning(
                self, 
                "Connection Test Failed", 
                message
            )
    
    def save_settings(self):
        """保存设置"""
        # 保存 API 设置
        self.config_manager.set("api_url", self.api_url_edit.text().strip())
        self.config_manager.set("api_key", self.api_key_edit.text().strip())
        self.config_manager.set("model", self.model_combo.currentText())
        
        # 保存语言设置
        lang = "zh" if self.language_combo.currentIndex() == 0 else "en"
        self.config_manager.set("lang", lang)
        
        # 保存主题设置
        theme = "light" if self.theme_combo.currentIndex() == 0 else "dark"
        self.config_manager.set("theme", theme)
        
        # 保存字体大小设置
        self.config_manager.set("font_size", self.font_size_spin.value())
        
        # 保存消息显示设置
        self.config_manager.set("show_timestamp", self.show_timestamp_check.isChecked())
        
        # 保存自动滚动设置
        self.config_manager.set("auto_scroll", self.auto_scroll_check.isChecked())
        
        # 保存日志级别设置
        self.config_manager.set("log_level", self.log_level_combo.currentText())
        
        self.config_manager.save()
        self.log.info("Settings saved successfully")
        
        QMessageBox.information(
            self, 
            "Success", 
            "Settings saved successfully!"
        )
        
        self.accept()
