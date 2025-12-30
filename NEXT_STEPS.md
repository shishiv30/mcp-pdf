# 下一步操作指南

## ✅ 已完成
- [x] 安装所有 Python 依赖
- [x] 创建虚拟环境
- [x] 创建配置文件模板

## 📝 需要完成的配置

### 1. 配置 API 密钥

编辑 `.env` 文件，添加你的 OpenAI API 密钥：

```bash
# 使用你喜欢的编辑器
nano .env
# 或
code .env
# 或
vim .env
```

找到这一行并替换为你的实际 API 密钥：
```
OPENAI_API_KEY=your_openai_api_key_here
```

改为：
```
OPENAI_API_KEY=sk-你的实际密钥
```

### 2. 启动 OpenSearch

#### 方法一：使用提供的脚本（推荐）

```bash
# 确保 Docker Desktop 已启动
./start_opensearch.sh
```

#### 方法二：手动启动

```bash
docker run -d \
  --name mcp-pdf-opensearch \
  -p 9200:9200 \
  -p 9600:9600 \
  -e "discovery.type=single-node" \
  -e "plugins.security.disabled=true" \
  opensearchproject/opensearch:latest
```

等待 30-60 秒后，验证是否启动成功：
```bash
curl http://localhost:9200
```

### 3. 验证配置

运行检查脚本：
```bash
source venv/bin/activate
python check_setup.py
```

应该看到所有检查都通过 ✅

## 🚀 开始使用

### 初始化数据库（处理 PDF）

```bash
source venv/bin/activate
python init_database.py /path/to/your/document.pdf
```

例如：
```bash
python init_database.py ~/Downloads/california_drivers_manual.pdf
```

### 启动 Web 界面

```bash
source venv/bin/activate
python web_ui.py
```

然后在浏览器访问：http://localhost:8000

### 使用 MCP 服务器

1. 编辑 MCP 配置文件（参考 `mcp_config_example.json`）
2. 在 Cursor/Claude Desktop 中配置
3. 重启应用
4. 使用 `ask_question` 工具提问

## 🔧 常用命令

### OpenSearch 管理
```bash
# 启动
./start_opensearch.sh

# 停止
docker stop mcp-pdf-opensearch

# 查看日志
docker logs mcp-pdf-opensearch

# 删除容器（重新开始）
docker rm -f mcp-pdf-opensearch
```

### 测试服务
```bash
# 测试 OpenSearch 连接
python -c "from opensearch_client import OpenSearchClient; print(OpenSearchClient().get_index_stats())"

# 测试问答服务
python test_services.py
```

## ❓ 遇到问题？

1. **Docker 无法启动**：确保 Docker Desktop 已安装并运行
2. **API 密钥错误**：检查 `.env` 文件中的密钥是否正确
3. **OpenSearch 连接失败**：确保 OpenSearch 容器正在运行（`docker ps`）
4. **PDF 处理失败**：确保 PDF 文件路径正确，且是文本型 PDF

## 📚 更多信息

查看 `README.md` 了解详细文档
查看 `QUICKSTART.md` 了解快速开始指南

