import json
import os

# 主题配置
LIGHT_THEME = {
    "name": "light", "bg": "#F9F9F9", "sidebar": "#EBEBEB", "text": "#202124", "text_grey": "#5F6368",
    "input_bg": "#FFFFFF", "header_bg": "#FFFFFF", "border": "#DADCE0", "item_selected": "#E8F0FE",
    "item_hover": "#F1F3F4", "bubble_ai_bg": "#F2F2F2", "bubble_user_bg": "#D2E3FC",
    "bubble_text": "#202124", "avatar_ai": "#188038", "avatar_user": "#1A73E8"
}

DARK_THEME = {
    "name": "dark", "bg": "#1E1E1E", "sidebar": "#252526", "text": "#D4D4D4", "text_grey": "#858585",
    "input_bg": "#2D2D2D", "header_bg": "#1E1E1E", "border": "#3C3C3C", "item_selected": "#37373D",
    "item_hover": "#2A2D2E", "bubble_ai_bg": "#2D2D2D", "bubble_user_bg": "#1A4F8A",
    "bubble_text": "#D4D4D4", "avatar_ai": "#45A049", "avatar_user": "#0078D4"
}

# 翻译配置
TRANSLATIONS = {
    "zh": {
        "window_title": "ChatBox Pro Edition",
        "ai_assistant": "AI 助手", "python_group": "Python 学习小组", "design_team": "设计团队", "archive": "存档会话",
        "theme": "主题切换", "send": "发送", "settings": "系统设置", "app_settings": "应用配置",
        "lang": "语言设置:", "appearance": "界面外观:", "font_size": "文字大小:", "startup": "启动页:",
        "proxy": "网络代理:", "save": "确认保存", "placeholder": "输入消息... (Enter 发送, Shift+Enter 换行)",
        "ai_typing": "AI 正在思考中...", "my_account": "超级会员账号", "search_hint": "搜索聊天记录...",
        "no_results": "无结果", "api_host": "API 地址:", "api_key": "API 密钥:", "model": "选择模型:",
        "test_conn": "测试连接", "refresh_models": "刷新模型", "testing": "正在测试...",
        "fetching": "正在获取...", "model_updated": "模型列表已更新"
    },
    "en": {
        "window_title": "ChatBox Pro Edition",
        "ai_assistant": "AI Assistant", "python_group": "Python Group", "design_team": "Design Team", "archive": "Archive",
        "theme": "Toggle Theme", "send": "Send", "settings": "Settings", "app_settings": "Configuration",
        "lang": "Language:", "appearance": "Appearance:", "font_size": "Font Size:", "startup": "Startup:",
        "proxy": "Proxy:", "save": "Save", "placeholder": "Type here... (Enter to send)",
        "ai_typing": "AI is typing...", "my_account": "Pro Account", "search_hint": "Search chat history...",
        "no_results": "No results", "api_host": "API Host:", "api_key": "API Key:", "model": "Model:",
        "test_conn": "Test Connection", "refresh_models": "Refresh", "testing": "Testing...",
        "fetching": "Fetching...", "model_updated": "Model list updated"
    }
}

class ConfigManager:
    def __init__(self, filename="config.json"):
        self.filename = filename
        self.defaults = {
            "api_url": "https://api.openai.com/v1", 
            "api_key": "", 
            "model": "gpt-3.5-turbo", 
            "font_size": 10, 
            "lang": "zh", 
            "theme": "dark"
        }
        self.config = self.load()
    
    def load(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding='utf-8') as f:
                    return {**self.defaults, **json.load(f)}
            except Exception as e:
                print(f"Error loading config: {e}")
                return self.defaults
        return self.defaults
    
    def save(self):
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def get(self, key, default=None):
        if default is None:
            return self.config.get(key, self.defaults.get(key))
        return self.config.get(key, default)
    
    def set(self, key, value):
        self.config[key] = value
