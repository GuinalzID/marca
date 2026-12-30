"""Versões de identidade e nomes públicos, independentes da organização dos kits."""
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

origin = 'https://marca.guinalz.com'
initial = '71451d28547bdf56bd257b1ce9ed5368a8374d98'
# Acrescente uma entrada por nova identidade aprovada. Nunca reutilize um número.
versions = {
    'guinalz': {1: initial},
    'guinalzid': {1: initial},
    'compasso': {1: initial},
}
variants = {'cor':'Colorida','inversa':'Inversa','preta':'Preta','branca':'Branca','cinza':'Cinza'}


@lru_cache(maxsize=1)
def snapshot(commit):
    if not re.fullmatch('[0-9a-f]{40}', commit):
        raise ValueError(commit)
    data = subprocess.check_output(['git', 'archive', '--format=zip', commit, 'oficial'])
    return ZipFile(BytesIO(data))


def assets(key, name, commit):
    """Retorna nome canônico -> (caminho no kit e no site antigo, conteúdo)."""
    compass = key == 'compasso'
    base = 'oficial/compasso/' if compass else 'oficial/'
    icon = 'web/' if compass else f'web/{key}/'
    model = 'compasso' if compass else 'guinalz'
    files = {}

    def add(slug, rel, source=None):
        path = base + (source or rel)
        if commit is None:  # Prévia local antes da aprovação.
            if Path(path).is_symlink():
                raise ValueError(path)
            data = Path(path).read_bytes()
        else:
            data = snapshot(commit).read(path)
        if slug in files or not data or not re.fullmatch('[a-z0-9-]+[.][a-z0-9]+', slug):
            raise ValueError(slug)
        files[slug] = (rel, data)

    stems = {'simbolo':'simbolo', 'avatar':'avatar', 'horizontal':key,
             'vertical':'vertical' if compass else key+'-vertical'}
    for shape, stem in stems.items():
        for tone in variants:
            for ext in ('svg','png'):
                add(f'{shape}-{tone}.{ext}', f'{ext}/{stem}-{tone}.{ext}')
    icons = ['app.svg','favicon.ico','favicon.svg']
    icons += [f'favicon-{size}.png' for size in (16,24,32,48,64)]
    icons += [f'app-{size}.png' for size in (180,192,512,1024)]
    for filename in icons:
        add(filename, 'web/'+filename, icon+filename)
    add('marca.css', f'web/{model}.css')
    for filename in ['OFL.txt'] + (['fraunces.woff2','paleta.css'] if compass else ['plus-jakarta-sans.woff2']):
        add(filename.lower(), 'web/'+filename)
    add('relevo.glb', f'3d/{model}.glb')
    add('relevo.png', '3d/vista.png')
    if commit is not None or Path(base+name+'.pdf').is_file():
        add('manual.pdf', 'manual.pdf', name+'.pdf')
    return files


def kit(name, files):
    stream = BytesIO()
    with ZipFile(stream,'w') as archive:
        for rel, data in sorted(files.values()):
            # ZipInfo fixa a data, evitando alterações do kit a cada publicação.
            archive.writestr(ZipInfo(name+'/'+rel), data, compress_type=ZIP_DEFLATED)
    return stream.getvalue()


class Publisher:
    """Um único arquivo físico em _site para todos os caminhos de cada conteúdo."""
    def __init__(self, root):
        self.root = root
        self.sources = {}
        self.paths = set()

    def put(self, rel, data):
        target = self.root / rel
        if target in self.paths:
            raise ValueError(f'URL duplicada: {rel}')
        self.paths.add(target)
        target.parent.mkdir(exist_ok=True, parents=True)
        # Desvincule a saída anterior antes de gravar, inclusive em builds repetidos.
        target.unlink(missing_ok=True)
        digest = sha256(data).digest()
        if digest in self.sources:
            target.hardlink_to(self.sources[digest])
        else:
            target.write_bytes(data)
            self.sources[digest] = target

    def release(self, key, version, name, files, html, current):
        entries = dict(files)
        entries['kit.zip'] = (name+'-Oficial.zip', kit(name, files))
        entries['index.html'] = ('index.html', html.encode())
        for slug, (legacy, data) in entries.items():
            self.put(f'{key}/{version}/{slug}', data)
            if current:
                self.put(f'{key}/latest/{slug}', data)
                self.put(f'{key}/{legacy}', data)
