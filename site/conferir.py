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
    archive,=folder.glob('*-Oficial.zip')
    brand=archive.stem.removesuffix('-Oficial')
    with ZipFile(archive) as z:
        assert not z.testzip()
        html=(folder/'index.html').read_text(encoding='utf-8')
        for ext in ['svg','png']:
            assert len([f for f in z.namelist() if f'/{ext}/' in f])==20
            for tone in ['cor','inversa','cinza','preta','branca']:
                rel=f'{ext}/avatar-{tone}.{ext}'
                assert f'href="{rel}"' in html, rel
                assert f'{brand}/{rel}' in z.namelist(), rel
        assert any(f.endswith('/manual.pdf') for f in z.namelist())
        for f in z.namelist():
            assert z.read(f)==(folder / f.split('/',1)[1]).read_bytes()
        print(name,len(z.namelist()))
