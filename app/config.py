import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATABASE_URL = "mysql+pymysql://root:102100@127.0.0.1:3306/simple_blog"

UPLOAD_DIR = os.path.join(BASE_DIR, "static", "uploads")
