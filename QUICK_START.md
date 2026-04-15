# 🚀 快速部署指南

## 推荐方案：Railway（5分钟获得网址）

### 第一步：准备代码（1分钟）

在项目目录下执行：

```bash
cd /Users/test/.qoderwork/workspace/mny1e0nhq2m00cw8/popup-generator

# 初始化Git仓库
git init

# 添加所有文件
git add .

# 提交
git commit -m "Initial commit"
```

### 第二步：创建GitHub仓库（2分钟）

1. 访问 https://github.com/new
2. 仓库名称：`popup-generator`
3. 选择 **Public**（免费）
4. 点击 **Create repository**
5. 复制下面的命令并执行：

```bash
# 替换 YOUR_USERNAME 为你的GitHub用户名
git remote add origin https://github.com/YOUR_USERNAME/popup-generator.git
git branch -M main
git push -u origin main
```

### 第三步：部署到Railway（2分钟）

1. 访问 https://railway.app
2. 点击 **"Login with GitHub"**
3. 点击 **"New Project"**
4. 选择 **"Deploy from GitHub repo"**
5. 选择你的 `popup-generator` 仓库
6. 点击 **"Deploy"**

✅ **完成！** Railway会自动分配一个网址，如：
```
https://popup-generator-production.up.railway.app
```

把这个网址分享给团队即可使用！

---

## 备选方案：Docker本地部署

如果你有服务器，可以用Docker部署：

```bash
cd /Users/test/.qoderwork/workspace/mny1e0nhq2m00cw8/popup-generator

# 启动服务
docker-compose up -d

# 访问 http://localhost:5000
```

---

## 常见问题

**Q: 部署失败怎么办？**
A: 检查 `railway.json` 文件是否存在，重新推送代码到GitHub。

**Q: 如何更新部署？**
A: 修改代码后执行：
```bash
git add .
git commit -m "Update"
git push
```
Railway会自动重新部署。

**Q: 如何绑定自己的域名？**
A: 在Railway控制台 → Settings → Domains → 添加自定义域名。

---

## 部署后验证

访问你的网址，应该能看到：
- ✅ 输入表单页面
- ✅ 填写主题和金额
- ✅ 点击生成，获得设计方案
- ✅ 下载PS脚本和说明文档

有问题随时问我！
