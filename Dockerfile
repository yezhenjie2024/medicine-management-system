# 使用Alpine Linux作为基础镜像
FROM python:3.10-alpine

# 设置国内镜像源以加速依赖安装
RUN sed -i 's/dl-cdn.alpinelinux.org/mirrors.ustc.edu.cn/g' /etc/apk/repositories

# 安装所需的系统依赖
RUN apk add --no-cache \
    build-base \
    gcc \
    musl-dev \
    linux-headers \
    libffi-dev \
    sqlite-dev

# 创建工作目录
WORKDIR /app

# 复制requirements.txt文件
COPY requirements.txt .

# 安装Python依赖
RUN python3 -m pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple \
    && python3 -m pip install -r requirements.txt --break-system-packages -i https://pypi.tuna.tsinghua.edu.cn/simple

# 复制应用代码
COPY . .

# 暴露应用端口
EXPOSE 5000

# 设置环境变量
ENV FLASK_APP=app.py
ENV FLASK_RUN_HOST=0.0.0.0

# 启动应用
CMD ["python3", "app.py"]