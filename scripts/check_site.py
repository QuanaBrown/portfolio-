"""Validate local navigation and core page structure without external dependencies."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = [], set()
        self.h1 = self.title = self.main = 0

    def handle_starttag(self, tag, attributes):
        values = dict(attributes)
        if values.get('id'):
            self.ids.add(values['id'])
        if tag in {'a', 'link'} and values.get('href'):
            self.links.append(values['href'])
        if tag in {'img', 'script'} and values.get('src'):
            self.links.append(values['src'])
        if tag in {'h1', 'title', 'main'}:
            setattr(self, tag, getattr(self, tag) + 1)


pages = {}
for path in ROOT.rglob('*.html'):
    page = Page()
    page.feed(path.read_text())
    pages[path.resolve()] = page

errors = []
for path, page in pages.items():
    if (page.h1, page.title, page.main) != (1, 1, 1):
        errors.append(f'{path.name}: expected one h1, title and main')
    for link in page.links:
        parsed = urlsplit(link)
        if parsed.scheme or parsed.netloc:
            continue
        target = (path.parent / unquote(parsed.path)).resolve() if parsed.path else path
        if not target.is_file():
            errors.append(f'{path.name}: missing file {link}')
        elif parsed.fragment and target in pages and parsed.fragment not in pages[target].ids:
            errors.append(f'{path.name}: missing anchor {link}')

if errors:
    raise SystemExit('\n'.join(errors))
print(f'PASS: {len(pages)} pages; local files, anchors and document landmarks validated')
