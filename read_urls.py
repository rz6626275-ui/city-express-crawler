#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
读取并打印urls.txt文件中的地址
"""

import sys
from pathlib import Path

# 将项目根目录添加到系统路径中
sys.path.append(str(Path(__file__).resolve().parent))

from config.config import URLS_FILE


def read_urls_from_file():
    """
    从文件中读取URL地址
    """
    if not URLS_FILE.exists():
        print(f"错误: 找不到URL文件 {URLS_FILE}")
        return []

    try:
        with open(URLS_FILE, 'r', encoding='utf-8') as f:
            urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        return urls
    except Exception as e:
        print(f"读取URL文件失败: {e}")
        return []


def main():
    """
    主函数：读取并打印URL地址
    """
    print("正在从文件中读取URL地址...")
    urls = read_urls_from_file()
    
    if not urls:
        print("未找到任何URL地址")
        return
    
    print(f"找到 {len(urls)} 个URL地址:")
    for i, url in enumerate(urls, 1):
        print(f"{i}. {url}")


if __name__ == '__main__':
    main()