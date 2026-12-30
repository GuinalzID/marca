"""Confere links, URLs canônicas, aliases físicos e conteúdo de cada edição."""
from html.parser import HTMLParser
import json
from pathlib import Path
from zipfile import ZipFile

from catalogo import assets, origin, versions
from gerar import brands

root = Path('_site').resolve()


class Links(HTMLParser):
    def __init__(self, page, canonical):
        super().__init__()
        self.page = page
        self.canonical = canonical
        self.urls = set()
        self.canonicals = []
        self.feed(page.read_text(encoding='utf-8'))
        self.close()
        assert self.canonicals == [origin+canonical], page

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag not in ('a','link','img'):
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
    for number, commit in releases.items():
        version = f'v{number}'
        base = f'/{key}/{version}/'
        path = folder/version
        links = Links(path/'index.html', base)
        files = assets(key,name,commit)
        info = index['versoes'][version]
        assert info['base'] == origin+base
        assert info['arquivos'] == sorted([*files,'kit.zip'])
        assert {p.name for p in path.iterdir()} == set(files) | {'index.html','kit.zip'}
        with ZipFile(path/'kit.zip') as z:
            assert not z.testzip()
            assert sorted(z.namelist()) == sorted(name+'/'+rel for rel,_ in files.values())
            for slug, (rel, data) in files.items():
                assert (path/slug).read_bytes() == data == z.read(name+'/'+rel), slug
        for ext in ('png','svg'):
            for shape in ('simbolo','horizontal','vertical','avatar'):
                for tone in ('cor','inversa','cinza','preta','branca'):
                    assert f'{base}{shape}-{tone}.{ext}' in links.urls
        if number == max(releases):
            assert files == assets(key,name,None), f'Confira a versão publicada de {key}'
            aliases = {slug:rel for slug,(rel,_) in files.items()}
            aliases.update({'index.html':'index.html', 'kit.zip':name+'-Oficial.zip'})
            assert {p.name for p in (folder/'latest').iterdir()} == set(aliases)
            for slug,legacy in aliases.items():
                assert (path/slug).samefile(folder/'latest'/slug), slug
                assert (path/slug).samefile(folder/legacy), legacy
        print(key, version, len(files), 'arquivos + kit')


if __name__ == '__main__':
    Links(root/'index.html','/')
    for key,(name,*_) in brands.items():
        check(key,name,versions[key])
