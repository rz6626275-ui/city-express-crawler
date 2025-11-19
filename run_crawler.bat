@echo off
chcp 65001 >nul
title City Express 爬虫程序

REM City Express 爬虫程序启动脚本
REM 双击此文件即可运行爬虫

echo ================================================
echo            City Express 爬虫程序
echo ================================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误：未找到Python，请先安装Python。
    echo 可以从 https://www.python.org 下载安装
    echo.
    pause
    exit /b 1
)

REM 显示当前Python版本
echo 使用Python版本：
python --version
echo.

REM 检查main.py文件是否存在
if not exist "main.py" (
    echo 错误：找不到main.py文件
    echo 请确保此脚本与main.py在同一目录下
    echo.
    pause
    exit /b 1
)

echo 开始运行爬虫程序...
echo ------------------------------------------------
echo.

REM 运行主程序
python main.py

REM 程序执行完毕后打开导出文件夹
set OUTPUT_DIR=%~dp0output
if exist "%OUTPUT_DIR%" (
    echo.
    echo 正在打开导出文件夹...
    explorer "%OUTPUT_DIR%"
) else (
    echo.
    echo 警告：导出文件夹不存在: %OUTPUT_DIR%
)

REM 显示程序结束信息
echo.
echo ------------------------------------------------
echo 程序执行完成
echo.

pause