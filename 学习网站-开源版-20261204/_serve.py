# -*- coding: utf-8 -*-
"""本地启动学习网站（只用标准库，无需安装任何依赖）。

为什么需要它：
  浏览器的语音识别（Web Speech API）只在 https 或 http://localhost 下开放，
  直接双击 index.html（file://）会被浏览器禁用。用本脚本把文件夹当作本地
  网站跑起来，语音输入就能用；其余功能两种方式都正常。

用法：
  Windows       双击「开始使用-Windows.bat」
  macOS / Linux 终端执行 ./开始使用-Mac与Linux.sh
  也可以手动      python3 _serve.py
停止：
  关闭这个窗口，或在窗口里按 Ctrl+C。
"""
import http.server
import os
import socket
import socketserver
import sys
import threading
import webbrowser

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)


def free_port():
    """让系统分配一个空闲端口，避免撞端口。"""
    for _ in range(20):
        s = socket.socket()
        try:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
            s.close()
            return port
        except OSError:
            s.close()
    return 8000


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def guess_type(self, path):
        # 保证中文文件名与常见静态资源正确返回
        ext = os.path.splitext(path)[1].lower()
        table = {
            ".html": "text/html; charset=utf-8",
            ".htm": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "application/javascript; charset=utf-8",
            ".json": "application/json; charset=utf-8",
            ".svg": "image/svg+xml",
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".ico": "image/x-icon",
        }
        if ext in table:
            return table[ext]
        return super().guess_type(path)


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main():
    port = free_port()
    url = "http://127.0.0.1:%d/index.html" % port
    try:
        srv = Server(("127.0.0.1", port), Handler)
    except OSError as e:
        print("启动失败：%s" % e)
        print("请确认 127.0.0.1 未被安全软件拦截，或改用其他方式打开。")
        return 1

    print("=" * 56, flush=True)
    print(" 学习网站已启动（语音输入可用）", flush=True)
    print(" 地址：%s" % url, flush=True)
    print(" 请不要关闭这个窗口；关闭即停止。", flush=True)
    print("=" * 56, flush=True)

    if not os.environ.get("WB_NO_BROWSER"):
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()

    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止。")
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
