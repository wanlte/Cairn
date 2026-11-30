# Cairn

面向个人的 AI 对话复盘与成长档案系统。

你可以把聊天记录、分享链接、文件和临时想法直接交给 Cairn。它会先理解你的意图：普通聊天就正常回答；想复盘时再走证据整理、复盘、画像和审核；想记录和修正自己时，直接更新成长画像。结果不只是一篇报告，还包括可追溯的证据、长期画像、变化曲线、下一步行动和可离线打开的 HTML 卡片。

## 目录

- [当前能力](#当前能力)
- [技术栈](#技术栈)
- [快速开始](#快速开始)
- [日常使用](#日常使用)
- [测试与检查](#测试与检查)
- [生产部署与更新](#生产部署与更新)
- [常见问题](#常见问题)
- [项目结构](#项目结构)
- [文档索引](#文档索引)
- [数据与隐私](#数据与隐私)
- [许可证](#许可证)

## 当前能力

### 对话工作区

- 纯文字输入直接走轻量流式聊天链路，不需要先上传文件。
- 自动判断意图：普通聊天、自我介绍、链接阅读、复盘请求、画像修改、行动清单等。
- 无附件时逐字流式输出，异常或断连时保留已生成内容。
- 有附件时走完整证据分析链路：整理师、复盘师、画像师、问答教练、审核员协作。
- 支持多文件拖拽上传、链接安全抓取、临时密钥和已保存凭证。
- 助手回复中的 HTML 产物会自动识别为可预览、可下载的成品卡片；聊天区只显示自然摘要。
- 每条助手气泡底部显示步骤、耗时、调用次数、token 和成本，不再用独立过程面板。
- 历史对话保存在左侧栏，支持继续追问、置顶、单条归档/恢复、整理模式批量归档，以及删除。

### 画像与报告

- 画像包含身份背景、认知风格、注意力轨迹、高频陷阱、成长信号五组维度。
- 支持增量快照、证据引用、用户修正继承、画像比较与 Markdown 导出。
- 新增暖色卡片风画像 HTML：应用内预览，支持 `?period=` 指定周期，`?demo=1` 查看模板，可下载单文件离线 HTML。
- 复盘报告采用五段式结构，带证据约束、UNVERIFIED 标记、行动项与逐条反馈。
- 报告支持可视化互动视图，章节切换不依赖脆弱的锚点导航，应用内与离线 HTML 表现一致。

### 数据页

数据页不再是功能入口堆叠，而是围绕四个问题组织：

1. 我现在有什么数据？
2. 数据够不够用？
3. 最近发生了什么变化？
4. 我下一步该做什么？

原有的能力退居幕后，收在「更多工具」里，包括：

- 多源导入
- 记录够不够
- 补一条“如果当时……”
- 最近发生了什么
- 我是不是在说“应该说的话”
- 我的想法怎么变了
- 人和主题的关系
- 接下来做什么

其中「表达提醒」保留关键词检测，但展示的是命中原话、为什么被标记，以及可操作的反思引导，不再展示“痕迹强度”和内部记录编号。

### 实验室与平台能力

- 情景模拟、决策代理、每日一问、双人授权分析。
- API key 与 scope、授权同意、双人关系授权、审计日志。
- 账号设置中可以创建、确认、授权和撤销双人关系；实验室页只选择已授权关系，不再让用户填写内部 `pair_id`。
- 双人分析会校验双方授权方向，关系状态和响应字段也已与平台接口对齐。

### 评测

- `/api/v1/metrics` 提供系统、AI 质量、成本、用户行为、价值、安全六维指标。
- 前端保留评测路由，但不再放在主导航中，可从用户菜单的高级入口进入。
- 仓库内只保留合成标签，用于验证评测管线；真实语料、人工标注、运行结果和真实评测脚本不提交。

### 近期变更

- `98b88b6`：表达提醒改为原话、原因和反思引导；复盘章节切换不再白屏；方向与提示词面板加遮罩；历史列表重做为两行卡片。
- `15126d1`：聊天 HTML 成品卡片与气泡统计；数据页四问结果化；账号设置中的授权关系管理；双人授权校验修复。

## 技术栈

| 层 | 技术 |
|---|---|
| 后端 | Python 3.11+, FastAPI, SQLAlchemy asyncio, Alembic, Redis, LangGraph, LangChain |
| 数据库 | PostgreSQL 16 + pgvector，BM25 与 RRF 混合检索 |
| 前端 | Vue 3, TypeScript, Vite 5, Tailwind CSS 3, vue-router, lucide-vue-next, vue-echarts |
| 部署 | Docker Compose, Nginx, uvicorn |

模型调用统一经 `ModelGateway.complete()`，保留能力矩阵、降级链、限流熔断和计量。

## 快速开始

前置：Python 3.11+、uv、Docker Desktop、Node.js 20+、Git。

### 1. 准备环境

```powershell
cd f:/work/Cairn
copy .env.example .env
uv sync
docker compose up -d
.venv/Scripts/python.exe -m alembic upgrade head
```

macOS / Linux 把 `.venv/Scripts/python.exe` 换成 `.venv/bin/python`。

> Windows 上 `uv run pytest` / `uv run uvicorn` 可能触发 `uv trampoline failed to canonicalize script path`。这是 uv console-script launcher 的问题，不影响项目；统一使用 `.venv/Scripts/python.exe -m ...` 即可。

### 2. 启动后端

```powershell
cd f:/work/Cairn
.venv/Scripts/python.exe -m uvicorn apps.api.main:create_app --factory --reload --host 127.0.0.1 --port 8000
```

### 3. 启动前端

```powershell
cd f:/work/Cairn/apps/web
npm install
npm run dev
```

### 4. 打开应用

- 前端：http://127.0.0.1:5173
- API 文档：http://127.0.0.1:8000/docs
- 健康检查：http://127.0.0.1:8000/api/v1/health

启动顺序很重要：先启动 Docker 基础设施，再启动后端。后端 `/health` 不查数据库，所以数据库没起来时，`health` 仍可能返回 ok，但页面数据请求会失败。

真实模型调用前，在 `.env` 里配置至少一个 `*_API_KEY`，或在对话页的凭证入口使用已保存凭证或临时密钥。不要提交 `.env`。

## 日常使用

直接说你想做的事即可：

```text
本周复盘一下
帮我整理这段聊天，看看我在纠结什么
记住我在做 AI 产品
把老师那条画像删掉
生成一个两分钟版汇报
我和她这段关系能不能做双人分析
```

系统会自动判断意图：

- 普通聊天：直接流式回答。
- 明确复盘：走整理师、复盘师、画像师、问答教练、审核员链路，结果需要确认后保存。
- 修改画像：即时更新，并标记为用户修正，后续生成不会覆盖。
- 加附件：文件作为可追问记忆摄入，不会每轮重复提交。
- 贴链接：后端安全抓取正文，拒绝私网地址，限制大小和超时；抓不到会提示粘贴正文。

方向与提示词都是可选的弱提示，不设也能聊。选中方向后再点一次会取消。

## 测试与检查

后端完整测试：

```powershell
cd f:/work/Cairn
.venv/Scripts/python.exe -m pytest -q
```

前端类型检查与生产构建：

```powershell
cd f:/work/Cairn/apps/web
npm run typecheck
npm run build
```

浏览器验证时重点看：

- 助手气泡是否只显示自然摘要，HTML 产物能否打开和下载。
- 气泡底部统计是否按消息保留。
- 数据页首屏是否只显示四问结果卡。
- 报告详情里切换章节是否正常，没有白屏。
- 方向与提示词面板是否有遮罩，背景是否清晰分离。
- 历史列表是否两行显示，状态是否不折行。

## 生产部署与更新

完整部署手册见 [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)。配套文件：

```text
Dockerfile
docker-compose.prod.yml
apps/web/Dockerfile
apps/web/nginx.conf
.env.production.example
scripts/deploy.sh
```

首次部署按手册执行。日常更新按下面流程：

```bash
cd /root/cairn

git status -sb
git pull --ff-only origin master

mkdir -p backups
docker compose -f docker-compose.prod.yml --env-file .env.production \
  exec -T postgres pg_dump -U cairn -d cairn \
  | gzip > backups/cairn-pre-$(date +%F-%H%M).sql.gz

bash scripts/deploy.sh
```

验证：

```bash
C="docker compose -f docker-compose.prod.yml --env-file .env.production"

$C ps
curl http://127.0.0.1/api/v1/health
curl http://127.0.0.1/
```

健康接口应返回：

```json
{"status":"ok"}
```

如果 GitHub HTTPS 超时，可先尝试 HTTP/1.1：

```bash
git -c http.version=HTTP/1.1 pull --ff-only origin master
```

如果服务器仍然连不上 GitHub，就不反复重试。可以在本地打包提交，再上传到服务器合并：

```powershell
cd f:/work/Cairn
git bundle create cairn-update.bundle HEAD
git bundle verify cairn-update.bundle
scp .\cairn-update.bundle root@<服务器IP>:~/cairn-update.bundle
```

服务器：

```bash
cd /root/cairn
git fetch ~/cairn-update.bundle HEAD
git merge --ff-only FETCH_HEAD
git log --oneline -3
```

更新后浏览器强制刷新 `Ctrl + F5`。

不要执行 `docker compose down -v`，那会删除数据库卷 `pgdata`。

## 常见问题

### 后端 health 返回 ok，但页面没数据

大概率是 PostgreSQL 没启动。`health` 不查库，不能证明数据库可用。检查：

```powershell
docker compose ps
```

确认 `postgres` 是 healthy。生产环境用：

```bash
docker compose -f docker-compose.prod.yml --env-file .env.production ps
```

### 本地 5432 端口冲突

当前开发 `docker-compose.yml` 把 PostgreSQL 容器 5432 映射到宿主 5433。若宿主 5432 空闲，可改回 `5432:5432`，并同步更新 `.env` 的 `DATABASE_URL`。

### Windows `uv run` 报错

使用虚拟环境 Python 直接执行：

```powershell
.venv/Scripts/python.exe -m pytest -q
.venv/Scripts/python.exe -m uvicorn apps.api.main:create_app --factory --reload
```

不要用 `uv run pytest` / `uv run uvicorn`。

### 页面还是旧样式

生产部署后浏览器可能命中缓存。强制刷新：

```text
Ctrl + F5
```

同时确认服务器 `git log --oneline -3` 是否已经看到最新提交。

### 2 核 2G 服务器构建失败

构建阶段的 npm / vite 内存峰值较高。先加 swap，再执行 `bash scripts/deploy.sh`。详见 `docs/DEPLOYMENT.md`。

## 项目结构

```text
Cairn/
├── apps/
│   ├── api/                    # FastAPI 后端、服务层、数据库模型与迁移
│   └── web/                    # Vue 3 前端、页面、组件、报告渲染器
├── docs/                       # 架构、部署、采集、评测、发布检查清单
├── eval/                       # 评测入口与合成标签；真实数据在本地忽略
├── scripts/                    # 部署与运维脚本
├── tests/                      # 后端测试
├── docker-compose.yml          # 本地开发基础设施
├── docker-compose.prod.yml     # 生产编排
├── Dockerfile                  # 后端生产镜像
├── pyproject.toml              # Python 依赖与 pytest 配置
└── README.md
```

## 文档索引

- [架构说明](docs/ARCHITECTURE.md)
- [生产部署手册](docs/DEPLOYMENT.md)
- [采集说明](docs/COLLECTION.md)
- [评测说明](docs/EVALUATION.md)
- [评测标签指南](docs/EVAL_LABELING_GUIDE.md)
- [真实评测报告](docs/EVAL_REPORT.md)
- [发布检查清单](docs/RELEASE_CHECKLIST.md)

## 数据与隐私

- `.env`、`.env.production`、模型密钥和凭证不得提交。
- `eval/` 下的真实语料、人工标注、运行结果和真实评测脚本均不提交仓库；只保留合成标签用于管线验证。
- 临时密钥单次使用，不落库、不回显。
- 授权关系按双方确认与双方授权校验，前端不暴露内部关系编号。
- 删除对话时可选择是否保留由该记录得出的画像结论；不保留时会废弃相关 claim。

## 许可证

MIT，见 [LICENSE](LICENSE)。
