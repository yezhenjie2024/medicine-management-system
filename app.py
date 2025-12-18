import os
import json
from datetime import datetime, date
from werkzeug.utils import secure_filename
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, session, url_for, send_from_directory, jsonify
from flask_sqlalchemy import SQLAlchemy
import requests

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///data.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-me")
app.config["UPLOAD_FOLDER"] = "uploads"
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5MB max file size
app.config["ALLOWED_EXTENSIONS"] = {"png", "jpg", "jpeg", "gif", "webp"}

ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "changeme")

# 创建上传目录
Path(app.config["UPLOAD_FOLDER"]).mkdir(exist_ok=True)

db = SQLAlchemy(app)


class Medicine(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, default="")
    stock = db.Column(db.Integer, default=0)
    category = db.Column(db.String(50), default="其他")
    production_date = db.Column(db.Date, nullable=True)
    expiry_date = db.Column(db.Date, nullable=True)
    image_filename = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<Medicine {self.name}>"


class Settings(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False)
    value = db.Column(db.Text, nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<Settings {self.key}>"


def init_db() -> None:
    """Create tables if missing."""
    try:
        with app.app_context():
            db.create_all()
    except Exception as e:
        print(f"数据库初始化警告: {e}")


def require_login():
    if not session.get("authenticated"):
        return redirect(url_for("login"))
    return None


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in app.config["ALLOWED_EXTENSIONS"]


def get_setting(key: str, default: str = "") -> str:
    """获取设置值"""
    setting = Settings.query.filter_by(key=key).first()
    return setting.value if setting else default


def set_setting(key: str, value: str) -> None:
    """设置值"""
    setting = Settings.query.filter_by(key=key).first()
    if setting:
        setting.value = value
        setting.updated_at = datetime.utcnow()
    else:
        setting = Settings(key=key, value=value)
        db.session.add(setting)
    db.session.commit()


@app.route("/", methods=["GET"])
def home():
    if session.get("authenticated"):
        return redirect(url_for("list_medicines"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        password = request.form.get("password", "")
        if password == ADMIN_PASSWORD:
            session["authenticated"] = True
            return redirect(url_for("list_medicines"))
        flash("密码错误", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/medicines")
def list_medicines():
    resp = require_login()
    if resp is not None:
        return resp
    
    # 搜索和筛选
    search = request.args.get("search", "").strip()
    category_filter = request.args.get("category", "").strip()
    
    query = Medicine.query
    
    if search:
        query = query.filter(Medicine.name.contains(search))
    if category_filter:
        query = query.filter(Medicine.category == category_filter)
    
    medicines = query.order_by(Medicine.name.asc()).all()
    
    # 获取所有分类用于筛选
    categories = db.session.query(Medicine.category).distinct().all()
    categories = [c[0] for c in categories if c[0]]
    
    return render_template("medicines.html", medicines=medicines, categories=categories, 
                         search=search, category_filter=category_filter, date=date)


@app.route("/medicines/new", methods=["GET", "POST"])
def create_medicine():
    resp = require_login()
    if resp is not None:
        return resp
    
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        stock = request.form.get("stock", "0").strip()
        category = request.form.get("category", "其他").strip()
        production_date_raw = request.form.get("production_date", "").strip()
        expiry_date_raw = request.form.get("expiry_date", "").strip()
        
        if not name:
            flash("药品名称不能为空", "danger")
            return render_template("medicine_form.html", medicine=None)
        
        try:
            stock_val = int(stock)
        except ValueError:
            flash("库存必须是整数", "danger")
            return render_template("medicine_form.html", medicine=None)
        
        production_date = None
        if production_date_raw:
            try:
                production_date = datetime.strptime(production_date_raw, "%Y-%m-%d").date()
            except ValueError:
                flash("生产日期格式应为 YYYY-MM-DD", "danger")
                return render_template("medicine_form.html", medicine=None)
        
        expiry_date = None
        if expiry_date_raw:
            try:
                expiry_date = datetime.strptime(expiry_date_raw, "%Y-%m-%d").date()
            except ValueError:
                flash("过期日期格式应为 YYYY-MM-DD", "danger")
                return render_template("medicine_form.html", medicine=None)
        
        # 处理图片上传
        image_filename = None
        if "image" in request.files:
            file = request.files["image"]
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_")
                filename = timestamp + filename
                filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
                file.save(filepath)
                image_filename = filename
        
        med = Medicine(
            name=name,
            description=description,
            stock=stock_val,
            category=category,
            production_date=production_date,
            expiry_date=expiry_date,
            image_filename=image_filename,
        )
        db.session.add(med)
        db.session.commit()
        flash("新增药品成功", "success")
        return redirect(url_for("list_medicines"))
    
    return render_template("medicine_form.html", medicine=None)


@app.route("/medicines/<int:medicine_id>/edit", methods=["GET", "POST"])
def edit_medicine(medicine_id: int):
    resp = require_login()
    if resp is not None:
        return resp
    
    medicine = Medicine.query.get_or_404(medicine_id)
    
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        stock = request.form.get("stock", "0").strip()
        category = request.form.get("category", "其他").strip()
        production_date_raw = request.form.get("production_date", "").strip()
        expiry_date_raw = request.form.get("expiry_date", "").strip()
        delete_image = request.form.get("delete_image") == "1"
        
        if not name:
            flash("药品名称不能为空", "danger")
            return render_template("medicine_form.html", medicine=medicine)
        
        try:
            stock_val = int(stock)
        except ValueError:
            flash("库存必须是整数", "danger")
            return render_template("medicine_form.html", medicine=medicine)
        
        production_date = None
        if production_date_raw:
            try:
                production_date = datetime.strptime(production_date_raw, "%Y-%m-%d").date()
            except ValueError:
                flash("生产日期格式应为 YYYY-MM-DD", "danger")
                return render_template("medicine_form.html", medicine=medicine)
        
        expiry_date = None
        if expiry_date_raw:
            try:
                expiry_date = datetime.strptime(expiry_date_raw, "%Y-%m-%d").date()
            except ValueError:
                flash("过期日期格式应为 YYYY-MM-DD", "danger")
                return render_template("medicine_form.html", medicine=medicine)
        
        # 处理图片
        if delete_image and medicine.image_filename:
            old_filepath = os.path.join(app.config["UPLOAD_FOLDER"], medicine.image_filename)
            if os.path.exists(old_filepath):
                os.remove(old_filepath)
            medicine.image_filename = None
        
        if "image" in request.files:
            file = request.files["image"]
            if file and file.filename and allowed_file(file.filename):
                # 删除旧图片
                if medicine.image_filename:
                    old_filepath = os.path.join(app.config["UPLOAD_FOLDER"], medicine.image_filename)
                    if os.path.exists(old_filepath):
                        os.remove(old_filepath)
                
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_")
                filename = timestamp + filename
                filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
                file.save(filepath)
                medicine.image_filename = filename
        
        medicine.name = name
        medicine.description = description
        medicine.stock = stock_val
        medicine.category = category
        medicine.production_date = production_date
        medicine.expiry_date = expiry_date
        db.session.commit()
        flash("更新成功", "success")
        return redirect(url_for("list_medicines"))
    
    return render_template("medicine_form.html", medicine=medicine)


@app.route("/medicines/<int:medicine_id>/delete", methods=["POST"])
def delete_medicine(medicine_id: int):
    resp = require_login()
    if resp is not None:
        return resp
    
    medicine = Medicine.query.get_or_404(medicine_id)
    
    # 删除图片
    if medicine.image_filename:
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], medicine.image_filename)
        if os.path.exists(filepath):
            os.remove(filepath)
    
    db.session.delete(medicine)
    db.session.commit()
    flash("删除成功", "info")
    return redirect(url_for("list_medicines"))


@app.route("/uploads/<filename>")
def uploaded_file(filename: str):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


@app.route("/ai-assistant", methods=["GET", "POST"])
def ai_assistant():
    resp = require_login()
    if resp is not None:
        return resp
    
    api_key = get_setting("siliconflow_api_key")
    medicines = Medicine.query.order_by(Medicine.name.asc()).all()
    ai_response = None
    user_message = None
    
    if request.method == "POST":
        user_message = request.form.get("message", "").strip()
        
        if not user_message:
            flash("请输入问题", "danger")
        elif not api_key:
            flash("请先在设置页面配置 SiliconFlow API 密钥", "warning")
        else:
            try:
                # 构建药品信息上下文
                medicines_info = []
                for med in medicines:
                    info = f"药品名称：{med.name}"
                    if med.category:
                        info += f"，分类：{med.category}"
                    if med.stock:
                        info += f"，库存：{med.stock}"
                    if med.production_date:
                        info += f"，生产日期：{med.production_date}"
                    if med.expiry_date:
                        info += f"，过期日期：{med.expiry_date}"
                    if med.description:
                        info += f"，说明：{med.description}"
                    medicines_info.append(info)
                
                medicines_context = "\n".join(medicines_info) if medicines_info else "暂无药品信息"
                
                # 构建提示词
                system_prompt = """你是一个专业的药品管理助手。你的任务是帮助用户管理家庭药品，提供用药建议、过期提醒、药品保存方法等专业指导。

当前药品信息：
""" + medicines_context + """

请根据用户的提问，提供专业、准确、易懂的回答。如果涉及用药建议，请提醒用户咨询医生。"""
                
                # 调用 SiliconFlow API
                url = "https://api.siliconflow.cn/v1/chat/completions"
                headers = {
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                }
                data = {
                    "model": "Qwen/Qwen2.5-7B-Instruct",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_message}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 2000
                }
                
                response = requests.post(url, headers=headers, json=data, timeout=30)
                response.raise_for_status()
                
                result = response.json()
                if "choices" in result and len(result["choices"]) > 0:
                    ai_response = result["choices"][0]["message"]["content"]
                else:
                    flash("AI 响应格式错误", "danger")
                    
            except requests.exceptions.RequestException as e:
                flash(f"API 调用失败：{str(e)}", "danger")
            except Exception as e:
                flash(f"发生错误：{str(e)}", "danger")
    
    return render_template("ai_assistant.html", medicines=medicines, 
                         ai_response=ai_response, user_message=user_message, api_key=api_key)


@app.route("/settings", methods=["GET", "POST"])
def settings():
    resp = require_login()
    if resp is not None:
        return resp
    
    if request.method == "POST":
        api_key = request.form.get("siliconflow_api_key", "").strip()
        set_setting("siliconflow_api_key", api_key)
        flash("设置已保存", "success")
        return redirect(url_for("settings"))
    
    api_key = get_setting("siliconflow_api_key")
    medicines_count = Medicine.query.count()
    return render_template("settings.html", api_key=api_key, medicines_count=medicines_count)


@app.route("/health")
def health():
    return {"status": "ok"}


# 延迟初始化数据库，避免启动时阻塞
@app.before_request
def ensure_db():
    try:
        # 只在第一次请求时初始化
        if not hasattr(ensure_db, 'initialized'):
            db.create_all()
            ensure_db.initialized = True
    except Exception:
        pass

# 如果直接运行，初始化数据库
if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
else:
    # 使用gunicorn时，延迟初始化
    try:
        init_db()
    except Exception:
        pass
