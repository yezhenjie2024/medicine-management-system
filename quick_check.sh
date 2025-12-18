#!/bin/bash
# 快速检查脚本

# 使用当前工作目录作为项目目录
PROJECT_DIR=$(pwd)
cd "$PROJECT_DIR"

echo "=== 检查服务状态 ==="
if [ -f "app.pid" ]; then
    PID=$(cat app.pid 2>/dev/null)
    if [ ! -z "$PID" ] && ps -p "$PID" > /dev/null 2>&1; then
        echo "✓ 服务正在运行 (PID: $PID)"
    else
        echo "✗ 服务未运行（PID文件存在但进程不存在）"
        echo "  建议执行: ./restart.sh 或 ./stop.sh && ./start.sh"
    fi
else
    echo "✗ 服务未运行（无PID文件）"
    echo "  建议执行: ./start.sh"
fi

# 检查gunicorn进程
GUNICORN_PIDS=$(pgrep -f "gunicorn.*app:app" 2>/dev/null)
if [ ! -z "$GUNICORN_PIDS" ]; then
    echo "  发现gunicorn进程: $GUNICORN_PIDS"
else
    echo "  未发现gunicorn进程"
fi

echo ""
echo "=== 检查端口 ==="
if netstat -tuln | grep -q ":8000"; then
    echo "✓ 端口 8000 正在监听"
else
    echo "✗ 端口 8000 未监听"
fi

echo ""
echo "=== 检查日志（最后20行） ==="
if [ -f "app.log" ]; then
    tail -20 app.log
else
    echo "✗ 日志文件不存在"
fi

echo ""
echo "=== 检查数据库 ==="
if [ -f "data.db" ]; then
    echo "✓ 数据库文件存在"
    ls -lh data.db
else
    echo "✗ 数据库文件不存在"
fi

echo ""
echo "=== 测试连接 ==="
if curl -s --max-time 5 http://localhost:8000/health > /dev/null; then
    echo "✓ 本地连接正常"
else
    echo "✗ 本地连接失败"
fi

