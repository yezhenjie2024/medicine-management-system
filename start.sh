#!/bin/bash
# 启动脚本

# 使用当前工作目录作为项目目录
PROJECT_DIR=$(pwd)
VENV_DIR="$PROJECT_DIR/.venv"
PID_FILE="$PROJECT_DIR/app.pid"
LOG_FILE="$PROJECT_DIR/app.log"

# 检查是否已经在运行
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE" 2>/dev/null)
    if [ ! -z "$PID" ] && ps -p "$PID" > /dev/null 2>&1; then
        echo "应用已在运行中 (PID: $PID)"
        exit 1
    else
        echo "清理旧的PID文件..."
        rm -f "$PID_FILE"
    fi
fi

# 检查端口是否被占用
if netstat -tuln 2>/dev/null | grep -q ":8000"; then
    echo "警告: 端口8000已被占用，尝试清理..."
    fuser -k 8000/tcp 2>/dev/null || lsof -ti:8000 | xargs kill -9 2>/dev/null
    sleep 2
fi

# 激活虚拟环境并启动
source "$VENV_DIR/bin/activate"

# 设置环境变量（如果未设置）
if [ -z "$ADMIN_PASSWORD" ]; then
    export ADMIN_PASSWORD="changeme"
    echo "警告: 使用默认密码，请设置 ADMIN_PASSWORD 环境变量"
fi

if [ -z "$SECRET_KEY" ]; then
    export SECRET_KEY="dev-secret-change-me-$(date +%s)"
    echo "警告: 使用临时 SECRET_KEY，请设置 SECRET_KEY 环境变量"
fi

# 使用 gunicorn 启动（优化配置）
echo "启动应用..."
nohup gunicorn -c gunicorn_config.py \
    --pid "$PID_FILE" \
    app:app > "$LOG_FILE" 2>&1 &

echo "应用已启动"
echo "PID: $(cat $PID_FILE)"
echo "日志: $LOG_FILE"
echo "访问: http://$(hostname -I | awk '{print $1}'):8000"



