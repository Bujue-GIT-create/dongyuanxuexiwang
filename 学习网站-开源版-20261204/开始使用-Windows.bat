@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
title 学习网站（本地服务）

set PY=
where python >nul 2>nul && set PY=python
if not defined PY where py >nul 2>nul && set PY=py
if not defined PY where python3 >nul 2>nul && set PY=python3

if not defined PY (
  echo.
  echo 没有找到 Python。
  echo.
  echo 你仍然可以直接双击 index.html 使用全部学习功能，不需要 Python。
  echo 这个脚本只是提供一个本地网址（部分浏览器功能在本地服务下更稳）。
  echo.
  echo 需要本地服务：安装 Python 3（https://www.python.org/downloads/）后再双击本文件。
  echo.
  pause
  exit /b 1
)

%PY% "%~dp0_serve.py"
if errorlevel 1 pause
