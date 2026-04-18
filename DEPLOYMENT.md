# OmniService 部署指南

## 目录

- [快速开始](#快速开始)
- [环境要求](#环境要求)
- [本地开发](#本地开发)
- [Docker 部署](#docker-部署)
- [生产环境部署](#生产环境部署)
- [CI/CD 配置](#cicd-配置)
- [版本发布](#版本发布)
- [故障排查](#故障排查)

## 快速开始

```bash
# 克隆项目
git clone <repository-url>
cd omniservice

# 配置环境
cp .env.example .env
# 编辑 .env 填入配置

# 启动服务
docker-compose up -d

# 验证
curl http://localhost:8080/health
```

## 环境要求

### 开发环境

- Python 3.11+
- Node.js 16+ (playwright-cli)
- MySQL 8.0+
- Redis 7+

### 生产环境

- Docker 20.10+
- Docker Compose 2.0+
- 4GB+ 内存
- 20GB+ 磁盘空间

## 本地开发

### 1. 安装依赖

```bash
# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装 Python 依赖
pip install -r requirements.txt

# 安装 playwright-cli
npm install -g @playwright/cli
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 填入你的配置
```

### 3. 启动依赖服务

```bash
# 使用 docker-compose 启动 MySQL 和 Redis
docker-compose up -d mysql redis
```

### 4. 运行服务

```bash
# API 模式
python3 main.py --mode api

# CLI 模式
python3 main.py --mode cli
```

## Docker 部署

### 开发环境

```bash
# 构建并启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f omniservice

# 停止服务
docker-compose down

# 重建镜像
docker-compose up -d --build
```

### 生产环境

```bash
cd deploy

# 1. 配置环境变量
cp .env.example .env.production
vim .env.production  # 填入实际配置

# 2. 使用部署脚本
../scripts/deploy.sh production

# 或手动部署
docker-compose -f docker-compose.prod.yml up -d
```

## 生产环境部署

### 部署架构

```
┌─────────────────────────────────────────┐
│              Nginx (80/443)             │
│         反向代理 + 负载均衡              │
└─────────────────────────────────────────┘
                   │
┌─────────────────────────────────────────┐
│           OmniService (8080)            │
│         FastAPI + AI 客服逻辑            │
└─────────────────────────────────────────┘
                   │
    ┌──────────────┼──────────────┐
    ▼              ▼              ▼
┌────────┐   ┌────────┐   ┌────────────┐
│ MySQL  │   │ Redis  │   │ 外部 API   │
│ (3306) │   │ (6379) │   │ CloudQ etc │
└────────┘   └────────┘   └────────────┘
```

### 部署步骤

1. **准备服务器**

```bash
# 安装 Docker
curl -fsSL https://get.docker.com | sh

# 安装 Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

2. **配置 SSL 证书** (可选)

```bash
# 将证书放入 deploy/ssl/
cp your-cert.pem deploy/ssl/cert.pem
cp your-key.pem deploy/ssl/key.pem
```

3. **配置环境变量**

```bash
cd deploy

# 创建生产环境配置
cat > .env.production << EOF
APP_ENV=production
DB_PASSWORD=your_secure_password
REDIS_PASSWORD=your_redis_password
TENCENTCLOUD_SECRET_ID=your_secret_id
TENCENTCLOUD_SECRET_KEY=your_secret_key
EOF
```

4. **执行部署**

```bash
# 使用部署脚本
../scripts/deploy.sh production

# 或手动部署
docker-compose -f docker-compose.prod.yml up -d
```

5. **验证部署**

```bash
# 检查服务状态
docker-compose -f docker-compose.prod.yml ps

# 测试健康检查
curl http://localhost:8080/health

# 查看日志
docker-compose -f docker-compose.prod.yml logs -f omniservice
```

## CI/CD 配置

### GitHub Actions

项目已配置 `.github/workflows/ci.yml`，包含：

- **代码检查**: flake8, black, isort
- **单元测试**: pytest with coverage
- **镜像构建**: Docker 镜像自动构建
- **自动部署**: staging/production 环境

### 配置 Secrets

在 GitHub 仓库 Settings → Secrets 中添加：

```
TENCENTCLOUD_SECRET_ID
TENCENTCLOUD_SECRET_KEY
DB_PASSWORD
REDIS_PASSWORD
DEPLOY_SSH_KEY  # 用于部署到服务器
```

### 工作流触发

```
push to develop  →  部署到 Staging
push tag v*      →  部署到 Production
```

## 版本发布

### 发布流程

```bash
# 1. 创建新版本
./scripts/release.sh 1.0.0 "新增功能描述"

# 2. CI 自动构建并推送到 GitHub Container Registry

# 3. 部署到测试环境
./scripts/deploy.sh staging 1.0.0

# 4. 验证测试

# 5. 部署到生产环境
./scripts/deploy.sh production 1.0.0
```

### 版本号规范

遵循 [语义化版本](https://semver.org/lang/zh-CN/)：

- `MAJOR`: 不兼容的 API 修改
- `MINOR`: 向下兼容的功能新增
- `PATCH`: 向下兼容的问题修复

### 回滚

```bash
# 快速回滚到上一个版本
./scripts/deploy.sh rollback

# 或指定版本回滚
./scripts/deploy.sh production 0.9.0
```

## 故障排查

### 服务无法启动

```bash
# 检查日志
docker-compose logs omniservice

# 检查端口占用
netstat -tlnp | grep 8080

# 检查环境变量
docker-compose config
```

### 数据库连接失败

```bash
# 检查 MySQL 状态
docker-compose ps mysql

# 进入 MySQL 容器
docker-compose exec mysql mysql -u root -p

# 检查连接配置
cat deploy/.env.production | grep DB_
```

### 性能问题

```bash
# 查看资源使用
docker stats

# 查看慢查询日志
docker-compose exec mysql tail -f /var/log/mysql/slow.log

# Redis 监控
docker-compose exec redis redis-cli monitor
```

### 日志收集

```bash
# 查看所有服务日志
docker-compose logs -f

# 查看特定服务
docker-compose logs -f omniservice

# 导出日志
docker-compose logs omniservice > omniservice.log
```

## 安全建议

1. **修改默认密码**: 所有服务的默认密码必须修改
2. **启用防火墙**: 仅开放 80/443 端口
3. **定期更新**: 及时更新基础镜像和依赖
4. **备份数据**: 定期备份 MySQL 数据
5. **监控告警**: 配置 Sentry 或其他监控工具

## 相关文档

- [API 文档](http://localhost:8080/docs) - 启动后访问
- [技术方案](./多渠道AI客服系统技术方案_v1.0.md)
- [CHANGELOG](./CHANGELOG.md)
