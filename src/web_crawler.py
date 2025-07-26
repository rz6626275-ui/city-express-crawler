"""
网页爬虫主要逻辑
"""
import sys
import requests
import time
from urllib.parse import urljoin, urlparse, urldefrag
from bs4 import BeautifulSoup
import html2text
from pathlib import Path
import re
import logging
import hashlib
from collections import deque

# 添加项目根目录到系统路径
sys.path.append(str(Path(__file__).resolve().parent.parent))

from config.config import (
    DEFAULT_MAX_DEPTH, DEFAULT_DELAY, DEFAULT_TIMEOUT,
    HEADERS, ENCODING_LIST, CONTENT_SELECTORS, AD_SELECTORS
)

class WebCrawler:
    """
    一个独立的网页爬虫类，用于从单个起始URL开始爬取，并提取内容。
    它被设计为可并发执行的单元。
    """
    def __init__(self, start_url, max_depth=DEFAULT_MAX_DEPTH, delay=DEFAULT_DELAY):
        self.start_url = start_url
        self.base_domain = urlparse(start_url).netloc
        self.max_depth = max_depth
        self.delay = delay
        self.visited_urls = set()
        self.saved_content_hashes = set()
        
        # 初始化转换器
        self.converter = html2text.HTML2Text()
        self.converter.ignore_links = True
        self.converter.ignore_images = False  # 允许处理图片

    def _is_internal_link(self, url):
        """检查链接是否为同一域名下的内部链接"""
        parsed = urlparse(url)
        return parsed.netloc == '' or parsed.netloc == self.base_domain

    def _normalize_url(self, url):
        """移除URL中的片段标识符(#)"""
        return urldefrag(url)[0]

    def _fetch_page(self, url):
        """获取网页内容"""
        try:
            response = requests.get(url, headers=HEADERS, timeout=DEFAULT_TIMEOUT)
            response.raise_for_status()
            
            # 自动检测并设置正确的编码
            if response.encoding == 'ISO-8859-1':
                for encoding in ENCODING_LIST:
                    try:
                        # 尝试用推荐的编码解码，如果成功则使用
                        response.text.encode(encoding)
                        response.encoding = encoding
                        break
                    except (UnicodeEncodeError, TypeError):
                        continue
            else:
                response.encoding = response.apparent_encoding
            
            return response.text
        except requests.RequestException as e:
            logging.error(f"获取页面失败 {url}: {e}")
            return None

    def _extract_main_content(self, soup):
        """
        依次尝试配置文件中提供的选择器来提取主要内容。
        这种方法更灵活，能适应不同网站的布局。
        """
        main_content = None
        for selector in CONTENT_SELECTORS:
            main_content = soup.select_one(selector)
            if main_content:
                logging.info(f"成功匹配到内容选择器: '{selector}'")
                break  # 找到后即停止

        if main_content:
            # 移除广告、评论区等多余部分
            for ad_selector in AD_SELECTORS:
                for element in main_content.select(ad_selector):
                    element.decompose()
            
            # 移除脚本和样式
            for script in main_content(['script', 'style', 'noscript']):
                script.decompose()
        
        return main_content

    def _generate_content_hash(self, content):
        """生成内容哈希值用于去重"""
        clean_content = re.sub(r'\s+', '', content)
        return hashlib.md5(clean_content.encode('utf-8')).hexdigest()
    
    def _is_duplicate_content(self, content):
        """
        通过计算内容的哈希值来检查是否重复。
        这是最可靠的去重方法，避免因标题相同而误判。
        """
        content_hash = self._generate_content_hash(content)
        if content_hash in self.saved_content_hashes:
            return True
        return False

    def _process_page(self, url, html):
        """
        从HTML中提取文章和链接。
        通过尝试提取主要内容来判断是否为文章页，并优化标题提取和内容过滤。
        """
        if isinstance(html, bytes):
            html = html.decode('utf-8', errors='replace')
        
        soup = BeautifulSoup(html, 'html.parser')

        # 1. 提取主要内容
        main_content = self._extract_main_content(soup)
        
        article = None
        if main_content:
            # 2. 优化标题提取逻辑
            # 优先从内容中的 H1 或 H2 标签提取标题
            h1 = main_content.find('h1')
            h2 = main_content.find('h2')
            if h1 and h1.get_text(strip=True):
                title = h1.get_text(strip=True)
            elif h2 and h2.get_text(strip=True):
                title = h2.get_text(strip=True)
            else:
                # 否则，回退到使用 <title> 标签并进行清理
                page_title = soup.title.string.strip() if soup.title else '无标题页面'
                if '-' in page_title:
                    # 假设格式为 "网站 - 标题" 或 "标题 - 网站"，选择较长部分
                    parts = [p.strip() for p in page_title.split('-')]
                    title = max(parts, key=len)
                else:
                    title = page_title

            # 3. 转换内容为 Markdown 并过滤
            self.converter.baseurl = url
            content_text = self.converter.handle(str(main_content))

            # 过滤掉内容过短或重复的文章
            if len(content_text.strip()) < 50:
                logging.info(f"内容过短，跳过文章: '{title}' (来自: {url})")
            elif self._is_duplicate_content(content_text):
                logging.info(f"检测到重复内容，跳过文章: '{title}' (来自: {url})")
            else:
                content_hash = self._generate_content_hash(content_text)
                self.saved_content_hashes.add(content_hash)
                article = {"title": title, "content": content_text}
                logging.info(f"成功提取文章: '{title}' (来自: {url})")
        else:
            logging.info(f"在页面 {url} 未找到符合条件的主要内容，仅提取链接。")

        # 4. 无论如何都提取链接
        links = self._extract_links(html, url)

        return article, links

    def _extract_links(self, html, base_url):
        """从HTML中提取所有内部链接"""
        soup = BeautifulSoup(html, 'html.parser')
        links = []
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            full_url = urljoin(base_url, href)
            
            if full_url.startswith(('mailto:', 'javascript:')):
                continue
            if self._is_internal_link(full_url):
                links.append(full_url)
        return links

    def crawl(self):
        """
        使用迭代方式（队列）爬取网页，并返回提取到的内容列表。
        """
        normalized_start_url = self._normalize_url(self.start_url)
        queue = deque([(normalized_start_url, 0)])
        self.visited_urls.add(normalized_start_url)
        
        collected_articles = []

        while queue:
            url, current_depth = queue.popleft()

            if current_depth > self.max_depth:
                continue

            logging.info(f"爬取中: {url} (深度: {current_depth})")
            
            html = self._fetch_page(url)
            if not html:
                continue

            article, new_links = self._process_page(url, html)
            if article:
                collected_articles.append(article)

            if current_depth < self.max_depth:
                for link in new_links:
                    normalized_link = self._normalize_url(link)
                    if normalized_link not in self.visited_urls:
                        self.visited_urls.add(normalized_link)
                        queue.append((normalized_link, current_depth + 1))
            
            time.sleep(self.delay)
            
        return collected_articles
