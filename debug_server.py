import requests
import json
import sys

# === 这里填你的配置 ===
API_URL = "http://23.95.196.10:7861/v1/chat/completions"
API_KEY = "980916" # 如果没有就留空或随便填
MODEL = "gemini-3-flash-preview-low"
# =====================

print(f"正在连接 {API_URL} ...")

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}",
    "Accept": "text/event-stream"  # 关键：告诉服务器我们要流式
}

data = {
    "model": MODEL,
    "messages": [{"role": "user", "content": "你好，测试一下123"}],
    "stream": True,
    "max_tokens": 100
}

try:
    with requests.post(API_URL, headers=headers, json=data, stream=True, timeout=30) as response:
        print(f"状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        print("-" * 20 + " 开始接收原始数据 " + "-" * 20)
        
        if response.status_code != 200:
            print(response.text)
            sys.exit()

        for line in response.iter_lines():
            if line:
                # 打印原始二进制数据
                print(f"[RAW]: {line}") 
                try:
                    # 尝试解码
                    decoded = line.decode('utf-8')
                    print(f"[STR]: {decoded}")
                except:
                    pass
except Exception as e:
    print(f"发生错误: {e}")
