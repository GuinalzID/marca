"""Confere links, URLs canônicas, aliases físicos e conteúdo de cada edição."""
from html.parser import HTMLParser
import json
from pathlib import Path
from zipfile import ZipFile

from catalogo import assets, origin, prepare, versions, widths
from gerar import brands

root = Path('_site').resolve()


class Links(HTMLParser):
    def __init__(self, page, canonical):
        super().__init__()
        self.page = page
        self.canonical = canonical
        self.urls = set()
        self.copies = []
        self.canonicals = []
        self.feed(page.read_text(encoding='utf-8'))
        self.close()
        assert self.canonicals == [origin+canonical], page

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag=='button' and 'data-url' in attrs:
            self.copies.append(attrs['data-url'])
        if tag not in ('a','link','img','script'):
            return
        href = attrs.get('href') or attrs['src']
        if attrs.get('rel') == 'canonical':
            self.canonicals.append(href)
            return
        if href.startswith('#'):
            return
        assert href.startswith('/') and not href.startswith('//'), href
        path = (root / href[1:]).resolve()
        if path.is_dir():
            path = path/'index.html'
        if not path.is_relative_to(root) or not path.is_file() or not path.stat().st_size:
            raise ValueError((self.page,href))
        if 'download' in attrs:
            assert href.startswith(self.canonical), href
        self.urls.add(href)


def check(key, name, releases):
    folder = root/key
    index = json.loads((folder/'versoes.json').read_text(encoding='utf-8'))
    assert index['latest'] == f'v{max(releases)}'
    assert set(index['versoes']) == {f'v{n}' for n in releases}
    for number, commit in sorted(releases.items(),reverse=True):
        version = f'v{number}'
        base = f'/{key}/{version}/'
        path = folder/version
        links = Links(path/'index.html', base)
        files = assets(key,name,commit)
        if number==max(releases):
            assert files == assets(key,name,None), f'Confira a versão publicada de {key}'
        names,groups = prepare(files)
        if number==max(releases):
            latest=names
        info = index['versoes'][version]
        assert info['base'] == origin+base
        assert info['arquivos'] == sorted(names.values())
        assert all(base+slug in links.urls for slug in names.values())
        expected = [origin+base+slug for slug in names.values()]
        expected += [f'{origin}/{key}/latest/{latest[f]}' for f in names if f in latest]
        assert sorted(links.copies)==sorted(expected), key
        for stem,sizes in groups.items():
            required = (16,24,32,48,64) if stem=='favicon' else widths
            assert set(required) <= {w for w,h in sizes},stem
            for size,pair in sizes.items():
                assert set(pair)=={'png','webp'}
                for identifier in pair.values():
                    assert f'{size[0]}x{size[1]}' in names[identifier]
        with ZipFile(path/'kit.zip') as z:
            assert not z.testzip()
            assert sorted(z.namelist()) == sorted(name+'/'+rel for rel,_ in files.values())
            for filename, (rel, data) in files.items():
                assert (path/names[filename]).read_bytes() == data == z.read(name+'/'+rel), filename
        published = set(names.values()) | {'index.html'}
        for identifier, canonical in names.items():
            if '@' not in identifier and identifier.endswith(('.svg','.png')):
                published.add(identifier)
                assert (path/identifier).samefile(path/canonical)
        assert {p.name for p in path.iterdir()}==published
        if number == max(releases):
            assert {p.name for p in (folder/'latest').iterdir()}==published
            for file in published:
                assert (path/file).samefile(folder/'latest'/file),file
            for filename,(rel,_) in files.items():
                if '@' not in filename:
                    assert (path/names[filename]).samefile(folder/rel)
            assert (path/'kit.zip').samefile(folder/(name+'-Oficial.zip'))
            assert (path/'index.html').samefile(folder/'index.html')
        print(key,version,len(files),'arquivos + kit')


if __name__ == '__main__':
    Links(root/'index.html','/')
    for key,(name,*_) in brands.items():
        check(key,name,versions[key])
