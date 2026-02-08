# ChatBox Pro

![ChatBox Pro Preview](assets/gxChat.png)

一款基于 PySide6 构建的、专为极客打造的现代化 AI 桌面客户端。支持流式对话、Markdown 渲染、代码高亮与多模态交互。

## ✨ 核心特性 (Features)

*   🎨 **极致 UI**：内置深色/浅色主题引擎，采用磨砂质感设计，支持平滑滚轮插值滚动与丝滑的消息入场淡入动画。
*   🚀 **坦克式流式引擎**：独创的“双流解析技术”，完美兼容 Gemini/DeepSeek 等复杂推理模型的 `reasoning_content`，流式传输永不截断。
*   📝 **富文本体验**：深度优化的 Markdown 渲染器，完美支持 LaTeX 公式与 ASCII 艺术对齐。代码块自带可视化头部工具栏，支持一键精准复制，彻底消除渲染间隙。
*   🛠️ **极客调试**：内置开发者控制台 (Debug Console)，网络请求透明化，支持 Payload 实时抓包与多级别日志导出。
*   🖼️ **多模态交互**：原生支持图片附件识别，自动 Base64 编码传输，让 AI 拥有视觉。

## 📸 预览 (Screenshots)

*(此处预留项目截图位置)*

## 🛠️ 技术栈 (Tech Stack)

*   **GUI**: PySide6 (Qt for Python 6.x)
*   **Network**: Requests (Iter_lines + Manual Buffer)
*   **Rendering**: Markdown + Custom CSS Injection + Table-based Seamless Stitching
*   **Database**: SQLite3 (Session & Message Persistence)

## 🚀 快速开始 (Getting Started)

```bash
# 克隆仓库
git clone https://github.com/your-repo/chatbox-pro.git
cd chatbox-pro

# 安装依赖
pip install -r requirements.txt

# 运行程序
python main.py
```

## 📦 打包指南

使用 `PyInstaller` 可以轻松将项目打包为单文件执行程序：

```bash
# 打包为单文件 (Windows)
pyinstaller --noconsole --onefile --add-data "resources;resources" --add-data "mainwindow.ui;." main.py
```

---
*ChatBox Pro - 简洁而不简单，为效率而生。*
