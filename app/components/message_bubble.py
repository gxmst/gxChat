import markdown
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QGraphicsOpacityEffect, QTextBrowser
from PySide6.QtCore import Qt, Signal, QPropertyAnimation, QEasingCurve, QPoint, QTimer
from PySide6.QtGui import QDesktopServices

class MessageBubble(QWidget):
    size_changed = Signal()
    
    def __init__(self, text, is_self=False, theme=None, parent=None):
        super().__init__(parent)
        self.theme = theme
        self.is_self = is_self
        self.raw_reasoning = ""
        self.raw_content = text if is_self else ""
        self.is_first_chunk = True
        
        # ID 映射字典，存储代码块原始内容
        self.code_block_store = {}
        self._next_id = 1
        
        self.init_ui()
        if is_self:
            self.render_markdown()
        else:
            if text:
                self.raw_content = text
                self.render_markdown()
        
        # 深度 UX 优化：入场动画（透明度 + 位移）
        self.setup_entry_animation()

    def setup_entry_animation(self):
        """设置入场动画：透明度渐变"""
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.opacity_effect.setOpacity(0.0)
        self.setGraphicsEffect(self.opacity_effect)
        
        # 透明度动画 - 使用稳健的 400ms 渐变
        self.op_anim = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.op_anim.setDuration(400)
        self.op_anim.setStartValue(0.0)
        self.op_anim.setEndValue(1.0)
        self.op_anim.setEasingCurve(QEasingCurve.OutCubic)
        self.op_anim.start()
    
    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 4, 10, 4)
        layout.setSpacing(8)
        
        # 头像
        avatar_text = "ME" if self.is_self else "AI"
        self.avatar = QLabel(avatar_text)
        self.avatar.setFixedSize(35, 35)
        self.avatar.setAlignment(Qt.AlignCenter)
        
        # 消息内容 - 改用 QTextBrowser 以支持更好的 HTML/CSS 和交互
        self.lbl = QTextBrowser()
        self.lbl.setOpenExternalLinks(False) # 我们自己处理链接点击
        self.lbl.anchorClicked.connect(self.handle_anchor_clicked)
        self.lbl.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.lbl.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.lbl.setFrameShape(QTextBrowser.NoFrame)
        self.lbl.document().setDocumentMargin(0)
        self.lbl.setReadOnly(True)
        # 允许选择文本
        self.lbl.setTextInteractionFlags(Qt.TextSelectableByMouse | Qt.LinksAccessibleByMouse)
        
        # 设置样式
        if self.is_self:
            self.avatar.setStyleSheet(
                f"background: {self.theme['avatar_user']}; color: white; border-radius: 17px;"
            )
            self.lbl.setStyleSheet(
                f"background: {self.theme['bubble_user_bg']}; color: {self.theme['bubble_text']}; "
                f"border-radius: 10px; padding: 8px 12px;"
            )
            self.lbl.setMaximumWidth(600)
            layout.addStretch()
            layout.addWidget(self.lbl, 0, Qt.AlignTop) # 顶部对齐
            layout.addWidget(self.avatar, 0, Qt.AlignTop) # 顶部对齐
        else:
            # 深色模式下提高 AI 气泡对比度
            is_dark = self.theme.get('name') == 'dark'
            ai_bg = "#3E3E42" if is_dark else self.theme['bubble_ai_bg']
            ai_border = f"1px solid {self.theme['border']}" if is_dark else "none"
            
            self.avatar.setStyleSheet(
                f"background: {self.theme['avatar_ai']}; color: white; border-radius: 17px;"
            )
            self.lbl.setStyleSheet(
                f"background: {ai_bg}; color: {self.theme['bubble_text']}; "
                f"border-radius: 10px; padding: 8px 12px; border: {ai_border};"
            )
            layout.addWidget(self.avatar, 0, Qt.AlignTop) # 顶部对齐
            layout.addWidget(self.lbl, 1, Qt.AlignTop) # 顶部对齐
            layout.addStretch()
    
    def update_theme(self, theme):
        self.theme = theme
        
        if self.is_self:
            self.avatar.setStyleSheet(
                f"background: {theme['avatar_user']}; color: white; border-radius: 17px;"
            )
            self.lbl.setStyleSheet(
                f"background: {theme['bubble_user_bg']}; color: {theme['bubble_text']}; "
                f"border-radius: 10px; padding: 8px 12px;"
            )
        else:
            self.avatar.setStyleSheet(
                f"background: {theme['avatar_ai']}; color: white; border-radius: 17px;"
            )
            self.lbl.setStyleSheet(
                f"background: {theme['bubble_ai_bg']}; color: {theme['bubble_text']}; "
                f"border-radius: 10px; padding: 8px 12px;"
            )
        
        self.render_markdown()
    
    def append_chunk(self, chunk_type, content):
        if not content:
            return
        
        if not self.is_self and self.is_first_chunk:
            self.raw_content = ""
            self.is_first_chunk = False
        
        if chunk_type == "reasoning":
            self.raw_reasoning += content
        else:
            self.raw_content += content
        
        self.render_markdown()
    
    def render_markdown(self):
        import re
        is_dark = self.theme.get('name') == 'dark'
        
        # 稳健配色方案
        if is_dark:
            content_bg = "#1E1E1E"
            header_bg = "#2D2D30"
            border_color = "#333333"
            tag_color = "#AAAAAA"
            link_color = "#FFFFFF"
            btn_bg = "#3E3E42"
        else:
            content_bg = "#F6F8FA"
            header_bg = "#EBEEF1"
            border_color = "#DADCE0"
            tag_color = "#5F6368"
            link_color = "#333333"
            btn_bg = "#E0E0E0"
        
        style = f"""
        <style>
            * {{
                font-family: "Segoe UI", "Microsoft YaHei UI";
                color: {self.theme['bubble_text']};
            }}
            p {{ margin-bottom: 6px; }}
            pre, code {{
                font-family: "Courier New", "Consolas", monospace;
                font-size: 10pt;
            }}
            ul, ol {{ margin: 8px 0; padding-left: 24px; }}
            blockquote {{ border-left: 4px solid #1A73E8; padding-left: 12px; color: #888; }}
            img {{ border-radius: 8px; border: 1px solid {self.theme['border']}; max-width: 100%; }}
        </style>
        """
        
        # 重置字典
        self.code_block_store = {}
        uid_counter = 1
        
        # 处理思考内容
        reasoning_html = ""
        if self.raw_reasoning:
            raw_reasoning_md = markdown.markdown(self.raw_reasoning, extensions=['fenced_code'])
            reasoning_html = f'''
            <div style="color: #888888; border-left: 3px solid #ccc; 
                      padding-left: 8px; margin-bottom: 10px; font-style: italic;">
                {raw_reasoning_md}
            </div>
            '''
        
        # 处理主要内容
        content_html = markdown.markdown(self.raw_content, extensions=['fenced_code'])
        
        # 架构级修复：字典映射法 (ID-Based Lookup)
        def wrap_code(match):
            nonlocal uid_counter
            lang = (match.group(1) or "CODE").upper()
            if lang == "TEXT": lang = "CODE"
            code_content = match.group(2)
            
            # 生成唯一 ID 并存储
            uid = f"code_{uid_counter}"
            uid_counter += 1
            # 存储转义后的原始内容，以便复制
            self.code_block_store[uid] = code_content
            
            return f"""
            <div style="margin: 12px 0px; border: 1px solid {border_color}; border-radius: 6px; overflow: hidden;">
                <table width="100%" cellspacing="0" cellpadding="0" border="0">
                    <tr>
                        <td style="background-color: {header_bg}; padding: 6px 12px; text-align: left; color: {tag_color}; font-weight: bold; font-family: 'Segoe UI', sans-serif; font-size: 9pt;">{lang}</td>
                        <td style="background-color: {header_bg}; padding: 6px 12px; text-align: right;">
                            <a href="copy://{uid}" id="copy_{uid}" style="text-decoration: none; color: {link_color}; background-color: {btn_bg}; padding: 3px 8px; border-radius: 4px; font-size: 9pt;">📋 复制</a>
                        </td>
                    </tr>
                    <tr>
                        <td colspan="2" style="background-color: {content_bg}; padding: 0px;">
                            <pre style="margin: 0px; padding: 12px; background-color: {content_bg}; color: {is_dark and '#D4D4D4' or '#24292E'}; font-family: 'Courier New', 'Consolas', monospace; font-size: 10pt; white-space: pre;"><code>{code_content}</code></pre>
                        </td>
                    </tr>
                </table>
            </div>
            """

        content_html = re.sub(r'<pre><code(?: class="language-(\w+)")?>(.*?)</code></pre>', wrap_code, content_html, flags=re.DOTALL)

        final_html = style + reasoning_html + content_html
        self.lbl.setHtml(final_html)
        
        # 动态调整高度核心逻辑（不要改动）
        self.adjust_height()
        
    def adjust_height(self):
        """核心动态增长逻辑：根据文档内容调整 QTextBrowser 高度"""
        doc = self.lbl.document()
        doc.setTextWidth(self.lbl.viewport().width())
        # 修复高度截断：增加 25px 缓冲值
        new_height = doc.size().height() + 25
        self.lbl.setFixedHeight(new_height)
        self.setFixedHeight(new_height + 25) # 加上 margins 和缓冲区
        self.size_changed.emit()

    def handle_anchor_clicked(self, url):
        """处理代码复制逻辑 - 字典映射版"""
        url_str = url.toString()
        if url_str.startswith("copy://code_"):
            try:
                uid = url_str.replace("copy://", "")
                from PySide6.QtWidgets import QApplication
                import html
                
                # 直接从存储中获取内容
                code_content = self.code_block_store.get(uid, "")
                if code_content:
                    # 还原 HTML 实体（如 < 还原为 <）
                    final_code = html.unescape(code_content).strip()
                    QApplication.clipboard().setText(final_code)
                    
                    # 视觉反馈
                    current_html = self.lbl.toHtml()
                    # 临时修改按钮文字
                    feedback_html = current_html.replace(f'id="copy_{uid}">📋 复制</a>', f'id="copy_{uid}" style="color: #28A745;">✅ 已复制!</a>')
                    self.lbl.setHtml(feedback_html)
                    
                    # 1秒后自动恢复（通过重新渲染）
                    QTimer.singleShot(1000, self.render_markdown)
            except Exception as e:
                print(f"Copy system error: {e}")
        else:
            QDesktopServices.openUrl(url)

    def log_info_temp(self, text):
        """显示临时提示标签"""
        if hasattr(self, 'tip_label'):
            self.tip_label.deleteLater()
            
        self.tip_label = QLabel(text, self)
        self.tip_label.setStyleSheet("background: #1A73E8; color: white; padding: 4px 8px; border-radius: 4px;")
        self.tip_label.setAlignment(Qt.AlignCenter)
        self.tip_label.adjustSize()
        
        # 定位在气泡上方
        self.tip_label.move((self.width() - self.tip_label.width()) // 2, 5)
        self.tip_label.show()
        
        # 1.5秒后消失
        QTimer.singleShot(1500, self.tip_label.deleteLater)
    
    def set_text(self, text):
        self.raw_content = text
        self.render_markdown()
    
    def get_content(self):
        return self.raw_content

    def mouseDoubleClickEvent(self, event):
        """双击气泡尝试复制最近的代码块"""
        if not self.raw_content:
            return
            
        import re
        from PySide6.QtGui import QClipboard
        from PySide6.QtWidgets import QApplication
        
        # 提取所有代码块
        code_pattern = re.compile(r'```(?:\w+)?\n(.*?)\n```', re.DOTALL)
        matches = code_pattern.findall(self.raw_content)
        
        if matches:
            # 复制最后一个代码块（通常是用户最想复制的）
            code_content = matches[-1].strip()
            QApplication.clipboard().setText(code_content)
            # 可以在此处添加一个临时的“已复制”小提示，但为了简洁先保持现状
