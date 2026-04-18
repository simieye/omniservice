#!/bin/bash

# OmniService 部署脚本
# 用法: ./deploy.sh [environment] [version]
# 示例: ./deploy.sh production v1.0.0

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 默认配置
ENVIRONMENT=${1:-staging}
VERSION=${2:-latest}
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
DEPLOY_DIR="$PROJECT_DIR/deploy"

# 打印信息
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查依赖
check_dependencies() {
    log_info "检查依赖..."
    
    if ! command -v docker &> /dev/null; then
        log_error "Docker 未安装"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose 未安装"
        exit 1
    fi
    
    log_info "依赖检查通过"
}

# 加载环境变量
load_env() {
    local env_file="$DEPLOY_DIR/.env.$ENVIRONMENT"
    
    if [ -f "$env_file" ]; then
        log_info "加载环境变量: $env_file"
        export $(grep -v '^#' "$env_file" | xargs)
    else
        log_warn "环境文件不存在: $env_file"
        log_warn "使用默认配置"
    fi
}

# 创建必要的目录
setup_directories() {
    log_info "创建必要的目录..."
    
    mkdir -p "$DEPLOY_DIR/logs"
    mkdir -p "$DEPLOY_DIR/data"
    mkdir -p "$DEPLOY_DIR/ssl"
    
    log_info "目录创建完成"
}

# 拉取最新镜像
pull_images() {
    log_info "拉取镜像版本: $VERSION"
    
    cd "$DEPLOY_DIR"
    
    if [ "$VERSION" != "latest" ]; then
        export IMAGE_TAG=$VERSION
    fi
    
    docker-compose -f docker-compose.prod.yml pull
}

# 启动服务
start_services() {
    log_info "启动服务..."
    
    cd "$DEPLOY_DIR"
    
    # 停止旧服务
    docker-compose -f docker-compose.prod.yml down --remove-orphans
    
    # 启动新服务
    docker-compose -f docker-compose.prod.yml up -d
    
    log_info "服务启动完成"
}

# 等待服务就绪
wait_for_ready() {
    log_info "等待服务就绪..."
    
    local max_attempts=30
    local attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        if curl -sf http://localhost:8080/health > /dev/null 2>&1; then
            log_info "服务已就绪!"
            return 0
        fi
        
        log_info "等待中... ($attempt/$max_attempts)"
        sleep 2
        attempt=$((attempt + 1))
    done
    
    log_error "服务启动超时"
    return 1
}

# 显示状态
show_status() {
    log_info "服务状态:"
    echo ""
    cd "$DEPLOY_DIR"
    docker-compose -f docker-compose.prod.yml ps
    echo ""
    log_info "访问地址:"
    echo "  - API: http://localhost:8080"
    echo "  - 健康检查: http://localhost:8080/health"
}

# 回滚到上一个版本
rollback() {
    log_warn "执行回滚..."
    
    cd "$DEPLOY_DIR"
    docker-compose -f docker-compose.prod.yml down
    docker-compose -f docker-compose.prod.yml up -d
    
    log_info "回滚完成"
}

# 显示帮助
show_help() {
    cat << EOF
OmniService 部署脚本

用法:
    ./deploy.sh [environment] [version]

参数:
    environment    部署环境 (staging|production), 默认: staging
    version        镜像版本, 默认: latest

命令:
    ./deploy.sh staging              # 部署到测试环境
    ./deploy.sh production v1.0.0    # 部署到生产环境 v1.0.0
    ./deploy.sh rollback             # 回滚到上一个版本

环境变量:
    部署前请确保 deploy/.env.[environment] 文件已配置
EOF
}

# 主函数
main() {
    echo "========================================"
    echo "  OmniService 部署脚本"
    echo "  环境: $ENVIRONMENT"
    echo "  版本: $VERSION"
    echo "========================================"
    echo ""
    
    # 处理特殊命令
    case "$ENVIRONMENT" in
        help|--help|-h)
            show_help
            exit 0
            ;;
        rollback)
            rollback
            exit 0
            ;;
    esac
    
    # 执行部署流程
    check_dependencies
    load_env
    setup_directories
    pull_images
    start_services
    wait_for_ready
    show_status
    
    echo ""
    log_info "部署完成!"
}

# 执行主函数
main "$@"
