import sys
from playwright.sync_api import sync_playwright
def render(html_path, out, w, h, scale=1):
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={'width':w,'height':h}, device_scale_factor=scale)
        pg.goto('file://'+html_path); pg.wait_for_timeout(400); pg.screenshot(path=out, omit_background=True); b.close()
if __name__=='__main__':
    render(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]) if len(sys.argv)>5 else 1)
