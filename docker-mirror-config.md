# Docker Hub 镜像源配置指南

## 问题背景

在中国大陆访问 Docker Hub 时，经常会遇到网络连接问题，导致镜像拉取失败。为了解决这个问题，可以配置国内的 Docker 镜像源（也称为镜像加速器）。

## 常用国内镜像源

1. **中国科学技术大学 (USTC)**：`https://docker.mirrors.ustc.edu.cn`
2. **阿里云**：`https://<你的阿里云ID>.mirror.aliyuncs.com`（需要注册阿里云账号）
3. **网易**：`https://hub-mirror.c.163.com`
4. **腾讯云**：`https://mirror.ccs.tencentyun.com`
5. **百度云**：`https://mirror.baidubce.com`

## 配置方法

### Windows 系统

1. 打开 Docker Desktop
2. 点击右上角的齿轮图标（设置）
3. 选择 "Docker Engine" 选项卡
4. 在配置文件中添加镜像源：

```json
{
  "registry-mirrors": [
    "https://docker.mirrors.ustc.edu.cn",
    "https://hub-mirror.c.163.com",
    "https://mirror.baidubce.com"
  ]
}
```

5. 点击 "Apply & Restart" 保存并重启 Docker

### Linux 系统

1. 编辑或创建 Docker 配置文件：

```bash
sudo nano /etc/docker/daemon.json
```

2. 添加镜像源配置：

```json
{
  "registry-mirrors": [
    "https://docker.mirrors.ustc.edu.cn",
    "https://hub-mirror.c.163.com",
    "https://mirror.baidubce.com"
  ]
}
```

3. 保存文件并退出编辑器
4. 重启 Docker 服务：

```bash
sudo systemctl daemon-reload
sudo systemctl restart docker
```

### macOS 系统

1. 打开 Docker Desktop
2. 点击顶部菜单栏的 Docker 图标
3. 选择 "Preferences..."
4. 选择 "Docker Engine" 选项卡
5. 在配置文件中添加镜像源：

```json
{
  "registry-mirrors": [
    "https://docker.mirrors.ustc.edu.cn",
    "https://hub-mirror.c.163.com",
    "https://mirror.baidubce.com"
  ]
}
```

6. 点击 "Apply & Restart" 保存并重启 Docker

## 验证配置

配置完成后，可以使用以下命令验证镜像源是否生效：

```bash
docker info
```

在输出中查找 "Registry Mirrors" 部分，确认配置的镜像源已被列出。

## 其他网络排查方法

如果配置镜像源后仍有问题，可以尝试以下方法：

1. 检查网络连接：
   ```bash
   ping docker.mirrors.ustc.edu.cn
   ```

2. 测试 HTTPS 连接：
   ```bash
   curl -v https://docker.mirrors.ustc.edu.cn/v2/
   ```

3. 重启 Docker 服务：
   ```bash
   # Windows: 重启 Docker Desktop
   # Linux: sudo systemctl restart docker
   # macOS: 重启 Docker Desktop
   ```

4. 清除 Docker 缓存：
   ```bash
   docker system prune -f
   ```

## Dockerfile 中的优化

在 Dockerfile 中也可以配置国内镜像源以加速构建过程：

### Alpine Linux 镜像源配置
```dockerfile
# 设置 Alpine Linux 镜像源
RUN sed -i 's/dl-cdn.alpinelinux.org/mirrors.ustc.edu.cn/g' /etc/apk/repositories
```

### Python 包镜像源配置
```dockerfile
# 设置 Python 包镜像源
RUN pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
```

## 常见错误及解决方法

1. **镜像拉取超时**：
   - 检查网络连接
   - 尝试更换其他镜像源
   - 增加 Docker 超时时间

2. **EOF 错误**：
   - 通常是网络不稳定导致
   - 尝试使用更稳定的镜像源
   - 检查防火墙设置

3. **TLS 握手失败**：
   - 确保系统时间正确
   - 检查代理设置
   - 更新 Docker 到最新版本

通过配置国内镜像源，可以有效解决 Docker Hub 访问慢或无法访问的问题，提高镜像拉取和推送的效率。