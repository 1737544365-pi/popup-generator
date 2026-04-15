# 🚀 部署指南

智能弹窗生成器支持多种部署方式，让团队通过网址访问。

## 方案对比

| 方案 | 难度 | 成本 | 适合场景 |
|------|------|------|----------|
| **Railway** | ⭐ 最简单 | 免费额度 | 快速上线，团队使用 |
| **Vercel** | ⭐ 简单 | 免费 | 前端为主，轻量使用 |
| **阿里云/腾讯云** | ⭐⭐ 中等 | 按量付费 | 企业级，需要备案 |
| **Docker自托管** | ⭐⭐⭐ 复杂 | 服务器成本 | 数据敏感，内网部署 |

---

## 方案一：Railway（推荐 ⭐）

**最简单，5分钟上线，有免费额度**

### 步骤

1. **Fork本项目到GitHub**
   - 访问 https://github.com/new
   - 创建新仓库，上传代码

2. **登录Railway**
   - 访问 https://railway.app
   - 用GitHub账号登录

3. **一键部署**
   - 点击 "New Project"
   - 选择 "Deploy from GitHub repo"
   - 选择你的仓库
   - 自动检测 `railway.json` 配置并部署

4. **获取网址**
   - 部署完成后，Railway会自动分配域名
   - 如: `https://popup-generator.up.railway.app`
   - 把网址分享给团队即可使用

### 自定义域名（可选）

1. 在Railway控制台点击 "Settings"
2. 选择 "Domains" → "Custom Domain"
3. 输入你的域名（如 `popup.yourcompany.com`）
4. 按提示添加DNS记录

---

## 方案二：Vercel（免费）

**适合轻量使用，全球CDN加速**

### 步骤

1. **准备代码**
   ```bash
   # 确保代码已推送到GitHub
   git init
   git add .
   git commit -m "Initial commit"
   git push origin main
   ```

2. **登录Vercel**
   - 访问 https://vercel.com
   - 用GitHub账号登录

3. **导入项目**
   - 点击 "Add New Project"
   - 导入GitHub仓库
   - Vercel自动识别 `vercel.json` 配置

4. **部署完成**
   - 自动分配 `.vercel.app` 域名
   - 如: `https://popup-generator.vercel.app`

---

## 方案三：阿里云/腾讯云（企业级）

**适合国内企业，需要备案**

### 步骤

1. **购买云服务器**
   - 推荐: 阿里云ECS 或 腾讯云CVM
   - 配置: 2核4G，CentOS 8/Ubuntu 22.04
   - 带宽: 3-5Mbps

2. **连接服务器**
   ```bash
   ssh root@your-server-ip
   ```

3. **安装Docker**
   ```bash
   # CentOS
   yum install -y docker
   systemctl start docker
   systemctl enable docker
   
   # Ubuntu
   apt update
   apt install -y docker.io docker-compose
   systemctl start docker
   systemctl enable docker
   ```

4. **上传代码**
   ```bash
   # 本地执行
   scp -r popup-generator root@your-server-ip:/opt/
   ```

5. **启动服务**
   ```bash
   cd /opt/popup-generator
   docker-compose up -d
   ```

6. **配置域名**
   - 购买域名并备案（国内服务器必须备案）
   - 添加A记录指向服务器IP
   - 修改 `nginx.conf` 中的 `server_name`

7. **配置HTTPS（推荐）**
   ```bash
   # 使用Certbot申请免费SSL证书
   docker run -it --rm \
     -v /opt/popup-generator/ssl:/etc/letsencrypt \
     certbot/certbot certonly --standalone \
     -d popup.yourcompany.com
   ```

---

## 方案四：Docker自托管

**适合内网部署或数据敏感场景**

### 本地运行

```bash
cd popup-generator

# 构建镜像
docker build -t popup-generator .

# 运行容器
docker run -d \
  -p 5000:5000 \
  -v $(pwd)/output:/app/output \
  --name popup-gen \
  popup-generator

# 访问 http://localhost:5000
```

### 使用Docker Compose（推荐）

```bash
cd popup-generator

# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down

# 带Nginx启动（生产环境）
docker-compose --profile with-nginx up -d
```

---

## 🔧 环境变量配置

创建 `.env` 文件配置环境变量：

```bash
# 生产环境
FLASK_ENV=production
SECRET_KEY=your-random-secret-key-here

# 可选：配置外部存储
# AWS_S3_BUCKET=your-bucket
# AWS_ACCESS_KEY=your-key
# AWS_SECRET_KEY=your-secret
```

---

## 📊 监控与维护

### 查看日志

```bash
# Docker方式
docker logs -f popup-gen

# Docker Compose
docker-compose logs -f

# 查看最后100行
docker logs --tail 100 popup-gen
```

### 更新部署

```bash
# 拉取最新代码
git pull

# 重新构建并启动
docker-compose down
docker-compose up -d --build
```

### 备份数据

```bash
# 备份输出文件
tar -czvf backup-$(date +%Y%m%d).tar.gz output/

# 定期备份（添加到crontab）
0 2 * * * cd /opt/popup-generator && tar -czvf backups/backup-$(date +\%Y\%m\%d).tar.gz output/
```

---

## 🌐 域名配置示例

### 子域名方式

```
popup.yourcompany.com  →  你的服务器IP
```

### 路径方式

```
www.yourcompany.com/tools/popup  →  你的服务器IP
```

Nginx配置：
```nginx
location /tools/popup {
    proxy_pass http://localhost:5000;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
}
```

---

## 💡 推荐方案

| 场景 | 推荐方案 | 预计时间 |
|------|----------|----------|
| 快速试用 | Railway | 5分钟 |
| 团队日常使用 | Railway + 自定义域名 | 15分钟 |
| 企业正式使用 | 阿里云/腾讯云 + 备案 | 1-3天 |
| 内网部署 | Docker自托管 | 30分钟 |

---

## 🆘 常见问题

**Q: 部署后访问不了？**
A: 检查防火墙是否开放端口，云服务器需要在安全组中开放5000端口。

**Q: 生成的文件在哪里？**
A: 在 `output/` 目录下，Docker部署时挂载了卷，文件会持久化保存。

**Q: 如何更新设计规则？**
A: 修改 `config/design_rules.json`，然后重启服务即可。

**Q: 支持多人同时使用吗？**
A: 支持，使用Gunicorn多进程处理并发请求。

---

## 📞 需要帮助？

1. 查看日志定位问题
2. 检查环境变量配置
3. 确认端口未被占用
4. 参考各平台的官方文档
