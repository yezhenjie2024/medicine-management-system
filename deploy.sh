#!/bin/bash
# 药品管理网站部署脚本

set -e

# 使用当前工作目录作为项目目录
PROJECT_DIR=$(pwd)
VENV_DIR="$PROJECT_DIR/.venv"

echo "开始部署药品管理网站..."

# 进入项目目录
cd "$PROJECT_DIR"

# 创建虚拟环境（如果不存在）
if [ ! -d "$VENV_DIR" ]; then
    echo "创建虚拟环境..."
    python3 -m venv "$VENV_DIR"
fi

# 激活虚拟环境并安装依赖
echo "安装依赖..."
source "$VENV_DIR/bin/activate"
pip install --upgrade pip
pip install -r requirements.txt

# 初始化数据库
echo "初始化数据库..."
python3 -c "from app import init_db; init_db()"

# 设置权限
chmod +x start.sh
chmod +x stop.sh

echo "部署完成！"
echo ""
echo "请设置环境变量："
echo "  export ADMIN_PASSWORD=你的管理员密码"
echo "  export SECRET_KEY=随机长字符串"
echo ""
echo "然后运行启动脚本："
echo "  ./start.sh"
echo ""
echo "或使用 systemd 服务："
echo "  sudo systemctl start medicine-app"
echo "  sudo systemctl enable medicine-app"



