"""HTML の一覧のスクリーンショットを撮る（README 用）。Playwright の ヘッドレス ブラウザを使う。"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

src = Path(sys.argv[1] if len(sys.argv) > 1 else "sample_output/triage.html").resolve()
out = Path(sys.argv[2] if len(sys.argv) > 2 else "docs/triage.png")
with sync_playwright() as p:
    try:
        b = p.chromium.launch()                    # Playwright の Chromium
    except Exception:
        b = p.chromium.launch(channel="msedge")    # 無ければ Edge をヘッドレスで（新しい一時プロフィール）
    page = b.new_page(viewport={"width": 1400, "height": 900})
    page.goto(src.as_uri())
    page.evaluate("document.querySelectorAll('details').forEach((d,i)=>{ if(i==7) d.open=true })")  # 1つの下書きだけ開く
    page.screenshot(path=str(out), full_page=True)
    b.close()
