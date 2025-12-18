#!/bin/bash
# 停止脚本

# 使用当前工作目录作为项目目录
PROJECT_DIR=$(pwd)
PID_FILE="$PROJECT_DIR/app.pid"

# 清理所有gunicorn进程（更彻底）
echo "正在停止服务..."

# 如果PID文件存在，尝试停止
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE" 2>/dev/null)
    if [ ! -z "$PID" ] && ps -p "$PID" > /dev/null 2>&1; then
        echo "停止应用 (PID: $PID)..."
        kill "$PID" 2>/dev/null
        sleep 2
        # 如果还在运行，强制杀死
        if ps -p "$PID" > /dev/null 2>&1; then
            kill -9 "$PID" 2>/dev/null
        fi
    fi
    rm -f "$PID_FILE"
fi

# 清理所有可能的gunicorn进程
pkill -f "gunicorn.*app:app" 2>/dev/null
sleep 1

# 检查端口是否释放
if netstat -tuln 2>/dev/null | grep -q ":8000"; then
    echo "警告: 端口8000仍被占用，尝试释放..."
    fuser -k 8000/tcp 2>/dev/null || lsof -ti:8000 | xargs kill -9 2>/dev/null
    sleep 2
fi

echo "服务已停止"



