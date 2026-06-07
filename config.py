"""
配置模块
"""
import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Agnes API
AGNES_API_KEY = os.environ.get("AGNES_API_KEY", "")
AGNES_API_URL = "https://apihub.agnes-ai.com/v1/images/generations"
AGNES_MODEL = "agnes-image-2.0-flash"

# 支持的图片尺寸
SUPPORTED_SIZES = ["1024x768", "1024x1024", "768x1024"]

# 默认尺寸
DEFAULT_SIZE = "1024x768"

# 本地输出目录（output 参数为 "file" 时使用）
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
