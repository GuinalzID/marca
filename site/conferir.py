from pathlib import Path
from html.parser import HTMLParser
from zipfile import ZipFile

root = Path('_site').resolve()
class Links(HTMLParser):
    def handle_starttag(self, tag, attrs):
        if tag not in ('a', 'link', 'img') or dict(attrs).get('rel')=='canonical':
            return
        href = dict(attrs).get('href') or dict(attrs)['src']
        if href.startswith('#'):
            return
        path = (page.parent / href).resolve()
        if path.is_dir():
            path = path/'index.html'
        if not path.is_relative_to(root) or not path.is_file() or not path.stat().st_size:
            raise ValueError((page,href))

for page in root.rglob('*.html'):
    Links().feed(page.read_text(encoding='utf-8'))
for name in ['guinalz','guinalzid','compasso']:
    folder=root/name
    archive,=folder.glob('*.zip')
    with ZipFile(archive) as z:
        assert not z.testzip()
        assert len([f for f in z.namelist() if '/svg/' in f])==15
        assert len([f for f in z.namelist() if '/png/' in f])==15
        assert any(f.endswith('/manual.pdf') for f in z.namelist())
        for f in z.namelist():
            assert z.read(f)==(folder / f.split('/',1)[1]).read_bytes()
        print(name,len(z.namelist()))
