# -*- coding: utf-8 -*-
"""把 index.html + css + js 打包成一个可直接拖到手机的 HTML 文件。
桌面端仍使用多文件的 index.html，本脚本只生成额外的单文件版本。
用法：python tools/build-single.py
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "英语网站-手机版.html"

html = (ROOT / "index.html").read_text(encoding="utf-8")
css = (ROOT / "css" / "style.css").read_text(encoding="utf-8")

css_tag = '<link rel="stylesheet" href="css/style.css">'
if css_tag not in html:
    raise SystemExit("找不到样式表引用，index.html 结构可能已改动")
html = html.replace(css_tag, "<style>\n" + css + "\n</style>")

for src in re.findall(r'<script src="(js/[^"]+)"></script>', html):
    code = (ROOT / src).read_text(encoding="utf-8")
    # 内联脚本里出现 </script 会提前闭合标签，做标准转义
    code = code.replace("</script", "<\\/script")
    html = html.replace(
        '<script src="%s"></script>' % src,
        "<script>\n" + code + "\n</script>",
    )

if re.search(r'src="js/', html):
    raise SystemExit("仍有未内联的脚本引用")

OUT.write_text(html, encoding="utf-8")
print("已生成:", OUT.name)
print("大小:", round(OUT.stat().st_size / 1024 / 1024, 2), "MB")
