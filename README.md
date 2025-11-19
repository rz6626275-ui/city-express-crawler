# City Express 新闻爬虫系统

一个专门用于抓取杭州都市快报网站新闻内容的Python爬虫项目，支持并发处理、内容去重和动态配置。

## 🚀 项目特色

- **并发执行**: 使用线程池并发处理多个URL，提高爬取效率。
- **内容去重**: 通过计算内容的MD5哈希值，有效避免重复存储。
- **动态配置**: 核心参数（如并发数、URL列表、输出目录）均可通过配置文件修改。
- **智能内容提取**: 自动尝试多种CSS选择器定位正文，并过滤广告、评论等无关区域。
- **自动编码识别**: 支持UTF-8、GBK等多种编码，确保内容正确解析。
- **结构化存储**: 爬取结果按年月自动创建目录，并保存为Markdown文件。

## 📁 项目结构

```
City Express/
├── config/                    # 配置文件目录
│   ├── __init__.py           # 包初始化文件
│   ├── config.py             # 核心配置参数
│   └── urls.txt              # 待爬取URL列表
├── src/                      # 源代码目录
│   ├── __init__.py           # 包初始化文件
│   └── web_crawler.py        # 核心爬虫逻辑
├── output/                   # 数据输出目录 (自动生成)
│   ├── 2023/
│   ├── 2024/
│   └── 2025XX/               # 按年月组织的文件夹
├── logs/                     # 日志文件目录 (自动生成)
│   └── crawler.log
├── .env.example              # 环境变量配置示例文件
├── .gitignore                # Git忽略文件
├── main.py                   # 主程序入口
├── read_urls.py              # URL列表读取工具
├── requirements.txt          # 项目依赖
└── README.md                 # 项目说明文档
```

## 🛠️ 环境准备

### 1. 安装Python依赖

```bash
pip install -r requirements.txt
```

### 2. 依赖包说明

- `requests`: 用于发送HTTP请求。
- `beautifulsoup4`: 用于解析HTML文档。
- `html2text`: 用于将HTML内容转换为Markdown格式。
- `python-dotenv`: 用于从.env文件加载环境变量。

## 🎯 使用方法

1.  **配置URL**: 在 `config/urls.txt` 文件中添加一个或多个起始URL，每行一个。文件中已包含一个示例URL可供参考。
2.  **环境变量配置**（可选）: 复制 `.env.example` 文件为 `.env` 并修改其中的配置值。
3.  **启动爬虫**: 运行主程序。
    ```bash
    python main.py
    ```
4.  **查看结果**: 爬取的内容将保存在 `output` 目录下，日志信息保存在 `logs/crawler.log` 中。
5.  **查看URL列表**: 可以使用辅助工具查看当前配置的URL列表。
    ```bash
    python read_urls.py
    ```

## ⚙️ 配置说明

所有核心配置均在 `config/config.py` 文件中定义，也可以通过环境变量或 `.env` 文件覆盖默认值：

- `MAX_WORKERS`: 并发执行的最大线程数，默认为10。
- `DEFAULT_MAX_DEPTH`: 从起始URL开始爬取的最大深度，默认为2。
- `DEFAULT_DELAY`: 每次请求之间的延迟（秒），默认为0.1。
- `DEFAULT_TIMEOUT`: HTTP请求超时时间（秒），默认为10。
- `USER_AGENT`: HTTP请求使用的User-Agent头，默认为Chrome浏览器。

## 🔧 核心功能实现

### 内容去重

本爬虫采用**内容哈希去重**机制。
- 在提取一篇文章的正文后，会计算其内容的MD5哈希值。
- 只有当该哈希值是首次出现时，文章才会被保存。
- 这种方法能精确识别完全相同的内容，避免因标题或URL不同而导致的重复存储。

### 内容提取与过滤

- **提取**: 程序会依次尝试 `CONTENT_SELECTORS` 列表中的CSS选择器，直到成功匹配到页面主要内容区域。
- **过滤**: 匹配到主要内容后，会进一步移除其中符合 `AD_SELECTORS` 规则的元素，如广告、侧边栏、评论区和页脚，以保证最终输出内容的纯净。

## 📊 输出格式

爬取的内容以Markdown格式保存，文件命名和存储结构如下：
- **路径**: `output/YYYYMM/YYYYMMDD.md`
- **示例**: `output/202507/20250711.md`

每个Markdown文件包含：
- 爬取的起始链接。
- 从该链接及其子页面中提取的所有文章，每篇文章包含标题和正文。

## 🚨 注意事项

1.  **遵守规则**: 请遵守目标网站的`robots.txt`协议和使用条款。本项目仅供学习和技术研究使用。
2.  **请求频率**: 合理设置`DEFAULT_DELAY`和`MAX_WORKERS`，避免对目标服务器造成过大压力。
3.  **网络环境**: 爬取过程需要稳定的网络连接。
4.  **磁盘空间**: 大规模爬取前，请确保有足够的磁盘空间用于存放输出文件和日志。

## 🧹 Git 版本控制说明

### 已清理的冗余文件
已从项目中清理以下冗余文件:
- `.DS_Store` 文件:macOS系统生成的隐藏文件
- `__pycache__` 目录:Python运行时生成的缓存目录

### Git 忽略项目
为保持仓库整洁,以下文件和目录已通过 `.gitignore` 排除在版本控制之外:

**输出和日志**:
- `output/` - 爬取的新闻内容输出目录
- `logs/` - 运行日志文件目录
- `*.md` - 所有 Markdown 文件(README.md 和 optimization_plan.md 除外)

**Python 相关**:
- `__pycache__/` - Python 字节码缓存
- `*.pyc`, `*.pyo` - 编译的 Python 文件
- `venv/`, `env/` - 虚拟环境目录

**环境配置**:
- `.env` - 环境变量配置文件(包含敏感信息)
- `.env.example` 已保留作为配置模板

**系统文件**:
- `.DS_Store` - macOS 系统文件
- `Thumbs.db` - Windows 缩略图缓存

---

**最后更新**: 2025年11月19日