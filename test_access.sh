#!/bin/bash
# 测试访问脚本

echo "=== 测试服务访问 ==="
echo ""

# 测试本地连接
echo "1. 测试本地连接 (localhost:8000)..."
if curl -s --max-time 5 http://localhost:8000/health > /dev/null; then
    echo "   ✓ 本地连接正常"
    curl -s http://localhost:8000/health
    echo ""
else
    echo "   ✗ 本地连接失败"
fi

# 测试127.0.0.1
echo "2. 测试127.0.0.1:8000..."
if curl -s --max-time 5 http://127.0.0.1:8000/health > /dev/null; then
    echo "   ✓ 127.0.0.1连接正常"
else
    echo "   ✗ 127.0.0.1连接失败"
fi

# 获取服务器IP
SERVER_IP=$(hostname -I | awk '{print $1}')
echo "3. 测试服务器IP ($SERVER_IP:8000)..."
if curl -s --max-time 5 http://$SERVER_IP:8000/health > /dev/null; then
    echo "   ✓ 服务器IP连接正常"
else
    echo "   ✗ 服务器IP连接失败"
fi

# 检查端口监听
echo ""
echo "4. 检查端口监听..."
if netstat -tuln 2>/dev/null | grep -q ":8000"; then
    echo "   ✓ 端口8000正在监听"
    netstat -tuln | grep ":8000"
else
    echo "   ✗ 端口8000未监听"
fi

# 检查防火墙
echo ""
echo "5. 检查防火墙状态..."
if command -v firewall-cmd &> /dev/null; then
    firewall-cmd --list-ports 2>/dev/null | grep -q "8000" && echo "   ✓ 防火墙已放行8000端口" || echo "   ⚠ 防火墙可能未放行8000端口"
elif command -v ufw &> /dev/null; then
    ufw status | grep -q "8000" && echo "   ✓ 防火墙已放行8000端口" || echo "   ⚠ 防火墙可能未放行8000端口"
else
    echo "   ⚠ 未检测到防火墙工具"
fi

echo ""
echo "=== 访问建议 ==="
echo "如果本地连接正常但外部无法访问，请检查："
echo "1. 阿里云安全组是否放行了8000端口"
echo "2. 服务器本地防火墙设置"
echo "3. 是否配置了Nginx反向代理（如果使用域名）"
echo ""
echo "访问地址："
echo "  - 本地: http://localhost:8000"
echo "  - 服务器IP: http://$SERVER_IP:8000"
echo "  - 如果配置了域名: http://your-domain.com"


