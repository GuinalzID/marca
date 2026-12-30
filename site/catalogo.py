"""Versões de identidade e nomes públicos, independentes da organização dos kits."""
from base64 import b64decode, b64encode
from functools import lru_cache
import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import struct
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
shapes = {'horizontal':'logotipo-horizontal', 'vertical':'logotipo-vertical',
          'simbolo':'logomarca', 'avatar':'avatar'}
tones = {'cor':'original', 'inversa':'original-invertido', 'preta':'bitonal',
         'branca':'bitonal-invertido', 'cinza':'cinza', 'cinza-inversa':'cinza-invertido'}


def dimensions(ext, data):
    if ext == 'png' and data.startswith(b'\x89PNG\r\n\x1a\n') and data[12:16] == b'IHDR':
        return struct.unpack_from('>II', data, 16)
    if ext in ('gif','webp'):
        info = json.loads(subprocess.check_output(['node','site/exportar.mjs','--metadata'], input=data))
        if info['format']==ext and info.get('pages',1)>1:
            return info['width'], info['height']
    raise ValueError(f'Cabeçalho inválido para {ext}')


def slug(filename, size=None, animated=False):
    stem, ext = filename.rsplit('.', 1)
    shape, _, tone = stem.partition('-')
    if shape in ('app','favicon'):
        prefix = 'icone' if shape == 'app' else shape
        return f'{prefix}-{size[0]}x{size[1]}.{ext}' if size else f'{prefix}.{ext}'
    if shape not in shapes:
        return filename
    prefix = shapes[shape]
    if ext != 'svg':
        width,height = size
        if not width or not height:
            raise ValueError(filename)
        if shape in ('simbolo','avatar'):
            if width != height:
                raise ValueError(f'Formato não quadrado: {filename}')
            prefix += '-quadrado'
        prefix += f'-{width}x{height}'
    motion = '-animado' if animated else ''
    return f'{prefix}-{tones[tone]}{motion}.{ext}'


widths = (64,96,128,180,192,256,384,512,1024)
favicon_widths = (16,24,32,48,64,96,128,192,256,512)


def prepare(files):
    """Acrescenta os formatos derivados ao kit e associa cada peça às suas medidas."""
    names = {'kit.zip':'kit.zip'}
    groups = {}
    jobs = {}
    for filename, (_, data) in files.items():
        stem,ext = filename.rsplit('.',1)
        shape = stem.split('-')[0]
        if shape not in (*shapes,'app','favicon') or ext in ('svg','ico'):
            names[filename] = slug(filename)
            continue
        size = dimensions(ext,data)
        names[filename] = slug(filename,size,animated=ext in ('gif','webp'))
        if ext != 'png':
            continue
        group = shape if shape in ('app','favicon') else stem
        job = jobs.setdefault(group, {'stem':group, 'originals':{}})
        job['originals'][size[0]] = {'data':b64encode(data).decode(), 'id':filename}
        groups.setdefault(group,{}).setdefault(size,{})['png'] = filename
    for group,job in jobs.items():
        originals = job['originals']
        if group == 'favicon':
            job['source'] = b64encode(files['favicon.svg'][1]).decode()
            sizes = favicon_widths
        else:
            job['source'] = originals[max(originals)]['data']
            sizes = widths
        job['widths'] = sorted(set(sizes) | set(originals))
    rendered = render(json.dumps(list(jobs.values())).encode())
    for filename,(w,h,encoded) in rendered.items():
        group = filename.split('@')[0]
        ext = filename.split('.')[-1]
        public = slug(f'{group}.{ext}',(w,h))
        files[filename] = ('resolucoes/'+public,b64decode(encoded))
        names[filename] = public
        groups[group].setdefault((w,h),{})[ext] = filename
    if len(set(names.values())) != len(names):
        raise ValueError('Nomes canônicos duplicados')
    return names,groups


@lru_cache(maxsize=4)
def render(payload):
    data = subprocess.check_output(['node','site/exportar.mjs'],input=payload)
    return json.loads(data)


@lru_cache(maxsize=1)
def snapshot(commit):
    if not re.fullmatch('[0-9a-f]{40}', commit):
        raise ValueError(commit)
    data = subprocess.check_output(['git', 'archive', '--format=zip', commit, 'oficial'])
    return ZipFile(BytesIO(data))


def assets(key, name, commit):
    """Retorna identificador da peça -> (caminho no kit e no site antigo, conteúdo)."""
    compass = key == 'compasso'
    base = 'oficial/compasso/' if compass else 'oficial/'
    icon = 'web/' if compass else f'web/{key}/'
    model = 'compasso' if compass else 'guinalz'
    files = {}

    def add(slug, rel, source=None, optional=False):
        path = base + (source or rel)
        if optional and not (Path(path).is_file() if commit is None else path in snapshot(commit).NameToInfo):
            return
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
        for tone in tones:
            for ext in ('svg','png'):
                add(f'{shape}-{tone}.{ext}', f'{ext}/{stem}-{tone}.{ext}', optional=tone not in variants)
            for ext in ('webp','gif'):
                filename = f'{shape}-{tone}.{ext}'
                add(filename, f'animacoes/{filename}', f'animacoes/{key}/{filename}', optional=True)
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

    def release(self, key, version, name, files, names, html, current):
        entries = dict(files)
        entries['kit.zip'] = (name+'-Oficial.zip', kit(name, files))
        entries['index.html'] = ('index.html', html.encode())
        for filename, (legacy, data) in entries.items():
            public = names.get(filename, filename)
            paths = [public]
            if public != filename and '@' not in filename and filename.endswith(('.svg','.png')):
                paths.append(filename)  # URLs publicadas antes da padronização.
            for path in paths:
                self.put(f'{key}/{version}/{path}', data)
                if current:
                    self.put(f'{key}/latest/{path}', data)
            if current and '@' not in filename:
                self.put(f'{key}/{legacy}', data)
