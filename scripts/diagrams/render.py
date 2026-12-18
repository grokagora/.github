"""Export the GitHub diagrams using the website's local artwork and typesetting."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[1] / 'assets'
ORIGIN = 'https://artwork.invalid/'
LAYOUTS = ((864, ''), (360, '-mobile'))


def checksum(path):
    return sha256(path.read_bytes()).hexdigest()


def render(public):
    sources = {}
    exports = {}

    def local(route):
        path = urlsplit(route.request.url).path.lstrip('/')
        if path == 'page':
            route.fulfill(content_type='text/html', body=html)
            return
        asset = (public / path).resolve()
        if not asset.is_relative_to(public) or not asset.is_file():
            raise ValueError(f'Unknown website asset {path}')
        sources[path] = checksum(asset)
        route.fulfill(path=asset)

    with sync_playwright() as pw, TemporaryDirectory() as work:
        browser = pw.webkit.launch()
        page = browser.new_page(device_scale_factor=2, reduced_motion='reduce')
        page.route('**/*', local)
        style, effect = HERE / 'workflow.css', HERE / 'effect.js'
        templates = [HERE / 'bot-teams.html', HERE / 'research-workflow.html']
        for template in templates:
            html = ('<!doctype html><html lang="en"><meta charset="utf-8">'
                    '<link rel="stylesheet" href="/brand.css">'
                    f'<style>{style.read_text()}</style><body>{template.read_text()}</body></html>')
            for width, suffix in LAYOUTS:
                name = template.stem + suffix + '.webp'
                page.set_viewport_size(dict(width=width, height=960))
                page.goto(ORIGIN + 'page')
                page.evaluate('Promise.all([...document.images].map(image => image.decode()))')
                page.evaluate('document.fonts.ready')
                page.evaluate(effect.read_text())
                if page.evaluate('document.documentElement.scrollWidth > innerWidth'):
                    raise ValueError(f'Overflow in {name}')
                png = Path(work) / 'diagram.png'
                page.locator('article').screenshot(path=png)
                target = ASSETS / name
                subprocess.run(['cwebp', '-quiet', '-q', '95', '-sharp_yuv', str(png), '-o', str(target)],
                               check=True)
                exports[name] = checksum(target)
                print(name, target.stat().st_size)
        browser.close()
    files = [style, effect, *templates]
    manifest = dict(templates={p.name: checksum(p) for p in files}, website=sources, exports=exports)
    (HERE / 'sources.json').write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('public', type=Path, help='Website public directory')
    render(parser.parse_args().public.resolve(strict=True))
