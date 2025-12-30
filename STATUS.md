# 当前状态和下一步操作

## ✅ 已完成
- [x] Python 虚拟环境已创建
- [x] 所有依赖包已安装
- [x] 配置文件已创建 (.env, .env.example)
- [x] OpenSearch Docker 容器已创建

## ⚠️ 需要完成

### 1. 配置 OpenAI API 密钥（必需）

编辑 `.env` 文件：
```bash
nano .env
# 或使用其他编辑器
```

找到这一行：
```
OPENAI_API_KEY=your_openai_api_key_here
```

替换为你的实际 API 密钥：
```
OPENAI_API_KEY=sk-你的实际密钥
```

**如何获取 API 密钥：**
- 访问 https://platform.openai.com/api-keys
- 登录并创建新的 API 密钥
- 复制密钥并粘贴到 `.env` 文件中

### 2. 确保 OpenSearch 运行（必需）

检查 OpenSearch 状态：
```bash
docker ps | grep opensearch
```

如果容器没有运行，启动它：
```bash
./start_opensearch.sh
```

或者手动启动：
```bash
docker start mcp-pdf-opensearch
```

等待 30-60 秒后验证：
```bash
curl http://localhost:9200
```

应该看到 JSON 响应。

### 3. 准备 PDF 文档（必需）

准备一个 PDF 文件用于测试。可以是：
- 任何文本型 PDF 文档
- 建议：使用较小的文档先测试（< 50 页）

## 🚀 完成配置后的操作

### 步骤 1: 验证配置
```bash
source venv/bin/activate
python check_setup.py
```

所有检查应该显示 ✅

### 步骤 2: 初始化数据库
```bash
source venv/bin/activate
python init_database.py /path/to/your/document.pdf
```

例如：
```bash
python init_database.py ~/Downloads/sample.pdf
```

这个过程会：
1. 提取 PDF 文本
2. 分章节和分块
3. 生成 embeddings
4. 写入 OpenSearch

### 步骤 3: 开始使用

**选项 A: Web 界面（最简单）**
```bash
source venv/bin/activate
python web_ui.py
```
然后访问 http://localhost:8000

**选项 B: MCP 服务器（用于 Cursor/Claude）**
1. 编辑 MCP 配置文件（参考 `mcp_config_example.json`）
2. 在 Cursor/Claude Desktop 中添加配置
3. 重启应用
4. 使用 `ask_question` 工具

**选项 C: Python API**
```python
from qa_service import QAService

qa = QAService()
result = qa.answer_question("你的问题")
print(result["answer"])
```

## 🔍 故障排除

### OpenSearch 无法启动
```bash
# 查看日志
docker logs mcp-pdf-opensearch

# 重启容器
docker restart mcp-pdf-opensearch

# 如果还是不行，删除并重新创建
docker rm -f mcp-pdf-opensearch
./start_opensearch.sh
```

### API 密钥错误
- 确保密钥以 `sk-` 开头
- 检查密钥是否有效：访问 OpenAI 平台验证
- 确保 `.env` 文件中没有多余的空格或引号

### PDF 处理失败
- 确保 PDF 路径正确（使用绝对路径）
- 确保 PDF 是文本型（非扫描版）
- 检查文件权限

## 📞 需要帮助？

查看详细文档：
- `README.md` - 完整项目文档
- `QUICKSTART.md` - 快速开始指南
- `NEXT_STEPS.md` - 详细步骤说明

