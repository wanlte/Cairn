# 阿里云更新、备份与重新部署速查

本文用于在已有阿里云部署上更新 Cairn。适用前提：

- 服务器代码目录：`/root/cairn`
- 生产 Compose 文件：`docker-compose.prod.yml`
- 生产环境变量文件：`.env.production`
- 数据库容器服务名：`postgres`
- 数据库用户名 / 数据库名：`cairn` / `cairn`
- 服务器用户示例：`root`，如实际不同请自行替换

> 原则：先本地 push，再服务器 pull；部署前先备份数据库；不要删目录重新 clone，也不要执行 `docker compose down -v`。

---

## 1. 本地推送代码

在本地 PowerShell 执行：

```powershell
cd f:/work/Cairn

git -c http.version=HTTP/1.1 push origin master
```

说明：

- `HTTP/1.1` 用于规避 GitHub 偶发的 `Empty reply from server` 或超时问题。
- 如果服务器没有权限拉取，先确认本地已经 push 成功。

---

## 2. 服务器拉取代码

SSH 到服务器：

```bash
ssh root@<服务器IP>
cd /root/cairn
```

拉取最新代码：

```bash
git -c http.version=HTTP/1.1 pull --ff-only origin master
git log --oneline -3
```

看到最新提交号，说明代码已更新。

如果 GitHub 仍然偶发失败，可以重试：

```bash
git -c http.version=HTTP/1.1 pull --ff-only origin master
```

---

## 3. 部署前备份数据库

在服务器执行：

```bash
mkdir -p backups

docker compose -f docker-compose.prod.yml --env-file .env.production \
  exec -T postgres pg_dump -U cairn -d cairn \
  | gzip > backups/cairn-pre-$(date +%F-%H%M).sql.gz
```

查看备份文件：

```bash
ls -lh backups
```

备份文件名示例：

```text
cairn-pre-2026-11-30-223500.sql.gz
```

---

## 4. 重新部署

在服务器执行：

```bash
bash scripts/deploy.sh
```

该脚本会完成：

- 构建 `api` 镜像
- 构建 `web` 镜像
- 启动生产服务
- 等待健康检查
- 执行数据库迁移 `alembic upgrade head`

---

## 5. 验证部署结果

健康检查：

```bash
curl http://127.0.0.1/api/v1/health
```

正常返回：

```json
{"status":"ok"}
```

查看容器状态：

```bash
docker compose -f docker-compose.prod.yml --env-file .env.production ps
```

浏览器访问：

```text
http://<服务器IP>/
```

如果页面还是旧样式，强制刷新：

```text
Ctrl + F5
```

---

## 6. 拉取备份到本地

在本地 PowerShell 执行：

```powershell
scp root@<服务器IP>:/root/cairn/backups/cairn-backup-xxxx.sql.gz .
```

如果要拉取刚才生成的部署前备份：

```powershell
scp root@<服务器IP>:/root/cairn/backups/cairn-pre-日期-时间.sql.gz .
```

示例：

```powershell
scp root@<服务器IP>:/root/cairn/backups/cairn-pre-2026-11-30-223500.sql.gz .
```

---

## 7. 常见问题

### 7.1 GitHub 拉取超时

优先使用：

```bash
git -c http.version=HTTP/1.1 pull --ff-only origin master
```

如果仍然失败，可以先稍后重试，或确认服务器网络可访问 GitHub。

---

### 7.2 页面显示旧内容

可能原因：

- 前端镜像还没重建
- 浏览器缓存未刷新
- `scripts/deploy.sh` 没有执行成功

处理：

```bash
bash scripts/deploy.sh
```

然后浏览器执行 `Ctrl + F5`。

---

### 7.3 `health ok` 但页面没数据

原因可能是数据库迁移没有执行，或数据库连接配置不对。

可手动检查迁移版本：

```bash
docker compose -f docker-compose.prod.yml --env-file .env.production \
  exec -T api python -m alembic current
```

手动执行迁移：

```bash
docker compose -f docker-compose.prod.yml --env-file .env.production \
  exec -T api python -m alembic upgrade head
```

---

## 8. 禁止操作

不要删除目录后重新 clone：

```bash
rm -rf /root/cairn
git clone ...
```

因为可能丢失：

```text
.env.production
certs/
certbot-www/
backups/
```

不要执行：

```bash
docker compose down -v
```

因为可能删除 PostgreSQL 数据库卷，导致历史数据丢失。

---

## 9. 数据说明

历史对话、画像、报告等数据不需要手动从服务器拉取。

正常流程是：

1. 浏览器登录线上 Cairn
2. 前端通过 API 自动读取数据库数据
3. 只有做离线分析或灾备时，才需要下载 `backups/` 里的数据库备份文件

---

## 10. 一键顺序版

如果已经确认本地 push 成功，可以在服务器上按顺序执行：

```bash
ssh root@<服务器IP>

cd /root/cairn

git -c http.version=HTTP/1.1 pull --ff-only origin master

mkdir -p backups

docker compose -f docker-compose.prod.yml --env-file .env.production \
  exec -T postgres pg_dump -U cairn -d cairn \
  | gzip > backups/cairn-pre-$(date +%F-%H%M).sql.gz

bash scripts/deploy.sh

curl http://127.0.0.1/api/v1/health

docker compose -f docker-compose.prod.yml --env-file .env.production ps
```
