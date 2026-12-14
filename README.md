# 知问｜企业 RAG 知识库问答

一个可本地运行的企业知识库问答作品集项目：FastAPI + React，DeepSeek 生成回答，知识库权限隔离、文档引用和无依据拒答。

> 当前状态：作品集 MVP 开发版。样例制度均为虚构内容。不要导入真实机密资料；提问和检索片段会发送给 DeepSeek API。

## 功能

- 管理员与普通用户角色；管理员创建账号、知识库并授予访问权限。
- 多知识库隔离；普通用户默认无访问权，授权后仅检索指定知识库。
- 支持文本型 PDF、DOCX、Markdown、TXT；扫描 PDF OCR 暂不支持。
- 展示检索引用；无匹配证据时拒答；答案反馈和基础操作审计。
- DeepSeek API Key 仅由后端读取；本地 SQLite、原文件与索引数据放在 `data/`。
- MIT 许可证。

## 运行环境

- Windows 10/11，Python 3.11+，Node.js 20+；Docker 非必需。
- 首次运行需下载前后端依赖。问答不会在线等待下载 Embedding 模型：若模型已缓存在本机则启用语义检索；否则立即退回关键词检索。要启用语义检索，可提前将配置的模型下载到 Hugging Face 本地缓存。

## 启动（PowerShell）

1. 在仓库根目录复制配置模板：

   ```powershell
   Copy-Item .env.example .env
   ```

2. 编辑 `.env`，设置至少 12 位随机 `APP_SECRET`、`ADMIN_USERNAME`、`ADMIN_PASSWORD`。若需云端生成，填入 `DEEPSEEK_API_KEY`。不要把密钥发到聊天或提交到 Git。

3. 启动后端（新终端）：

   ```powershell
   cd backend
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```

4. 启动前端（另一终端）：

   ```powershell
   cd frontend
   npm install
   npm run dev
   ```

5. 打开终端显示的本地地址（默认 `http://127.0.0.1:5173`）。首次启动从 `.env` 读取管理员账号；首次初始化后修改变量不会重置已存账号。

## 架构与数据流

```text
浏览器 React → FastAPI 登录/授权 → 知识库过滤 → 文档切分/本地检索
                                      ↓                      ↓
                              SQLite 用户/元数据       引用片段 → DeepSeek API
                                      ↓                      ↓
                               本地文件目录             中文回答 + 来源
```

- 权限在检索前检查，回答由服务端调用 DeepSeek。
- Embedding 仅从本地缓存加载，避免首次提问因模型站点网络重试而卡住；无缓存时自动使用关键词检索。
- `data/` 默认保存 SQLite、上传文件与向量索引，已加入 `.gitignore`。
- 重置演示数据前先停止服务，再删除 `data/`；此操作会永久删除本地账号、资料和索引。

## 安全与费用

- DeepSeek 为云服务：问题和召回片段会发送给服务商；仅导入已获准外发的数据。
- API 用量可能收费，实际价格与免费额度请查看 DeepSeek 账号控制台/官方定价。
- API Key 置于后端 `.env`，禁止放进前端变量、截图、Issue 或提交历史。
- 当前版本为本地演示，不具备生产系统所需的高可用、企业 SSO、完整 CSRF/密码重置邮件流程和企业级文档隔离沙箱。
- 首次管理员密码必须在初始化前从 `.env` 配置；示例模板中的密码必须在首次启动前替换。首次初始化后修改变量不会重置已存账号。

## 评估样例

`docs/evaluation.json` 包含虚构问题和预期证据，可人工检查检索证据是否命中、引用是否正确、无答案是否拒答。不要把样例分数当作企业效果承诺；实际指标需在目标语料上测量。

## 已知限制 / 下一步

- MVP 的检索初版为本地词项匹配基线；文档中的 Embedding 配置是未来适配项，首版尚未执行向量检索。请勿把它描述成已完成混合向量检索。
- 当前安全会话策略适用于本地开发；部署前必须强制 HTTPS、Secure Cookie、CSRF 防护和更严格的限流。
- 本地环境未预装 Docker。只提供本地命令流程。
- 建议后续补充：本地向量 Embedding、词向量与关键词融合、用户授权管理 UI、密码修改、解析任务状态、部署加固。
