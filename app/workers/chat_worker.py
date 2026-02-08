import json
import requests
import sys
import os
from PySide6.QtCore import QThread, QObject, Signal

# 兼容性导入
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

try:
    from app.utils.logger import LogManager
except ImportError:
    from utils.logger import LogManager

class ChatSignals(QObject):
    received_chunk = Signal(str, str)  # type, content
    error = Signal(str)
    finished = Signal()

import base64
import os

class ChatWorker(QThread):
    def __init__(self, api_url, api_key, model, messages, attachments=None):
        super().__init__()
        self.api_url = api_url
        self.api_key = api_key
        self.model = model
        self.messages = messages
        self.attachments = attachments or []
        self.signals = ChatSignals()
        self.response = None
        self.log = LogManager.get_instance()

    def run(self):
        # 1. 准备 Headers
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "text/event-stream"
        }

        # 2. 准备 Payload (处理图片附件)
        processed_messages = []
        for msg in self.messages:
            processed_messages.append(msg)

        # 如果有附件，将最近的一条用户消息转换为多模态格式
        if self.attachments and processed_messages and processed_messages[-1]["role"] == "user":
            import re
            last_msg = processed_messages[-1]
            raw_text = last_msg["content"]
            
            # 优化：从发送给 API 的文本中移除本地文件路径的 Markdown 引用，避免模型混淆
            # 匹配 ![name](file:///path) 或 📎 [name](file:///path)
            clean_text = re.sub(r'(!\[.*?\]|📎 \[.*?\])\(file:///.*?\)', '', raw_text).strip()
            
            # 如果清理后没文字了，保留一个空格或原文字（取决于策略）
            if not clean_text:
                clean_text = "查看附件图片"

            content = [{"type": "text", "text": clean_text}]
            
            has_valid_image = False
            for file_path in self.attachments:
                if not os.path.exists(file_path):
                    continue
                ext = os.path.splitext(file_path)[1].lower()
                if ext in ('.png', '.jpg', '.jpeg', '.gif'):
                    try:
                        with open(file_path, "rb") as f:
                            base64_image = base64.b64encode(f.read()).decode('utf-8')
                        mime_type = f"image/{ext[1:]}" if ext != '.jpg' else "image/jpeg"
                        content.append({
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{mime_type};base64,{base64_image}",
                                "detail": "auto"
                            }
                        })
                        has_valid_image = True
                    except Exception as e:
                        self.log.error(f"Failed to encode image {file_path}: {e}")
            
            if has_valid_image:
                processed_messages[-1]["content"] = content

        data = {
            "model": self.model,
            "messages": processed_messages,
            "stream": True
        }
        
        # 如果模型包含 deepseek 或 gemini，可以尝试增加 max_tokens 或其它参数
        if "deepseek" in self.model.lower() or "gemini" in self.model.lower():
            data["max_tokens"] = 8192

        try:
            # 3. 使用 requests + iter_lines
            # 注意：verify=False 会导致安全警告，建议在生产环境开启验证
            with requests.post(self.api_url, headers=headers, json=data, stream=True, timeout=(10, 120), verify=False) as response:
                if response.status_code != 200:
                    error_detail = response.text
                    try:
                        error_json = response.json()
                        if "error" in error_json:
                            error_detail = error_json["error"].get("message", error_detail)
                    except:
                        pass
                    self.signals.error.emit(f"API Error {response.status_code}: {error_detail}")
                    return

                for line in response.iter_lines():
                    if self.isInterruptionRequested():
                        break
                    if not line: 
                        continue
                        
                    line_str = line.decode('utf-8').strip()
                    
                    if not line_str.startswith("data: "):
                        continue
                        
                    clean_line = line_str[6:]
                    if clean_line == "[DONE]": 
                        break
                    
                    try:
                        chunk = json.loads(clean_line)
                        choices = chunk.get("choices", [])
                        if not choices:
                            continue
                            
                        delta = choices[0].get("delta", {})
                        
                        # 处理推理内容 (DeepSeek 常用)
                        if "reasoning_content" in delta and delta["reasoning_content"]:
                            self.signals.received_chunk.emit("reasoning", delta["reasoning_content"])
                        
                        # 处理普通内容
                        if "content" in delta and delta["content"]:
                            self.signals.received_chunk.emit("content", delta["content"])
                            
                    except json.JSONDecodeError:
                        continue
                    except Exception as e:
                        self.log.error(f"Error parsing chunk: {e}")
                        continue
                        
        except requests.exceptions.Timeout:
            self.signals.error.emit("请求超时，请检查网络连接或 API 状态")
        except requests.exceptions.ConnectionError:
            self.signals.error.emit("网络连接失败，请检查 API 地址是否正确")
        except Exception as e:
            self.log.error(f"ChatWorker error: {e}")
            self.signals.error.emit(f"发生未知错误: {str(e)}")
        
        self.signals.finished.emit()
