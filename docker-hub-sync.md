# Docker Hub 推送和同步指南

## 1. Docker Hub 账号注册

1. 访问 [Docker Hub](https://hub.docker.com/)
2. 点击 "Sign Up" 按钮
3. 填写注册信息（用户名、邮箱、密码）
4. 验证邮箱地址
5. 登录 Docker Hub

## 2. 本地登录 Docker Hub

在命令行中执行以下命令登录 Docker Hub：

```bash
docker login
```

根据提示输入您的 Docker Hub 用户名和密码。

如果需要使用访问令牌（推荐）：
1. 登录 Docker Hub 网站
2. 点击右上角的头像 → "Account Settings"
3. 选择 "Security" → "New Access Token"
4. 输入令牌名称并选择权限
5. 复制生成的访问令牌
6. 在命令行中使用令牌登录：

```bash
docker login -u <your-username> -p <your-access-token>
```

## 3. 镜像构建和标签规范

### 构建镜像

使用以下命令构建镜像：

```bash
docker build -t <image-name>:<tag> .
```

例如：
```bash
docker build -t medicine-app:latest .
```

### 镜像标签规范

要推送到 Docker Hub 的镜像必须按照以下格式标记：
```
<dockerhub-username>/<repository-name>:<tag>
```

- `<dockerhub-username>`：您的 Docker Hub 用户名
- `<repository-name>`：仓库名称（在 Docker Hub 中创建或使用现有仓库）
- `<tag>`：版本标签（如 `latest`、`v1.0.0` 等）

## 4. 标记镜像

使用 `docker tag` 命令标记本地镜像：

```bash
docker tag <local-image-name>:<local-tag> <dockerhub-username>/<repository-name>:<tag>
```

例如：
```bash
docker tag medicine-app:latest yourusername/medicine-app:latest
docker tag medicine-app:latest yourusername/medicine-app:v1.0.0
```

## 5. 推送镜像到 Docker Hub

使用 `docker push` 命令推送镜像：

```bash
docker push <dockerhub-username>/<repository-name>:<tag>
```

例如：
```bash
docker push yourusername/medicine-app:latest
docker push yourusername/medicine-app:v1.0.0
```

## 6. 从 Docker Hub 拉取镜像

使用 `docker pull` 命令从 Docker Hub 拉取镜像：

```bash
docker pull <dockerhub-username>/<repository-name>:<tag>
```

如果不指定标签，默认拉取 `latest` 标签：
```bash
docker pull yourusername/medicine-app
```

## 7. 在其他机器上运行镜像

拉取镜像后，可以使用 `docker run` 命令运行：

```bash
docker run -d -p 5000:5000 --name medicine-app yourusername/medicine-app:latest
```

## 8. 自动化同步方法

### 使用 Docker Compose

可以在 `docker-compose.yml` 中直接引用 Docker Hub 上的镜像：

```yaml
version: '3.8'

services:
  medicine-app:
    image: yourusername/medicine-app:latest
    ports:
      - "5000:5000"
    environment:
      - ADMIN_PASSWORD=your-password
      - SECRET_KEY=your-secret-key
    restart: unless-stopped
```

使用以下命令启动服务：
```bash
docker-compose up -d
```

### 使用 CI/CD 自动化构建和推送

可以使用 GitHub Actions、GitLab CI 等工具自动化构建和推送镜像：

#### GitHub Actions 示例

创建 `.github/workflows/docker-build-push.yml` 文件：

```yaml
name: Docker Build and Push

on:
  push:
    branches: [ main ]
    tags: [ 'v*.*.*' ]

jobs:
  build-and-push:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Login to Docker Hub
        uses: docker/login-action@v2
        with:
          username: ${{ secrets.DOCKERHUB_USERNAME }}
          password: ${{ secrets.DOCKERHUB_TOKEN }}
      
      - name: Extract metadata
        id: meta
        uses: docker/metadata-action@v4
        with:
          images: yourusername/medicine-app
          tags: |
            type=ref,event=branch
            type=ref,event=tag
            type=sha,prefix=sha-,format=short
      
      - name: Build and push
        uses: docker/build-push-action@v4
        with:
          context: .
          push: true
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
```

在 GitHub 仓库的 "Settings" → "Secrets and variables" → "Actions" 中添加以下 Secrets：
- `DOCKERHUB_USERNAME`：您的 Docker Hub 用户名
- `DOCKERHUB_TOKEN`：您的 Docker Hub 访问令牌

## 9. 私有镜像

如果您需要使用私有镜像：

1. 在 Docker Hub 上创建私有仓库
2. 推送时使用私有仓库名称
3. 拉取前需要登录 Docker Hub

## 10. 常见问题和解决方法

### 网络连接问题

如果遇到网络连接问题，可以配置国内镜像源（参考 `docker-mirror-config.md`）。

### 权限问题

如果遇到权限错误：
- 确保您已正确登录 Docker Hub
- 检查镜像标签是否包含正确的用户名
- 确保您对仓库有写入权限

### 镜像过大

优化 Dockerfile 以减小镜像大小：
- 使用多阶段构建
- 清理不必要的文件和依赖
- 使用 Alpine Linux 等轻量级基础镜像

### 推送超时

如果推送超时：
- 检查网络连接
- 尝试分块推送：`docker push --chunked <image>`
- 减小镜像大小

## 11. 高级功能

### 镜像扫描

Docker Hub 提供镜像扫描功能，可以检测安全漏洞：
1. 登录 Docker Hub
2. 选择您的仓库
3. 点击 "Security" 标签查看扫描结果

### 自动构建

Docker Hub 支持从 GitHub/GitLab 自动构建镜像：
1. 登录 Docker Hub
2. 点击 "Create Repository"
3. 选择 "Build Settings"
4. 连接您的 GitHub/GitLab 仓库
5. 配置构建规则

### Webhooks

使用 Webhooks 在镜像推送成功后触发其他操作：
1. 登录 Docker Hub
2. 选择您的仓库
3. 点击 "Webhooks"
4. 添加 Webhook URL

## 12. 总结

- 注册 Docker Hub 账号并登录
- 构建并标记本地镜像
- 推送到 Docker Hub
- 在其他机器上拉取并运行
- 使用 CI/CD 实现自动化同步

遵循以上步骤，您可以轻松地将您的应用镜像推送到 Docker Hub 并在不同环境中同步使用。