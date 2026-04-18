#!/bin/bash

# OmniService 版本发布脚本
# 用法: ./release.sh [version] [release_notes]
# 示例: ./release.sh 1.0.0 "初始版本发布"

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 配置
VERSION=$1
RELEASE_NOTES=${2:-"Release $VERSION"}
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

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

log_step() {
    echo -e "${BLUE}[STEP]${NC} $1"
}

# 检查版本号格式
check_version_format() {
    if [[ ! $VERSION =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
        log_error "版本号格式错误，应为 x.y.z (如 1.0.0)"
        exit 1
    fi
}

# 检查工作区是否干净
check_git_status() {
    log_step "检查 Git 状态..."
    
    if [ -n "$(git status --porcelain)" ]; then
        log_error "工作区有未提交的更改，请先提交或暂存"
        git status
        exit 1
    fi
    
    log_info "工作区干净"
}

# 更新版本号
update_version() {
    log_step "更新版本号..."
    
    # 更新 __init__.py 中的版本
    if [ -f "$PROJECT_DIR/__init__.py" ]; then
        sed -i.bak "s/__version__ = .*/__version__ = \"$VERSION\"/" "$PROJECT_DIR/__init__.py"
        rm -f "$PROJECT_DIR/__init__.py.bak"
        log_info "已更新 __init__.py"
    fi
    
    # 更新 README.md 中的版本徽章
    if [ -f "$PROJECT_DIR/README.md" ]; then
        sed -i.bak "s/version-[0-9]\+\.[0-9]\+\.[0-9]\+/version-$VERSION/" "$PROJECT_DIR/README.md"
        rm -f "$PROJECT_DIR/README.md.bak"
        log_info "已更新 README.md"
    fi
}

# 生成 changelog
generate_changelog() {
    log_step "生成 Changelog..."
    
    local changelog_file="$PROJECT_DIR/CHANGELOG.md"
    local date_str=$(date +%Y-%m-%d)
    
    # 获取上一个 tag 到现在的提交
    local last_tag=$(git describe --tags --abbrev=0 2>/dev/null || echo "")
    local commits
    
    if [ -n "$last_tag" ]; then
        commits=$(git log "$last_tag"..HEAD --pretty=format:"- %s" --no-merges)
    else
        commits=$(git log --pretty=format:"- %s" --no-merges -20)
    fi
    
    # 创建新的 changelog 内容
    local new_entry="## [$VERSION] - $date_str

$RELEASE_NOTES

### 变更内容
$commits

"
    
    # 插入到 CHANGELOG.md 开头
    if [ -f "$changelog_file" ]; then
        local temp_file=$(mktemp)
        echo "$new_entry" > "$temp_file"
        cat "$changelog_file" >> "$temp_file"
        mv "$temp_file" "$changelog_file"
    else
        echo -e "# Changelog\n\n$new_entry" > "$changelog_file"
    fi
    
    log_info "已更新 CHANGELOG.md"
}

# 提交更改
commit_changes() {
    log_step "提交版本更新..."
    
    git add -A
    git commit -m "chore(release): prepare for v$VERSION

$RELEASE_NOTES"
    
    log_info "已提交更改"
}

# 创建标签
create_tag() {
    log_step "创建 Git 标签..."
    
    git tag -a "v$VERSION" -m "Release v$VERSION

$RELEASE_NOTES"
    
    log_info "已创建标签: v$VERSION"
}

# 推送到远程
push_to_remote() {
    log_step "推送到远程仓库..."
    
    local current_branch=$(git branch --show-current)
    
    log_warn "准备推送到远程分支: $current_branch"
    read -p "确认推送? (y/N): " confirm
    
    if [[ $confirm =~ ^[Yy]$ ]]; then
        git push origin "$current_branch"
        git push origin "v$VERSION"
        log_info "已推送到远程"
    else
        log_warn "推送已取消"
        log_info "你可以稍后手动推送:"
        echo "  git push origin $current_branch"
        echo "  git push origin v$VERSION"
    fi
}

# 显示发布信息
show_release_info() {
    echo ""
    echo "========================================"
    log_info "版本 v$VERSION 发布准备完成!"
    echo "========================================"
    echo ""
    echo "发布信息:"
    echo "  版本: v$VERSION"
    echo "  分支: $(git branch --show-current)"
    echo "  提交: $(git rev-parse --short HEAD)"
    echo ""
    echo "下一步操作:"
    echo "  1. CI/CD 将自动构建镜像"
    echo "  2. 测试通过后部署到 staging"
    echo "  3. 验证后部署到 production"
    echo ""
    echo "部署命令:"
    echo "  ./scripts/deploy.sh staging v$VERSION"
    echo "  ./scripts/deploy.sh production v$VERSION"
    echo ""
}

# 显示帮助
show_help() {
    cat << EOF
OmniService 版本发布脚本

用法:
    ./release.sh <version> [release_notes]

参数:
    version         版本号 (如 1.0.0)
    release_notes   发布说明 (可选)

示例:
    ./release.sh 1.0.0 "初始版本发布"
    ./release.sh 1.1.0 "新增淘宝渠道支持"
    ./release.sh 2.0.0 "重大版本更新"

流程:
    1. 检查 Git 状态
    2. 更新版本号
    3. 生成 Changelog
    4. 提交更改
    5. 创建 Git 标签
    6. 推送到远程
EOF
}

# 主函数
main() {
    if [ -z "$VERSION" ] || [ "$VERSION" == "help" ] || [ "$VERSION" == "--help" ] || [ "$VERSION" == "-h" ]; then
        show_help
        exit 0
    fi
    
    echo "========================================"
    echo "  OmniService 版本发布"
    echo "  版本: $VERSION"
    echo "========================================"
    echo ""
    
    cd "$PROJECT_DIR"
    
    check_version_format
    check_git_status
    update_version
    generate_changelog
    commit_changes
    create_tag
    push_to_remote
    show_release_info
}

# 执行主函数
main "$@"
