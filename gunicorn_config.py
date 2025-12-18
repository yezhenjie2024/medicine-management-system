# Gunicorn 配置文件
import multiprocessing

# 服务器socket
bind = "0.0.0.0:8000"
backlog = 2048

# Worker 进程
workers = 2  # CPU核心数 * 2 + 1，但小服务器用2个即可
worker_class = "sync"  # 使用同步worker
threads = 4  # 每个worker的线程数
worker_connections = 1000
timeout = 120  # 超时时间（秒）
keepalive = 5  # Keep-alive连接时间

# 日志
accesslog = "app.log"
errorlog = "app.log"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# 进程命名
proc_name = "medicine-app"

# 服务器机制
daemon = False
pidfile = "app.pid"
umask = 0
user = None
group = None
tmp_upload_dir = None

# 性能优化
max_requests = 1000  # 每个worker处理请求数后重启
max_requests_jitter = 50  # 随机抖动，避免同时重启
preload_app = False  # 不预加载，避免数据库连接问题

# 优雅重启
graceful_timeout = 30

