"""Render README.md through GitHub's Markdown API and screenshot it with headless Chrome.

Usage: python scripts/preview.py [out.png]
"""
import pathlib
import re
import subprocess
import sys
import tempfile

root = pathlib.Path(__file__).resolve().parent.parent
md = (root / "README.md").read_text(encoding="utf-8")
html = subprocess.run(["gh", "api", "markdown", "-f", f"text={md}", "-f", "mode=markdown"],
                      check=True, capture_output=True, text=True, encoding="utf-8").stdout
html = re.sub(r'src="(assets/[^"]+)"', lambda m: f'src="{(root / m.group(1)).as_uri()}"', html)
html = re.sub(r'srcset="(assets/[^"]+)"', lambda m: f'srcset="{(root / m.group(1)).as_uri()}"', html)
css = """body{margin:0;background:#0d1117;color:#f0f6fc;font:16px -apple-system,Segoe UI,sans-serif}
.md{width:880px;margin:0 auto;padding:24px 0}p{margin:0 0 16px}img{max-width:100%}a{color:#4493f8}"""
page = f'<html><head><style>{css}</style></head><body><div class="md">{html}</div></body></html>'
tmp = pathlib.Path(tempfile.gettempdir()) / "readme-preview.html"
tmp.write_text(page, encoding="utf-8")
out = str(pathlib.Path(sys.argv[1]).resolve()) if len(sys.argv) > 1 else str(pathlib.Path(tempfile.gettempdir()) / "readme-preview.png")
chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=912,3900",
                "--virtual-time-budget=5000", f"--screenshot={out}", tmp.as_uri()],
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(out)
