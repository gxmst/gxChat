# ChatBox Pro 开发指南

## 1. 项目架构

ChatBox Pro 采用模块化架构设计，将功能划分为多个独立的模块，便于维护和扩展。

### 1.1 核心模块

- **app/components/**：UI 组件，如消息气泡、聊天输入框等
- **app/dialogs/**：对话框，如设置对话框、反馈对话框等
- **app/utils/**：工具类，如配置管理、日志管理、会话管理等
- **app/workers/**：工作线程，如聊天工作线程、API 工作线程等

### 1.2 数据流

1. 用户输入 → 输入框组件 → 消息处理 → 数据库存储
2. AI 响应 → 工作线程 → 消息气泡组件 → UI 显示

## 2. 代码结构

### 2.1 主要文件

| 文件路径 | 功能描述 |
|---------|----------|
| `main.py` | 应用入口点 |
| `app/main_window.py` | 主窗口实现 |
| `app/utils/config.py` | 配置管理 |
| `app/utils/logger.py` | 日志管理 |
| `app/utils/session_manager.py` | 会话管理（数据库操作） |
| `app/workers/chat_worker.py` | AI 聊天工作线程 |
| `app/components/message_bubble.py` | 消息气泡组件 |
| `app/dialogs/settings_dialog.py` | 设置对话框 |
| `app/dialogs/feedback_dialog.py` | 反馈对话框 |

### 2.2 配置文件

- **config.json**：应用配置文件，存储 API 设置、主题设置等
- **sessions.db**：SQLite 数据库文件，存储会话和消息数据
- **logs/**：日志文件目录

## 3. 开发环境搭建

### 3.1 依赖安装

```bash
# 安装 PyQt6
pip install PySide6

# 安装其他依赖
pip install markdown
```

### 3.2 开发工具

- **IDE**：推荐使用 PyCharm 或 VS Code
- **Qt Designer**：用于设计 UI 界面（可选）
- **SQLite Browser**：用于查看和管理数据库（可选）

## 4. 扩展指南

### 4.1 添加新功能

1. **创建新组件**：在 `app/components/` 目录下创建新的组件类
2. **添加新工具**：在 `app/utils/` 目录下创建新的工具类
3. **添加新对话框**：在 `app/dialogs/` 目录下创建新的对话框类
4. **更新主窗口**：在 `app/main_window.py` 中集成新功能

### 4.2 自定义 AI 模型

1. 在 `app/workers/chat_worker.py` 中修改 `ChatWorker` 类
2. 适配不同 AI 模型的 API 格式
3. 在设置对话框中添加新的模型选项

### 4.3 主题定制

1. 在 `app/utils/config.py` 中修改主题定义
2. 添加新的颜色方案
3. 在设置对话框中添加新的主题选项

## 5. 数据库结构

### 5.1 会话表 (`sessions`)

| 字段名 | 数据类型 | 描述 |
|-------|---------|------|
| `id` | INTEGER | 会话 ID（主键） |
| `title` | TEXT | 会话标题 |
| `subtitle` | TEXT | 会话副标题 |
| `icon` | TEXT | 会话图标 |
| `created_at` | TEXT | 创建时间 |
| `updated_at` | TEXT | 更新时间 |
| `is_archived` | INTEGER | 是否归档（0: 未归档, 1: 已归档） |

### 5.2 消息表 (`messages`)

| 字段名 | 数据类型 | 描述 |
|-------|---------|------|
| `id` | INTEGER | 消息 ID（主键） |
| `session_id` | INTEGER | 会话 ID（外键） |
| `content` | TEXT | 消息内容 |
| `is_self` | INTEGER | 是否为用户消息（0: AI 消息, 1: 用户消息） |
| `created_at` | TEXT | 创建时间 |

## 6. 国际化

### 6.1 添加新语言

1. 在 `app/utils/config.py` 中的 `TRANSLATIONS` 字典中添加新的语言映射
2. 翻译所有 UI 文本
3. 在设置对话框中添加新的语言选项

### 6.2 文本提取

- UI 文本：在 `TRANSLATIONS` 字典中定义
- 错误消息：在代码中直接使用对应语言的文本

## 7. 测试指南

### 7.1 单元测试

- 为工具类和核心功能编写单元测试
- 使用 Python 的 `unittest` 或 `pytest` 框架

### 7.2 集成测试

- 测试完整的用户流程
- 验证组件间的交互

### 7.3 性能测试

- 测试大量消息的处理性能
- 测试会话管理的响应速度

## 8. 部署指南

### 8.1 打包为可执行文件

使用 PyInstaller 或 cx_Freeze 打包应用：

```bash
# 使用 PyInstaller
pip install pyinstaller
pyinstaller --onefile --windowed main.py
```

### 8.2 发布版本

1. 更新版本号和版本历史
2. 运行测试确保功能正常
3. 打包应用并发布

## 9. 代码规范

### 9.1 命名规范

- 类名：使用驼峰命名法（如 `MessageBubble`）
- 函数名：使用蛇形命名法（如 `send_message`）
- 变量名：使用蛇形命名法（如 `session_id`）
- 常量名：使用全大写蛇形命名法（如 `MAX_HISTORY_LENGTH`）

### 9.2 代码风格

- 缩进：使用 4 个空格
- 行宽：最大 100 字符
- 注释：为复杂逻辑添加注释
- 文档字符串：为类和函数添加文档字符串

## 10. 常见问题

### 10.1 开发中

**Q: 如何调试工作线程？**
A: 使用 `logger` 模块记录线程中的日志，在开发者控制台中查看。

**Q: 如何添加新的 UI 组件？**
A: 参考现有的组件实现，继承 `QWidget` 类并实现相应的功能。

### 10.2 性能优化

**Q: 如何优化大量消息的显示？**
A: 实现虚拟滚动，只加载可见区域的消息。

**Q: 如何减少内存使用？**
A: 限制历史消息数量，及时释放不再使用的资源。

## 11. 贡献指南

### 11.1 提交代码

1. Fork 仓库
2. 创建功能分支
3. 提交代码
4. 创建 Pull Request

### 11.2 代码审查

- 确保代码符合规范
- 确保功能正常工作
- 确保没有性能问题

### 11.3 发布流程

1. 测试通过
2. 更新版本号
3. 发布到 GitHub

## 12. 技术栈

- **GUI 框架**：PySide6（Qt for Python）
- **数据库**：SQLite
- **网络**：Server-Sent Events (SSE)
- **文本处理**：Markdown
- **并发**：QThread
- **打包**：PyInstaller（可选）

## 13. 未来计划

- [ ] 支持更多 AI 模型
- [ ] 添加云同步功能
- [ ] 实现插件系统
- [ ] 支持更多语言的国际化
- [ ] 优化移动端适配

---

## 14. 联系信息

如有任何问题或建议，欢迎联系我们：

- 邮件：dev@chatboxpro.com
- GitHub：https://github.com/chatboxpro/chatbox-pro
