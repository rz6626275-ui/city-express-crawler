import sys
import logging
import concurrent.futures
import time
import re
from pathlib import Path
from logging.handlers import RotatingFileHandler
from dotenv import load_dotenv

# 将项目根目录添加到系统路径中，以便正确导入模块
sys.path.append(str(Path(__file__).resolve().parent))

# 加载环境变量
load_dotenv()

from config.config import URLS_FILE, OUTPUT_DIR, LOG_FILE, MAX_WORKERS
from src.web_crawler import WebCrawler

# --- 日志配置 ---
# 创建 logs 目录（如果不存在）
LOG_FILE.parent.mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(threadName)s - %(levelname)s - %(message)s',
    handlers=[
        # 使用RotatingFileHandler来限制日志文件大小
        RotatingFileHandler(LOG_FILE, maxBytes=10*1024*1024, backupCount=5, encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def extract_date_from_url(url):
    """
    从URL中提取 YYYYMMDD 格式的日期字符串。
    例如：从 '.../2025/01/15/...' 中提取 '20250115'。
    如果找不到，则返回当前日期。
    """
    # 匹配 '2025/01/15' 或 '2025/01/15/' 这样的格式
    match = re.search(r'(\d{4})/(\d{2})/(\d{2})', url)
    if match:
        return "".join(match.groups())
    else:
        # 如果URL中没有日期，使用当前日期作为备用
        date_str = time.strftime('%Y%m%d')
        logging.warning(f"无法从URL {url} 中提取日期，使用当前日期 {date_str}")
        return date_str

def run_crawler_task(url):
    """
    单个爬虫任务的执行函数，供线程池调用。
    - 初始化并运行一个WebCrawler实例。
    - 返回爬取到的文章列表。
    """
    try:
        logging.info(f"任务开始: {url}")
        crawler = WebCrawler(start_url=url)
        articles = crawler.crawl()
        logging.info(f"任务完成: {url}，找到 {len(articles)} 篇文章。")
        # 返回URL和对应的文章，以便主线程知道是哪个URL的结果
        return url, articles
    except Exception as e:
        logging.error(f"处理URL {url} 时发生严重错误: {e}", exc_info=True)
        return url, [] # 即使失败也返回，以保持结果顺序

def main():
    """
    主函数：协调整个并发爬取流程。
    """
    # 1. 验证和读取URL列表
    if not URLS_FILE.exists():
        logging.error(f"错误: 找不到URL文件 {URLS_FILE}")
        sys.exit(1)

    try:
        with open(URLS_FILE, 'r', encoding='utf-8') as f:
            urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    except Exception as e:
        logging.error(f"读取URL文件失败: {e}")
        sys.exit(1)

    if not urls:
        logging.info("URL列表为空，任务结束。")
        sys.exit(0)

    # 2. 过滤掉已经处理过的URL
    logging.info("开始检查已存在的输出文件...")
    urls_to_process = []
    for url in urls:
        date_str = extract_date_from_url(url)
        month_str = date_str[:6]
        month_dir = OUTPUT_DIR / month_str
        output_file = month_dir / f'{date_str}.md'
        if output_file.exists():
            logging.info(f"输出文件 {output_file} 已存在，将跳过URL: {url}")
        else:
            urls_to_process.append(url)

    if not urls_to_process:
        logging.info("所有URL均已处理完毕，没有新任务。程序退出。")
        sys.exit(0)

    logging.info(f"找到 {len(urls_to_process)} 个新URL待处理，将使用最多 {MAX_WORKERS} 个线程并发执行。")

    # 3. 使用线程池并发执行爬取任务
    # executor.map 会保证返回结果的顺序与输入(urls)的顺序一致
    all_results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        # 使用 map 来保持顺序
        results_iterator = executor.map(run_crawler_task, urls_to_process)
        all_results = list(results_iterator) # 等待所有任务完成并收集结果

    # 4. 按顺序处理和保存结果
    logging.info("所有爬取任务已完成，开始按顺序写入文件...")
    
    total_articles_saved = 0
    for url, articles in all_results:
        if not articles:
            logging.warning(f"URL {url} 未返回任何内容，跳过写入。")
            continue

        # 根据URL确定输出文件路径
        date_str = extract_date_from_url(url)
        month_str = date_str[:6] # e.g., '202501'
        
        month_dir = OUTPUT_DIR / month_str
        month_dir.mkdir(exist_ok=True)
        output_file = month_dir / f'{date_str}.md'

        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(f"# 起始链接: {url}\n\n")
                for article in articles:
                    md_content = f"## {article['title']}\n\n{article['content']}\n\n---\n\n"
                    f.write(md_content)
            
            logging.info(f"已将 {len(articles)} 篇文章写入到: {output_file}")
            total_articles_saved += len(articles)
        except Exception as e:
            logging.error(f"写入文件 {output_file} 时发生错误: {e}")

    logging.info(f"全部处理完成！共处理 {len(urls_to_process)} 个URL，保存了 {total_articles_saved} 篇文章。")

if __name__ == '__main__':
    # 确保输出目录存在
    OUTPUT_DIR.mkdir(exist_ok=True)
    main()