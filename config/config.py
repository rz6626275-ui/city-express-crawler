"""
配置文件 - 统一管理所有配置项
"""
import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# 基础配置
BASE_URL_TEMPLATE = "https://mdaily.hangzhou.com.cn/dskb/{year}/{month:02d}/{day:02d}/page_list_{year}{month:02d}{day:02d}.html"

# 文件路径配置
URLS_FILE = PROJECT_ROOT / "config" / "urls.txt"
OUTPUT_DIR = PROJECT_ROOT / "output"
LOG_FILE = PROJECT_ROOT / "logs" / "crawler.log"

# 爬虫配置 - 支持从环境变量读取配置
MAX_WORKERS = int(os.getenv('MAX_WORKERS', 10))  # 并发执行的最大线程数
DEFAULT_MAX_DEPTH = int(os.getenv('DEFAULT_MAX_DEPTH', 2))
DEFAULT_DELAY = float(os.getenv('DEFAULT_DELAY', 0.1))
DEFAULT_TIMEOUT = int(os.getenv('DEFAULT_TIMEOUT', 10))

# HTTP请求配置
HEADERS = {
    'User-Agent': os.getenv('USER_AGENT', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36')
}

# 编码尝试列表
ENCODING_LIST = ['utf-8', 'gbk', 'gb2312', 'big5']

# 内容选择器
CONTENT_SELECTORS = [
    'article',
    'div.content',
    'div.main-content',
    'div.article-content',
    'div.post-content',
    'div.text',
    'main',
    '#main',
    '#content'
]

# 广告过滤选择器
AD_SELECTORS = [
    'div[class*=ad]',
    'div[class*=advertisement]',
    'div[class*=banner]',
    'div[class*=promo]',
    'div[id*=ad]',
    'aside',
    'div.sidebar',
    'div.comment',
    'div.comments',
    'div.footer',
    'footer'
]