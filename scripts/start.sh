#!/bin/bash
# OmniService 启动脚本

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 项目目录
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo -e "${GREEN}================================${NC}"
echo -e "${GREEN}  OmniService 多渠道 AI 客服系统${NC}"
echo -e "${GREEN}================================${NC}"
echo ""

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}错误: 未找到 Python3${NC}"
    exit 1
fi

echo -e "${GREEN}✓${NC} Python 版本: $(python3 --version)"

# 检查虚拟环境
if [ ! -d "$PROJECT_DIR/venv" ]; then
    echo -e "${YELLOW}创建虚拟环境...${NC}"
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
echo -e "${YELLOW}安装依赖...${NC}"
pip install -q -r requirements.txt

# 创建日志目录
mkdir -p logs

# 检查环境变量
echo ""
echo -e "${YELLOW}检查环境变量...${NC}"

if [ -z "$TENCENTCLOUD_SECRET_ID" ]; then
    echo -e "${YELLOW}警告: 未设置 TENCENTCLOUD_SECRET_ID${NC}"
fi

if [ -z "$TENCENTCLOUD_SECRET_KEY" ]; then
    echo -e "${YELLOW}警告: 未设置 TENCENTCLOUD_SECRET_KEY${NC}"
fi

echo ""
echo -e "${GREEN}启动选项:${NC}"
echo "  1. API 模式 (HTTP 服务)"
echo "  2. CLI 模式 (命令行交互)"
echo ""

read -p "请选择 [1/2]: " choice

case $choice in
    1)
        echo ""
        echo -e "${GREEN}启动 API 模式...${NC}"
        echo -e "服务地址: http://localhost:8080"
        echo -e "API 文档: http://localhost:8080/docs"
        echo ""
        python3 main.py --mode api
        ;;
    2)
        echo ""
        echo -e "${GREEN}启动 CLI 模式...${NC}"
        echo ""
        python3 main.py --mode cli
        ;;
    *)
        echo -e "${RED}无效选择${NC}"
        exit 1
        ;;
esac
