# 快速开始指南

## 1. 环境准备

### 安装 Python 依赖
```bash
./setup.sh
# 或手动执行
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 API 密钥和配置
```

### 启动 OpenSearch
使用 Docker 快速启动：
```bash
docker run -d -p 9200:9200 -p 9600:9600 \
  -e "discovery.type=single-node" \
  -e "plugins.security.disabled=true" \
  opensearchproject/opensearch:latest
```

验证 OpenSearch 是否运行：
```bash
curl http://localhost:9200
```

## 2. 初始化数据库

将 PDF 文档转换为向量数据库：

```bash
python init_database.py /path/to/your/document.pdf
```

例如，处理加州驾照手册：
```bash
python init_database.py california_drivers_manual.pdf
```

等待处理完成，你会看到：
- ✅ 创建的 chunks 数量
- ✅ 生成的 embeddings 数量
- ✅ 索引的文档数量

## 3. 使用方式

### 方式一：Web 界面（最简单）

```bash
python web_ui.py
```

然后在浏览器访问：http://localhost:8000

### 方式二：MCP 服务器（用于 Cursor/Claude）

#### 在 Cursor 中配置

1. 找到 Cursor 的 MCP 配置文件（通常在 `~/.cursor/mcp.json` 或项目设置中）
2. 参考 `mcp_config_example.json` 添加配置
3. 重启 Cursor
4. 在 Cursor 中直接使用 `ask_question` 工具提问

#### 在 Claude Desktop 中配置

1. 找到 Claude Desktop 配置文件（macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`）
2. 添加 MCP 服务器配置（参考 `mcp_config_example.json`）
3. 重启 Claude Desktop
4. 在对话中使用 MCP 工具

### 方式三：Python API

```python
from qa_service import QAService

qa = QAService()
result = qa.answer_question("你的问题")
print(result["answer"])
print(result["sources"])
```

## 4. 测试

### 测试数据库初始化
```bash
python -c "from opensearch_client import OpenSearchClient; client = OpenSearchClient(); print(client.get_index_stats())"
```

### 测试问答功能
```bash
python -c "from qa_service import QAService; qa = QAService(); print(qa.answer_question('你的问题'))"
```

## 5. 常见问题

### Q: OpenSearch 连接失败
A: 确保 OpenSearch 正在运行，检查 `OPENSEARCH_HOST` 和 `OPENSEARCH_PORT` 配置

### Q: Embedding 生成失败
A: 检查 `OPENAI_API_KEY` 是否正确设置，确保有足够的 API 额度

### Q: PDF 处理失败
A: 确保 PDF 文件路径正确，且是文本型 PDF（非扫描版）

### Q: MCP 服务器无法启动
A: 检查 Python 路径和依赖是否正确安装，查看错误日志

## 6. 下一步

- 调整 `CHUNK_SIZE` 和 `CHUNK_OVERLAP` 参数优化分块效果
- 尝试不同的 LLM 模型（如 `gpt-4` 或 `claude-3-opus`）
- 使用多个 PDF 文档，扩展知识库
- 自定义 Prompt 模板，优化回答质量

