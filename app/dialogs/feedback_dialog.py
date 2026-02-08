from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QTextEdit, QComboBox, 
    QPushButton, QMessageBox, QLabel, QFileDialog
)
from PySide6.QtCore import Qt
from app.utils.logger import LogManager

class FeedbackDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.log = LogManager.get_instance()
        self.setFixedSize(500, 450)
        self.setWindowTitle("用户反馈")
        self.init_ui()
        self.apply_theme_styles()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # 表单布局
        form_layout = QFormLayout()
        
        # 反馈类型
        self.feedback_type_combo = QComboBox()
        self.feedback_type_combo.addItems(["功能建议", "错误报告", "其他反馈"])
        form_layout.addRow("反馈类型", self.feedback_type_combo)
        
        # 反馈内容
        self.content_edit = QTextEdit()
        self.content_edit.setPlaceholderText("请详细描述您的反馈...")
        self.content_edit.setMinimumHeight(200)
        form_layout.addRow("反馈内容", self.content_edit)
        
        # 联系方式（可选）
        self.contact_edit = QTextEdit()
        self.contact_edit.setPlaceholderText("请留下您的联系方式（可选），以便我们回复您")
        self.contact_edit.setMinimumHeight(80)
        form_layout.addRow("联系方式", self.contact_edit)
        
        layout.addLayout(form_layout)
        
        # 上传附件按钮
        self.attach_button = QPushButton("上传附件")
        self.attach_button.setCursor(Qt.PointingHandCursor)
        self.attach_button.clicked.connect(self.upload_attachment)
        self.attachments = []
        layout.addWidget(self.attach_button)
        
        layout.addStretch()
        
        # 提交按钮
        self.submit_button = QPushButton("提交反馈")
        self.submit_button.setCursor(Qt.PointingHandCursor)
        self.submit_button.clicked.connect(self.submit_feedback)
        layout.addWidget(self.submit_button)
    
    def apply_theme_styles(self):
        """应用主题样式"""
        from app.utils.config import ConfigManager, LIGHT_THEME, DARK_THEME
        config_manager = ConfigManager()
        theme = config_manager.get("theme")
        t = LIGHT_THEME if theme == "light" else DARK_THEME
        
        self.setStyleSheet(f"""
            QDialog {{ background: {t['bg']}; }}
            QLabel, QComboBox {{ color: {t['text']}; }}
            QTextEdit, QComboBox {{
                background: {t['input_bg']};
                color: {t['text']};
                border: 1px solid {t['border']};
                border-radius: 4px;
                padding: 5px;
            }}
            QPushButton {{
                background: #1A73E8;
                color: white;
                border-radius: 5px;
                padding: 8px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: #1557b0;
            }}
        """)
    
    def upload_attachment(self):
        """上传附件"""
        try:
            file_dialog = QFileDialog()
            file_dialog.setFileMode(QFileDialog.ExistingFiles)
            file_dialog.setNameFilters([
                "Image Files (*.png *.jpg *.jpeg)",
                "Text Files (*.txt)",
                "All Files (*.*)"
            ])
            
            if file_dialog.exec():
                selected_files = file_dialog.selectedFiles()
                
                for file_path in selected_files:
                    # 检查文件大小（限制为5MB）
                    import os
                    file_size = os.path.getsize(file_path) / (1024 * 1024)
                    if file_size > 5:
                        QMessageBox.warning(
                            self,
                            "文件过大",
                            f"文件 {os.path.basename(file_path)} 超过5MB限制，无法上传"
                        )
                        continue
                    
                    self.attachments.append(file_path)
                
                if self.attachments:
                    QMessageBox.information(
                        self,
                        "上传成功",
                        f"已添加 {len(self.attachments)} 个附件"
                    )
        except Exception as e:
            self.log.error(f"Failed to upload attachment: {e}")
            QMessageBox.error(
                self,
                "错误",
                f"上传附件失败: {str(e)}"
            )
    
    def submit_feedback(self):
        """提交反馈"""
        try:
            feedback_type = self.feedback_type_combo.currentText()
            content = self.content_edit.toPlainText().strip()
            contact = self.contact_edit.toPlainText().strip()
            
            if not content:
                QMessageBox.warning(
                    self,
                    "内容为空",
                    "请填写反馈内容"
                )
                return
            
            # 保存反馈到文件
            import os
            import json
            from datetime import datetime
            
            # 创建反馈目录
            feedback_dir = "feedback"
            if not os.path.exists(feedback_dir):
                os.makedirs(feedback_dir)
            
            # 生成反馈文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            feedback_file = os.path.join(feedback_dir, f"feedback_{timestamp}.json")
            
            # 构建反馈数据
            feedback_data = {
                "type": feedback_type,
                "content": content,
                "contact": contact,
                "timestamp": datetime.now().isoformat(),
                "attachments": self.attachments
            }
            
            # 保存到文件
            with open(feedback_file, 'w', encoding='utf-8') as f:
                json.dump(feedback_data, f, ensure_ascii=False, indent=2)
            
            # 复制附件到反馈目录
            if self.attachments:
                attachments_dir = os.path.join(feedback_dir, f"attachments_{timestamp}")
                os.makedirs(attachments_dir, exist_ok=True)
                
                for i, attachment_path in enumerate(self.attachments):
                    import shutil
                    try:
                        dest_path = os.path.join(attachments_dir, f"attachment_{i}{os.path.splitext(attachment_path)[1]}")
                        shutil.copy2(attachment_path, dest_path)
                    except Exception as e:
                        self.log.error(f"Failed to copy attachment: {e}")
            
            self.log.info(f"Feedback submitted: {feedback_file}")
            
            QMessageBox.information(
                self,
                "提交成功",
                "感谢您的反馈！我们会认真考虑您的建议。"
            )
            
            self.accept()
        except Exception as e:
            self.log.error(f"Failed to submit feedback: {e}")
            QMessageBox.error(
                self,
                "错误",
                f"提交反馈失败: {str(e)}"
            )
