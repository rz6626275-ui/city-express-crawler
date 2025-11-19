#!/bin/bash

# City Express 爬虫程序启动脚本
# 双击此文件即可运行爬虫

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 设置终端标题
echo -ne "\033]0;City Express 爬虫运行中\007"

# 显示程序信息
echo "================================================"
echo "           City Express 爬虫程序"
echo "================================================"
echo ""

# 检查Python3是否安装
if ! command -v python3 &> /dev/null; then
    echo "错误：未找到python3，请先安装Python 3。"
    echo "可以从 https://www.python.org 下载安装"
    echo ""
    echo "按任意键退出..."
    read -n 1
    exit 1
fi

# 检查是否在虚拟环境中
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "警告：未检测到虚拟环境"
    echo "建议使用虚拟环境来运行此程序"
    echo ""
fi

# 显示当前Python版本
echo "使用Python版本：$(python3 --version)"
echo ""

# 检查依赖文件是否存在
if [[ ! -f "main.py" ]]; then
    echo "错误：找不到main.py文件"
    echo "请确保此脚本与main.py在同一目录下"
    echo ""
    echo "按任意键退出..."
    read -n 1
    exit 1
fi

echo "开始运行爬虫程序..."
echo "------------------------------------------------"
echo ""

# 运行主程序
python3 main.py

# 程序执行完毕后打开导出文件夹
OUTPUT_DIR="$SCRIPT_DIR/output"
if [[ -d "$OUTPUT_DIR" ]]; then
    echo ""
    echo "正在打开导出文件夹..."
    open "$OUTPUT_DIR"
else
    echo ""
    echo "警告：导出文件夹不存在: $OUTPUT_DIR"
fi

# 显示程序结束信息
echo ""
echo "------------------------------------------------"
echo "程序执行完成"
echo ""

# 等待用户按键退出
echo "按任意键关闭窗口..."
read -n 1