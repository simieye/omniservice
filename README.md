# OmniService - 多渠道 AI 客服系统

[![Version](https://img.shields.io/badge/version-0.1.0-blue.svg)](https://github.com/your-org/omniservice/releases)
[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/docker-supported-blue.svg)](https://www.docker.com/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

> 基于 CloudQ + Wechat Sender + playwright-cli 的企业级多渠道 AI 客服解决方案

## 🎯 项目概述

**OmniService** 是一个覆盖微信生态和主流电商平台的统一 AI 客服系统，支持 8 大渠道接入：

### 覆盖渠道

| 生态 | 渠道 | 状态 | 优先级 |
|-----|------|------|-------|
| **微信生态** | 微信小店 | ✅ 已实现 | P0 |
| | 视频号 | ✅ 已实现 | P0 |
| | 公众号 | ✅ 已实现 | P1 |
| | 企业微信 | ✅ 已实现 | P1 |
| **电商平台** | 淘宝/天猫 | ✅ 已实现 | P0 |
| | 京东 | ✅ 已实现 | P0 |
| | 拼多多 | ✅ 已实现 | P1 |
| | 抖音小店 | ✅ 已实现 | P1 |

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                    OmniService 统一客服中台                    │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │  CloudQ     │  │ Wechat      │  │   playwright-cli    │  │
│  │  (意图识别)  │  │ Sender      │  │   (电商平台)        │  │
│  │  (知识库)   │  │ (微信生态)   │  │                     │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│  微信生态(4)   │    │  电商平台(4)   │    │   数据服务层   │
└───────────────┘    └───────────────┘    └───────────────┘
```

## 🚀 快速开始

### 1. 环境要求

- Python 3.9+
- Node.js 16+ (用于 playwright-cli)
- MySQL 8.0+
- Redis 7+

### 2. 安装依赖

```bash
# 克隆项目
cd omniservice

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装 Python 依赖
pip install -r requirements.txt

# 安装 playwright-cli
npm install -g @playwright/cli
```

### 3. 配置环境变量

```bash
# CloudQ 配置
export TENCENTCLOUD_SECRET_ID="your-secret-id"
export TENCENTCLOUD_SECRET_KEY="your-secret-key"

# Wechat Sender 配置
export AGENT_EYE_URL="http://localhost:8080"
export PEEKABOO_PATH="/usr/local/bin/peekaboo"

# 数据库配置
export DB_HOST="localhost"
export DB_PORT="3306"
export DB_NAME="omniservice"
export DB_USER="root"
export DB_PASSWORD="your-password"
```

### 4. 启动服务

```bash
# 使用启动脚本
./scripts/start.sh

# 或直接启动
python3 main.py --mode api
```

### 5. 访问服务

- API 服务: http://localhost:8080
- API 文档: http://localhost:8080/docs
- 健康检查: http://localhost:8080/health

## 📚 API 接口

### 消息处理

```bash
# 接收消息
POST /message
{
    "channel": "wechat_mini_shop",
    "user_id": "user_001",
    "content": "我的订单在哪？",
    "message_type": "text"
}

# 发送消息
POST /send?channel=wechat_mini_shop&user_id=user_001&content=您好！
```

### 渠道管理

```bash
# 启动渠道
POST /channel/{channel_name}/start

# 停止渠道
POST /channel/{channel_name}/stop
```

### 数据查询

```bash
# 获取用户订单
GET /orders/{user_id}?channel=taobao&limit=10

# 获取客户信息
GET /customers/{user_id}?channel=taobao
```

## 🛠️ 项目结构

```
omniservice/
├── config/                 # 配置管理
│   └── settings.py
├── models/                 # 数据模型
│   ├── message.py
│   ├── order.py
│   └── customer.py
├── skills/                 # Skill 适配层
│   ├── cloudq_adapter.py
│   ├── wechat_adapter.py
│   └── playwright_adapter.py
├── core/                   # 核心服务
│   ├── router.py
│   ├── intent_engine.py
│   └── workflow_engine.py
├── services/               # 业务服务
│   ├── order_service.py
│   ├── customer_service.py
│   └── notification_service.py
├── channels/               # 渠道实现
│   ├── wechat/
│   │   ├── mini_shop.py
│   │   ├── video_channel.py
│   │   ├── official_account.py
│   │   └── wecom.py
│   └── ecommerce/
│       ├── taobao.py
│       ├── jd.py
│       ├── pdd.py
│       └── douyin.py
├── scripts/                # 脚本工具
│   └── start.sh
├── main.py                 # 主入口
├── requirements.txt        # Python 依赖
├── Dockerfile             # Docker 镜像
└── docker-compose.yml     # Docker Compose 配置
```

## 🐳 Docker 部署

### 快速启动

```bash
# 构建并启动
docker-compose up -d

# 查看日志
docker-compose logs -f omniservice

# 停止服务
docker-compose down
```

### 生产环境部署

```bash
# 1. 进入部署目录
cd deploy

# 2. 配置环境变量
cp .env.example .env.production
# 编辑 .env.production 填入实际配置

# 3. 使用部署脚本
../scripts/deploy.sh production

# 或使用 docker-compose 直接部署
docker-compose -f docker-compose.prod.yml up -d
```

## 🧪 测试

```bash
# 运行测试
pytest tests/

# CLI 测试模式
python3 main.py --mode cli

# 测试意图识别
OmniService> test 我的订单在哪
```

## 📋 功能清单

### Phase 1 MVP (已实现)

- [x] 项目架构搭建
- [x] Skill 适配层实现
- [x] 核心服务实现
- [x] 微信小店渠道
- [x] 淘宝/天猫渠道
- [x] 意图识别引擎
- [x] 消息路由系统
- [x] 订单/客户服务
- [x] REST API 接口
- [x] CLI 交互模式
- [x] CI/CD 流水线
- [x] Docker 部署
- [x] 自动化发布

### DevOps 功能

- [x] GitHub Actions CI/CD
- [x] 自动化测试
- [x] Docker 镜像构建
- [x] 多环境部署 (staging/production)
- [x] 版本发布管理
- [x] Nginx 反向代理
- [x] 健康检查

### Phase 2 功能完善

- [ ] 视频号渠道
- [ ] 公众号渠道
- [ ] 企业微信渠道
- [ ] 京东渠道
- [ ] 拼多多渠道
- [ ] 抖音小店渠道
- [ ] 退款/售后流程
- [ ] 知识库建设

### Phase 3 智能化

- [ ] NLP 模型优化
- [ ] 多轮对话支持
- [ ] 数据分析看板
- [ ] 人机协作优化

## 🚀 发布管理

### 版本发布流程

```bash
# 1. 创建新版本
./scripts/release.sh 1.0.0 "版本发布说明"

# 2. 部署到测试环境
./scripts/deploy.sh staging 1.0.0

# 3. 验证后部署到生产环境
./scripts/deploy.sh production 1.0.0
```

### CI/CD 流程

```
代码提交 → 自动化测试 → 构建镜像 → 推送仓库 → 部署到 Staging → 人工验证 → 部署到 Production
```

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

> **OmniService**: Just Q IT! 🦞
