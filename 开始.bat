@echo off
chcp 65001 >nul
echo ========================================
echo  佛山职能平台管理工具
echo  珠江啤酒佛山地区销售绩效管理系统
echo ========================================
echo.

REM 设置Python路径
set PYTHON_PATH="C:\Users\41921\AppData\Local\Programs\Python\Python312\python.exe"

REM 设置工作目录为脚本所在目录
cd /d "%~dp0"

REM 直接处理数据并生成日报表
echo 正在处理数据并生成日报表...
%PYTHON_PATH% src/main.py all daily

echo.
echo ========================================
echo  操作完成！
echo ========================================
echo.
echo 报表已生成：
echo - Excel报表: reports\ 目录
echo - HTML看板: reports\ 目录
echo.
echo 请按任意键关闭窗口...
pause
