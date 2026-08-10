# FinanceYY

只读展示 Finance 研究目录中的 Markdown 文档。服务在每次请求时重新扫描白名单目录，因此修改或新增文档后刷新浏览器即可生效。

## 本地运行

需要 Node.js 22 或更高版本。

```powershell
cd web
npm install
npm start
```

默认访问地址：<http://127.0.0.1:3001>

可用环境变量：

| 变量 | 默认值 | 说明 |
|---|---|---|
| `FINANCE_CONTENT_ROOT` | `web/` 的父目录 | Finance 内容目录的绝对路径 |
| `HOST` | `127.0.0.1` | 监听地址 |
| `PORT` | `3001` | 监听端口 |

健康检查：`GET /healthz`

## 展示范围

- Finance 根目录下的 Markdown。
- 名称以 `US.`、`HK.`、`SH.` 或 `SZ.` 开头的公司目录中：`README.md`、`01_` 至 `10_` 文档和 `notes/` 下的 Markdown。
- `templates/` 下的所有 Markdown。

其他目录和非 Markdown 文件不会由网站提供。

## Linux 部署

以下示例把应用放在 `/opt/financeyy`，把包含研究文档的 Finance 目录放在 `/srv/finance`。

1. 安装 Node.js 22 LTS，并创建无登录权限的运行用户：

   ```bash
   sudo useradd --system --home /opt/financeyy --shell /usr/sbin/nologin financeyy
   ```

2. 部署代码、安装生产依赖并设置只读权限：

   ```bash
   sudo mkdir -p /opt/financeyy /srv/finance
   sudo chown -R financeyy:financeyy /opt/financeyy /srv/finance
   cd /opt/financeyy/web
   sudo -u financeyy npm ci --omit=dev
   ```

3. 安装环境变量和 systemd 服务：

   ```bash
   sudo cp deploy/financeyy.env.example /etc/financeyy.env
   sudo cp deploy/financeyy.service /etc/systemd/system/financeyy.service
   sudo systemctl daemon-reload
   sudo systemctl enable --now financeyy
   curl http://127.0.0.1:3001/healthz
   ```

4. 把 `deploy/nginx.conf.example` 复制到 Nginx 站点配置，替换域名，检查并重载：

   ```bash
   sudo nginx -t
   sudo systemctl reload nginx
   ```

5. 使用 Certbot 或现有证书方案为公开域名启用 HTTPS。

更新 Markdown 后只需刷新页面。更新应用代码或依赖后执行 `npm ci --omit=dev` 并运行 `sudo systemctl restart financeyy`。

## 验证

```bash
npm test
npx playwright install chromium
npm run test:e2e
```
