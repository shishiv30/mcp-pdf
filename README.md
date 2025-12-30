# PDF 知识助手 - MCP 服务

一个基于 MCP (Model Context Protocol) 的 PDF 文档问答系统，支持将 PDF 文档转换为 AI 就绪的向量数据库，并提供自然语言问答功能。

## 功能特性

### 📄 PDF 处理流程
1. **PDF → Text**: 提取 PDF 文档中的文本内容
2. **分章节 + 分段 + Chunk**: 智能识别章节结构，将文本分割成适合嵌入的块
3. **生成 Embedding**: 使用 OpenAI 或 Anthropic 生成文本向量
4. **写入 OpenSearch**: 将向量和元数据存储到 OpenSearch 向量数据库

### 💬 问答功能
1. **问题 → Embedding**: 将用户问题转换为向量
2. **向量搜索 (Top-K)**: 在数据库中检索最相关的文档块
3. **构造 LLM Prompt**: 基于检索结果构建上下文提示
4. **模型输出**: 生成可控、可追溯的回答

### 🔌 MCP 集成
- 支持在 Claude / Cursor / IDE 中直接使用
- 提供 `ask_question` 工具进行文档问答
- 提供 `get_database_stats` 工具查看数据库统计

### 🌐 Web 界面
- 现代化的对话式界面
- 实时问答交互
- 显示答案来源和相似度分数

## 项目结构

```
mcp-pdf/
├── main.py                 # MCP 服务器主入口
├── init_database.py        # 数据库初始化脚本
├── pdf_processor.py        # PDF 处理模块
├── embedding_service.py    # Embedding 生成服务
├── opensearch_client.py    # OpenSearch 客户端
├── qa_service.py           # 问答服务
├── web_ui.py              # Web 界面服务器
├── config.py              # 配置文件
├── requirements.txt       # Python 依赖
├── .env.example          # 环境变量示例
├── templates/            # Web 界面模板
│   └── index.html
└── README.md            # 项目文档
```

## 安装步骤

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填写配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件，设置必要的配置：
- `OPENAI_API_KEY`: OpenAI API 密钥（用于 Embedding 和 LLM）
- `OPENSEARCH_HOST`: OpenSearch 服务器地址
- `PDF_PATH`: 要处理的 PDF 文件路径

### 3. 启动 OpenSearch

确保 OpenSearch 服务正在运行。可以使用 Docker 快速启动：

```bash
docker run -d -p 9200:9200 -p 9600:9600 \
  -e "discovery.type=single-node" \
  -e "plugins.security.disabled=true" \
  opensearchproject/opensearch:latest
```

### 4. 初始化数据库

运行初始化脚本，将 PDF 文档转换为向量数据库：

```bash
python init_database.py /path/to/your/document.pdf
```

或者使用环境变量中的 `PDF_PATH`：

```bash
python init_database.py
```

## 使用方法

### 方式一：MCP 服务器（推荐）

#### 在 Cursor/Claude Desktop 中配置

在 MCP 配置文件中添加：

```json
{
  "mcpServers": {
    "pdf-qa-assistant": {
      "command": "python",
      "args": ["/path/to/mcp-pdf/main.py"],
      "env": {
        "OPENAI_API_KEY": "your_key_here",
        "OPENSEARCH_HOST": "localhost",
        "OPENSEARCH_PORT": "9200"
      }
    }
  }
}
```

然后在 Cursor/Claude 中直接使用：
- `ask_question`: 提问关于文档的问题
- `get_database_stats`: 查看数据库统计信息

### 方式二：Web 界面

启动 Web 服务器：

```bash
python web_ui.py
```

然后在浏览器中访问 `http://localhost:8000`

### 方式三：Python API

```python
from qa_service import QAService

qa = QAService()
result = qa.answer_question("加州驾照手册中关于速度限制的规定是什么？")
print(result["answer"])
```

## 配置说明

### OpenSearch 配置
- `OPENSEARCH_HOST`: OpenSearch 服务器地址（默认: localhost）
- `OPENSEARCH_PORT`: 端口号（默认: 9200）
- `OPENSEARCH_INDEX_NAME`: 索引名称（默认: pdf_documents）

### Embedding 配置
- `EMBEDDING_MODEL`: Embedding 模型（默认: text-embedding-3-small）
- `EMBEDDING_PROVIDER`: 提供商（openai 或 anthropic）

### LLM 配置
- `LLM_MODEL`: LLM 模型（默认: gpt-4o-mini）
- `LLM_PROVIDER`: 提供商（openai 或 anthropic）
- `LLM_TEMPERATURE`: 温度参数（默认: 0.7）
- `LLM_MAX_TOKENS`: 最大 token 数（默认: 2000）

### 分块配置
- `CHUNK_SIZE`: 块大小（默认: 1000）
- `CHUNK_OVERLAP`: 块重叠（默认: 200）
- `TOP_K`: 检索的文档块数量（默认: 5）

## 技术栈

- **PDF 处理**: pdfplumber, pypdf2
- **文本分块**: langchain
- **Embedding**: OpenAI API / Anthropic API
- **向量数据库**: OpenSearch
- **LLM**: OpenAI GPT / Anthropic Claude
- **MCP 服务器**: mcp Python SDK
- **Web 界面**: FastAPI, Jinja2

## 工作流程

```
PDF 文档
  ↓
[PDF → Text] (pdf_processor.py)
  ↓
[分章节 + 分段 + Chunk] (pdf_processor.py)
  ↓
[生成 Embedding] (embedding_service.py)
  ↓
[写入 OpenSearch] (opensearch_client.py)
  ↓
AI 就绪的向量数据库

用户问题
  ↓
[问题 → Embedding] (embedding_service.py)
  ↓
[向量搜索 Top-K] (opensearch_client.py)
  ↓
[构造 LLM Prompt] (qa_service.py)
  ↓
[模型输出] (qa_service.py)
  ↓
可追溯的回答
```

## 示例

### 初始化数据库
```bash
python init_database.py california_drivers_manual.pdf
```

### 使用 MCP 工具
在 Cursor/Claude 中：
```
使用 ask_question 工具，问题："加州驾照手册中关于速度限制的规定是什么？"
```

### Web 界面
访问 `http://localhost:8000`，在对话框中输入问题即可。

## 注意事项

1. **OpenSearch 版本**: 确保使用支持 k-NN 搜索的 OpenSearch 版本
2. **API 密钥**: 需要有效的 OpenAI 或 Anthropic API 密钥
3. **PDF 质量**: PDF 质量影响文本提取效果，建议使用文本型 PDF
4. **内存使用**: 大文档可能需要较多内存，建议适当调整 `CHUNK_SIZE`

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

