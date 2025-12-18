#!/bin/bash
# 重启脚本（强制清理并重启）

# 使用当前工作目录作为项目目录
PROJECT_DIR=$(pwd)
cd "$PROJECT_DIR"

echo "=== 重启服务 ==="
echo ""

# 停止服务
echo "1. 停止服务..."
./stop.sh
sleep 3

# 清理可能的残留进程
echo "2. 清理残留进程..."
pkill -9 -f "gunicorn.*app:app" 2>/dev/null
sleep 2

# 检查并清理端口
if netstat -tuln 2>/dev/null | grep -q ":8000"; then
    echo "3. 释放端口8000..."
    fuser -k 8000/tcp 2>/dev/null || lsof -ti:8000 | xargs kill -9 2>/dev/null
    sleep 2
fi

# 启动服务
echo "4. 启动服务..."
./start.sh

# 等待服务启动
sleep 3

# 检查服务状态
echo ""
echo "=== 服务状态 ==="
if [ -f "app.pid" ]; then
    PID=$(cat app.pid)
    if ps -p "$PID" > /dev/null 2>&1; then
        echo "✓ 服务运行正常 (PID: $PID)"
        echo "✓ 查看日志: tail -f app.log"
    else
        echo "✗ 服务启动失败"
        echo "查看错误日志:"
        tail -20 app.log
    fi
else
    echo "✗ PID文件不存在，启动可能失败"
    echo "查看错误日志:"
    tail -20 app.log
fi


