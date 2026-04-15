#!/bin/bash
# 智能弹窗生成器 - 部署脚本
# 用法: ./deploy.sh [railway|vercel|docker|local]

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 打印带颜色的信息
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查命令是否存在
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# 部署到 Railway
deploy_railway() {
    print_info "开始部署到 Railway..."
    
    if ! command_exists railway; then
        print_warning "Railway CLI 未安装，正在安装..."
        npm install -g @railway/cli
    fi
    
    if ! command_exists git; then
        print_error "Git 未安装，请先安装 Git"
        exit 1
    fi
    
    # 检查是否在git仓库中
    if [ ! -d .git ]; then
        print_info "初始化 Git 仓库..."
        git init
        git add .
        git commit -m "Initial commit for deployment"
    fi
    
    # 检查是否有未提交的更改
    if ! git diff-index --quiet HEAD --; then
        print_info "提交未保存的更改..."
        git add .
        git commit -m "Update before deployment"
    fi
    
    print_info "登录 Railway..."
    railway login
    
    print_info "关联项目..."
    railway link
    
    print_info "部署应用..."
    railway up
    
    print_success "部署完成！"
    print_info "查看应用: railway open"
}

# 部署到 Vercel
deploy_vercel() {
    print_info "开始部署到 Vercel..."
    
    if ! command_exists vercel; then
        print_warning "Vercel CLI 未安装，正在安装..."
        npm install -g vercel
    fi
    
    print_info "部署到 Vercel..."
    vercel --prod
    
    print_success "部署完成！"
}

# Docker 部署
deploy_docker() {
    print_info "开始 Docker 部署..."
    
    if ! command_exists docker; then
        print_error "Docker 未安装，请先安装 Docker"
        exit 1
    fi
    
    if ! command_exists docker-compose; then
        print_error "Docker Compose 未安装，请先安装 Docker Compose"
        exit 1
    fi
    
    print_info "构建镜像..."
    docker-compose build
    
    print_info "启动服务..."
    docker-compose up -d
    
    print_success "部署完成！"
    print_info "访问: http://localhost:5000"
    print_info "查看日志: docker-compose logs -f"
}

# 本地运行
run_local() {
    print_info "开始本地运行..."
    
    if ! command_exists python3; then
        print_error "Python3 未安装，请先安装 Python3"
        exit 1
    fi
    
    # 检查虚拟环境
    if [ ! -d venv ]; then
        print_info "创建虚拟环境..."
        python3 -m venv venv
    fi
    
    print_info "激活虚拟环境..."
    source venv/bin/activate
    
    print_info "安装依赖..."
    pip install -r requirements.txt
    
    print_info "启动应用..."
    cd web && python app.py
}

# 显示帮助
show_help() {
    cat << EOF
智能弹窗生成器 - 部署脚本

用法: ./deploy.sh [选项]

选项:
    railway     部署到 Railway (推荐，免费，有网址)
    vercel      部署到 Vercel
    docker      使用 Docker 本地部署
    local       本地开发运行
    help        显示此帮助信息

示例:
    ./deploy.sh railway    # 一键部署到 Railway
    ./deploy.sh docker     # Docker 本地部署
    ./deploy.sh local      # 本地开发

EOF
}

# 主逻辑
case "${1:-}" in
    railway)
        deploy_railway
        ;;
    vercel)
        deploy_vercel
        ;;
    docker)
        deploy_docker
        ;;
    local)
        run_local
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        print_error "未知选项: ${1:-}"
        show_help
        exit 1
        ;;
esac
