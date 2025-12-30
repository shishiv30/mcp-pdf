# GitHub 仓库设置指南

## 方法一：使用 GitHub CLI（推荐）

如果你已安装 GitHub CLI：

```bash
# 创建 GitHub 仓库并推送
gh repo create mcp-pdf --public --source=. --remote=origin --push

# 或者创建私有仓库
gh repo create mcp-pdf --private --source=. --remote=origin --push
```

## 方法二：手动创建（网页）

### 步骤 1: 在 GitHub 创建仓库

1. 访问 https://github.com/new
2. 填写仓库信息：
   - Repository name: `mcp-pdf` (或你喜欢的名字)
   - Description: `MCP PDF Q&A Service - AI-ready document knowledge base with RAG`
   - 选择 Public 或 Private
   - **不要**勾选 "Initialize this repository with a README"（我们已经有了）
3. 点击 "Create repository"

### 步骤 2: 连接本地仓库并推送

GitHub 会显示命令，但这里是完整的步骤：

```bash
# 添加远程仓库（替换 YOUR_USERNAME 为你的 GitHub 用户名）
git remote add origin https://github.com/YOUR_USERNAME/mcp-pdf.git

# 或者使用 SSH（如果你配置了 SSH 密钥）
git remote add origin git@github.com:YOUR_USERNAME/mcp-pdf.git

# 推送代码到 GitHub
git branch -M main
git push -u origin main
```

## 方法三：使用 GitHub Desktop

1. 打开 GitHub Desktop
2. File → Add Local Repository
3. 选择项目目录
4. Publish repository
5. 填写仓库信息并发布

## 推送后

推送成功后，你的仓库地址将是：
```
https://github.com/YOUR_USERNAME/mcp-pdf
```

## 注意事项

- ✅ `.env` 文件已在 `.gitignore` 中，不会被推送
- ✅ `venv/` 目录不会被推送
- ⚠️ `data.pdf` (8.3MB) 已包含在仓库中
  - 如果文件太大，可以考虑使用 Git LFS
  - 或者从仓库中移除，让用户自己提供 PDF

## 后续操作

推送后，你可以：

1. 在 GitHub 上添加仓库描述和标签
2. 创建 Issues 和 Projects
3. 设置 GitHub Actions 进行 CI/CD
4. 添加 LICENSE 文件（如果需要）

