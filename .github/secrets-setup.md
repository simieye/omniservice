# GitHub Secrets 配置指南

本文档说明如何为 OmniService 项目配置 GitHub Secrets，用于 CI/CD 流水线。

## 配置步骤

### 1. 进入仓库设置

1. 打开 GitHub 仓库页面
2. 点击 **Settings** 标签
3. 左侧菜单选择 **Secrets and variables** → **Actions**

### 2. 添加 Secrets

点击 **New repository secret** 按钮，逐个添加以下 secrets：

---

## 必需 Secrets

### 腾讯云配置

| Secret Name | 说明 | 获取方式 |
|------------|------|---------|
| `TENCENTCLOUD_SECRET_ID` | 腾讯云 SecretId | [腾讯云控制台](https://console.cloud.tencent.com/cam/capi) |
| `TENCENTCLOUD_SECRET_KEY` | 腾讯云 SecretKey | [腾讯云控制台](https://console.cloud.tencent.com/cam/capi) |

**获取步骤：**
1. 登录 [腾讯云控制台](https://console.cloud.tencent.com/)
2. 进入 **访问管理** → **API 密钥管理**
3. 点击 **新建密钥**
4. 复制 SecretId 和 SecretKey

---

### 数据库配置

| Secret Name | 说明 | 示例值 |
|------------|------|-------|
| `DB_PASSWORD` | MySQL 数据库密码 | `YourSecurePassword123!` |
| `MYSQL_ROOT_PASSWORD` | MySQL root 密码 | `RootPassword456!` |

**建议：**
- 使用强密码（12位以上，包含大小写字母、数字、特殊字符）
- 生产环境和测试环境使用不同密码

---

### Redis 配置

| Secret Name | 说明 | 示例值 |
|------------|------|-------|
| `REDIS_PASSWORD` | Redis 密码 | `RedisPass789!` |

---

### 部署配置（可选）

如需自动部署到服务器，需要配置：

| Secret Name | 说明 | 示例值 |
|------------|------|-------|
| `DEPLOY_SSH_KEY` | SSH 私钥 | `-----BEGIN OPENSSH PRIVATE KEY-----...` |
| `DEPLOY_HOST` | 部署服务器地址 | `192.168.1.100` 或 `deploy.example.com` |
| `DEPLOY_USER` | 部署服务器用户名 | `ubuntu` |

**SSH 密钥生成：**
```bash
# 生成新的 SSH 密钥对
ssh-keygen -t ed25519 -C "github-actions@omniservice" -f deploy_key

# 查看私钥（添加到 GitHub Secrets）
cat deploy_key

# 查看公钥（添加到服务器 ~/.ssh/authorized_keys）
cat deploy_key.pub
```

---

## 可选 Secrets

### 监控告警

| Secret Name | 说明 | 获取方式 |
|------------|------|---------|
| `SENTRY_DSN` | Sentry 监控 DSN | [Sentry 控制台](https://sentry.io/) |

### 电商平台 API（如需自动测试）

| Secret Name | 说明 |
|------------|------|
| `TAOBAO_APP_KEY` | 淘宝开放平台 App Key |
| `TAOBAO_APP_SECRET` | 淘宝开放平台 App Secret |
| `JD_APP_KEY` | 京东开放平台 App Key |
| `JD_APP_SECRET` | 京东开放平台 App Secret |

---

## Secrets 清单（快速复制）

```
# 必需
TENCENTCLOUD_SECRET_ID
TENCENTCLOUD_SECRET_KEY
DB_PASSWORD
MYSQL_ROOT_PASSWORD
REDIS_PASSWORD

# 部署（可选）
DEPLOY_SSH_KEY
DEPLOY_HOST
DEPLOY_USER

# 监控（可选）
SENTRY_DSN

# 电商平台（可选）
TAOBAO_APP_KEY
TAOBAO_APP_SECRET
JD_APP_KEY
JD_APP_SECRET
```

---

## 验证配置

添加完 secrets 后，可以通过以下方式验证：

1. **查看 Secrets 列表**
   - 在 Settings → Secrets → Actions 页面
   - 确认所有 secrets 已添加

2. **触发测试工作流**
   ```bash
   # 本地推送一个测试提交
   git commit --allow-empty -m "test: verify CI/CD secrets"
   git push origin develop
   ```

3. **查看 Actions 运行结果**
   - 进入仓库 **Actions** 标签
   - 查看最新的 workflow run
   - 确认所有步骤成功

---

## 安全建议

1. **不要提交敏感信息到代码仓库**
   - 所有密码、密钥必须通过 GitHub Secrets 管理
   - `.env` 文件已添加到 `.gitignore`

2. **定期轮换密钥**
   - 建议每 3-6 个月更换一次密码
   - 腾讯云 SecretKey 可以在控制台重新生成

3. **使用最小权限原则**
   - 腾讯云子账号只授予必要的权限
   - 部署服务器使用专用用户，限制 sudo 权限

4. **启用分支保护**
   - Settings → Branches → Add rule
   - 保护 `main` 和 `develop` 分支
   - 要求 PR review 才能合并

---

## 故障排查

### Secret 未找到

**错误信息：**
```
Error: Input required and not supplied: password
```

**解决方法：**
1. 检查 secret 名称是否正确（区分大小写）
2. 确认 secret 已添加到 Repository secrets，不是 Environment secrets
3. 重新添加 secret

### 权限不足

**错误信息：**
```
Error: API rate limit exceeded
```

**解决方法：**
1. 检查 `GITHUB_TOKEN` 权限（通常自动提供）
2. 确认仓库有 Packages 写入权限
   - Settings → Actions → General → Workflow permissions
   - 勾选 "Read and write permissions"

---

## 相关文档

- [GitHub Secrets 官方文档](https://docs.github.com/en/actions/security-guides/encrypted-secrets)
- [腾讯云 API 密钥管理](https://console.cloud.tencent.com/cam/capi)
- [OmniService 部署指南](./DEPLOYMENT.md)
