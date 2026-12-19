"""Capture a local studio folder using a temporary loopback server."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_utils import serve

parser = argparse.ArgumentParser()
parser.add_argument('site', type=Path)
parser.add_argument('shots', type=Path)
parser.add_argument('--chrome', default='/usr/bin/chromium')
parser.add_argument('--full', action='store_true')
parser.add_argument('--dialog', action='store_true')
parser.add_argument('--outfit',choices=['berry','daisy'],default='berry')
parser.add_argument('--widths', nargs='+', type=int, default=[1440, 1024, 390])
args = parser.parse_args()
args.shots.mkdir(exist_ok=True, parents=True)
with serve(args.site) as url, sync_playwright() as p:
    browser = p.chromium.launch(executable_path=args.chrome, headless=True, args=['--disable-dev-shm-usage'])
    page = browser.new_page(device_scale_factor=1)
    page.on('pageerror', lambda e: print('error', e))
    page.on('console', lambda msg: print(msg.text) if msg.type == 'error' else None)
    page.goto(url+'?outfit='+args.outfit)
    page.wait_for_function("document.querySelectorAll('.card').length === 32")
    page.wait_for_function("document.querySelector('#hello').hidden")
    for w in args.widths:
        h = 875 if w>640 else 844
        page.set_viewport_size({'width':w,'height':h})
        page.wait_for_timeout(250)
        print(w, page.evaluate('''() => ({page: document.body.scrollWidth,
              cards: document.querySelector('.card').getBoundingClientRect().height,
              hero: document.querySelector('.hero').getBoundingClientRect().height})'''))
        page.screenshot(path=args.shots/f'view-{w}.png',full_page=args.full,animations='disabled')
        if args.dialog:
            page.locator('.card').nth(1).click()
            page.wait_for_function("!document.querySelector('#loop').hidden")
            if page.locator('#show-pin').get_attribute('aria-pressed')!='true':
                page.locator('#show-pin').click()
            page.screenshot(path=args.shots/f'dialog-{w}.png',animations='disabled')
            page.keyboard.press('Escape')
            page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
    browser.close()
