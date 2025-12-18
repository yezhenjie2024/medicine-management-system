# 药品管理网站

基于 Flask + SQLite 的简易药品管理后台，支持登录、药品增删改查。默认监听 `0.0.0.0:5000`。

## 快速启动（本地/开发）

```bash
python -m venv .venv
.venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
set ADMIN_PASSWORD=你的密码    # Linux/macOS: export ADMIN_PASSWORD=你的密码
set SECRET_KEY=随机字符串      # 推荐修改
python app.py
```

访问 `http://localhost:5000`，使用设置的密码登录。默认密码为 `changeme`，请务必修改。

## 部署到阿里云服务器

### 快速部署（推荐）

1. 上传代码到服务器目录（例如：`/home/user/medicine-app` 或 `~/medicine-app`）
2. 运行部署脚本：
   ```bash
   cd /your/project/path
   chmod +x deploy.sh
   ./deploy.sh
   ```
3. 设置环境变量（编辑 `medicine-app.service` 或使用 export）：
   ```bash
   export ADMIN_PASSWORD=你的强密码
   export SECRET_KEY=随机长字符串
   ```
4. 启动服务（两种方式任选其一）：

   **方式一：使用启动脚本**
   ```bash
   ./start.sh
   ```

   **方式二：使用 systemd 服务（推荐，支持开机自启）**
   ```bash
   # 复制服务文件
   sudo cp medicine-app.service /etc/systemd/system/
   # 编辑服务文件，修改 ADMIN_PASSWORD 和 SECRET_KEY
   sudo nano /etc/systemd/system/medicine-app.service
   # 启动并设置开机自启
   sudo systemctl daemon-reload
   sudo systemctl start medicine-app
   sudo systemctl enable medicine-app
   # 查看状态
   sudo systemctl status medicine-app
   ```

5. 配置 Nginx 反向代理（可选，推荐）：
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;  # 替换为你的域名
       
       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
       }
   }
   ```

6. 在阿里云安全组中放行 8000 端口（或 80 端口，如果使用 Nginx）

### 常用命令

- 启动：`./start.sh` 或 `sudo systemctl start medicine-app`
- 停止：`./stop.sh` 或 `sudo systemctl stop medicine-app`
- 重启：`./restart.sh` 或 `sudo systemctl restart medicine-app`
- 查看日志：`tail -f app.log` 或 `sudo journalctl -u medicine-app -f`
- 快速检查：`chmod +x quick_check.sh && ./quick_check.sh`

**如果遇到"PID文件存在但进程不存在"的问题**：
```bash
# 方法1：使用重启脚本（推荐）
chmod +x restart.sh
./restart.sh

# 方法2：手动清理并重启
./stop.sh
sleep 2
./start.sh
```

### 性能优化和故障排查

如果遇到"响应时间太长"或"无法连接"的问题：

1. **检查服务状态**：
   ```bash
   ./quick_check.sh
   ```

2. **查看详细日志**：
   ```bash
   tail -50 app.log
   ```

3. **重启服务**：
   ```bash
   ./stop.sh
   ./start.sh
   ```

4. **检查端口占用**：
   ```bash
   netstat -tuln | grep 8000
   ```

5. **优化配置**：
   - 已优化 gunicorn 配置（超时120秒，2个worker，4个线程）
   - 使用 `gunicorn_config.py` 配置文件
   - 数据库延迟初始化，避免启动阻塞

6. **如果使用 systemd**：
   ```bash
   sudo systemctl restart medicine-app
   sudo systemctl status medicine-app
   ```

## 数据

- SQLite 数据库默认保存在 `data.db`。部署时请确保运行账户对目录有写权限。
- 首次启动会自动创建表结构。

## 目录结构

- `app.py`：Flask 应用、路由、模型
- `templates/`：页面模板
- `requirements.txt`：依赖列表
- `deploy.sh`：部署脚本
- `start.sh`：启动脚本
- `stop.sh`：停止脚本
- `medicine-app.service`：systemd 服务配置文件




