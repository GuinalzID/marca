"""Gera somente os recursos públicos incluídos no catálogo."""
from pathlib import Path
import json
import sys
from catalogo import Publisher, assets, origin, prepare, slug, variants, versions

brands = {
    'guinalz': ('Guinalz', 'Holding', 'O corte de 45° sugere a diagonal do z na curva do G. O triângulo arredondado completa o canto e permanece separado mesmo em uma tinta.'),
    'guinalzid': ('GuinalzID', 'Identidade e acesso', 'A assinatura compartilha a Vértice com a Guinalz. Escreva GuinalzID junto, com ID em maiúsculas. O ícone do aplicativo usa fundo azul-noite.'),
    'compasso': ('Compasso', 'Gestão de assinaturas', 'Os arcos formam a inicial do nome. O ponto abóbora indica a próxima data e tem posição fixa. Não o desloque para representar progresso ou pagamento.'),
}
def page(key,body,canonical='/'):
    name = brands[key][0] if key else 'Guinalz'
    links = ''
    for brand,(label,*_) in brands.items():
        current = 'aria-current="page"' if key==brand else ''
        links += f'<a {current} href="/{brand}/latest/">{label}</a>'
    return f"""<!doctype html><html lang="pt-BR"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} · Identidade visual</title>
<meta name="description" content="Manual de identidade visual, paleta e arquivos oficiais de {name}. Logotipos e assinaturas em SVG, PNG e 3D.">
<link rel="canonical" href="{origin}{canonical}">
<link rel="icon" href="/{key or 'guinalz'}/latest/favicon.svg">
<link rel="stylesheet" href="/guinalz/latest/marca.css">
<link rel="stylesheet" href="/site.css">
</head><body>
<header><div class="wrap"><a class="mark" href="/"><img width="34" height="34" src="/guinalz/latest/{slug('simbolo-cor.svg')}" alt="Guinalz"> Central de marcas</a>
<nav aria-label="Manuais">{links}</nav></div></header>
<main class="wrap">{body}</main>
<footer class="wrap"><a href="/">Central de marcas Guinalz</a><a href="#top">Voltar ao topo ↑</a></footer>
</body></html>"""

def guide_page(key,version,available,names,latest,groups):
    name,role,intro=brands[key]
    compass=key=='compasso'
    base=f'/{key}/{version}/'
    choices=''.join(f'<a href="/{key}/{v}/">{v}</a>' for v in reversed(available))
    def copy_button(path, tag, description):
        label=f'Copiar URL {tag} de {description}'
        return f'<button type="button" data-url="{origin}{path}" aria-label="{label}" title="{label}">{tag}</button>'

    def row(filename,label,description='',download=True):
        if filename not in names:
            return ''
        path=base+names[filename]
        description=description or label
        attr='download' if download else ''
        if filename=='kit.zip':
            attr=f'download="{name}-{version}.zip"'
        fixed=copy_button(path,version,description)
        current=copy_button(f'/{key}/latest/{latest[filename]}','latest',description) if filename in latest else ''
        action='Baixar' if download else 'Abrir'
        return f"""<div class="file"><a {attr} href="{path}" aria-label="{action} {description}">{label}</a>
        <span class="copy">{fixed}{current}</span></div>"""

    def resolutions(stem,desc,default=None):
        options=panels=''
        sizes=groups.get(stem,{})
        if not sizes:
            return ''
        for (w,h),formats in sorted(sizes.items(),reverse=True):
            size=f'{w} × {h} px'
            selected=' selected' if w==default else ''
            options+=f'<option{selected}>{size}</option>'
            rows=''.join(row(formats[ext],ext.upper(),f'{desc} {size} {ext.upper()}') for ext in ('png','webp'))
            panels+=f'<div class="formats"><small>{size}</small>{rows}</div>'
        return f'<div class="sizes"><select hidden aria-label="Resolução de {desc}">{options}</select>{panels}</div>'

    def figure(shape,label,tone):
        stem=shape+'-'+tone
        title=variants.get(tone,'Cinza invertida')
        caption=title if shape=='avatar' else label
        dark=' dark' if shape!='avatar' and tone in ('inversa','branca','cinza-inversa') else ''
        desc=f'{label} · versão {title.lower()}'
        formats=[ext for ext in ('svg','png','webp','gif') if f'{stem}.{ext}' in names]
        if not formats:
            return ''
        rows=row(stem+'.svg','SVG',desc+' SVG') + resolutions(stem,desc)
        for ext in ('webp','gif'):
            rows+=row(stem+'.'+ext,ext.upper()+' animado',desc+' '+ext.upper()+' animado')
        preview=names[f'{stem}.{formats[0]}']
        return f"""<figure><div class="sample{dark}"><img alt="{name} · {desc}" src="{base}{preview}"></div>
            <figcaption><b>{caption}</b>{rows}</figcaption></figure>"""

    samples=''
    for tone,title in (variants | {'cinza-inversa':'Cinza invertida'}).items():
        figures=''.join(figure(shape,label,tone) for shape,label in [
            ('simbolo','Símbolo'),('horizontal','Horizontal'),('vertical','Vertical')])
        if figures:
            samples+=f'<section class="version"><h3>{title}</h3><div class="trio">{figures}</div></section>'
    avatars=''.join(figure('avatar','Avatar',tone) for tone in ['cor','inversa','cinza','cinza-inversa','preta','branca'])
    extras=''.join(row(f,f,download=f not in ('ofl.txt','relevo.png')) for f in
                   ('marca.css','paleta.css','fraunces.woff2','plus-jakarta-sans.woff2','ofl.txt','relevo.png','relevo.glb'))
    snippet=f"""&lt;link rel="icon" href="{origin}{base}favicon.ico"&gt;
&lt;link rel="icon" type="image/svg+xml" href="{origin}{base}favicon.svg"&gt;
&lt;link rel="icon" type="image/png" sizes="48x48" href="{origin}{base}favicon-48x48.png"&gt;
&lt;link rel="apple-touch-icon" sizes="180x180" href="{origin}{base}icone-180x180.png"&gt;
&lt;meta property="og:image" content="{origin}{base}avatar-quadrado-1024x1024-original.png"&gt;"""
    palette={'Azul':'#1F67B0','Azul-noite':'#102944','Abóbora':'#FF7518','Céu':'#8DC7FF' if compass else '#73B8FF','Gelo':'#EDF5FE' if compass else '#EDF4FA'}
    if not compass:
        palette['Sol']='#FFCF40'
    else:
        palette['Branco']='#FFFFFF'
    chips=''.join(f'<div><i style="background:{hexcode}"></i><b>{label}</b>{hexcode}</div>' for label,hexcode in palette.items())
    font='Fraunces 620' if compass else 'Plus Jakarta Sans 710'
    minimum='Abaixo de 32 px de altura, use apenas o símbolo.' if compass else 'Use pelo menos 28 px de altura na horizontal e 72 px na vertical. Abaixo desses tamanhos, use o símbolo.'
    detail='Botão azul com texto branco no tema claro. No escuro, use azul-céu com texto azul-noite.' if compass else 'Mantenha o intervalo de 0,22 H entre símbolo e nome. O aplicativo usa fundo '+('azul.' if key=='guinalz' else 'azul-noite.')
    guide=f"""<section class="guide"><div class="intro"><div>
    <p class="eyebrow">{role}　 /　 {'01' if compass else 'Vértice'}</p>
    <h1>{name}</h1><p>{intro}</p>
    <div class="documents">{row('manual.pdf','Abrir manual PDF',download=False)}{row('kit.zip','Baixar kit ZIP')}</div>
    <div class="actions"><a href="#arquivos">Logotipos</a><a href="#avatares">Avatares</a><a href="#web">Favicon e ícones</a></div></div>
    <div class="showcase"><img src="{base}{names['horizontal-cor.svg']}" alt="Assinatura oficial {name}"></div></div>
    <aside class="editions" aria-label="Versões da identidade">
    <div><b>Identidade {version}</b>{choices}<a href="/{key}/latest/">latest</a><a href="/{key}/versoes.json">Catálogo JSON</a></div>
    <p>Ao lado de cada arquivo, copie a URL de <strong>{version}</strong> para fixar a versão ou de <strong>latest</strong> para acompanhar a mais recente.</p></aside>
    <h2>Aplicação da marca</h2><div class="rules">
    <div><h3>Área livre</h3><p>Considere H a altura do símbolo. Deixe H/4 nos quatro lados, a partir do desenho. Preserve as proporções.</p></div>
    <div><h3>Redução</h3><p>{minimum} Use o favicon a partir de 16 px.</p></div>
    <div><h3>{font}</h3><p>A assinatura tem ajustes próprios. Use o vetor em curvas para manter os detalhes. Nunca redigite o nome para reproduzi-la.</p></div></div>
    <h2>Paleta</h2><div class="chips">{chips}</div>
    <p>{detail} Reserve o abóbora para destaques. Evite usá-lo em textos sobre branco.</p></section>
    <section id="arquivos"><h2>Logotipo e logomarca</h2><p>Use a colorida sobre branco e a inversa sobre azul-noite. Em uma tinta, escolha a preta ou a branca. A cinza admite retícula.</p>
    {samples}</section>
    <section id="avatares"><h2>Avatares</h2>
    <p>Os avatares têm fundo sólido e margem para recorte circular. As versões bitonais usam preto sobre branco ou branco sobre preto.</p>
    <div class="avatars">{avatars}</div></section>
    <section id="web" class="other"><h2>Favicon, ícones e relevo</h2>
    <p>Escolha a resolução antes de baixar ou copiar o link. O favicon ICO inclui vários tamanhos em um arquivo.</p>
    <div class="resources">
    <section><h3><img src="{base}favicon.svg" alt="" width="40" height="40"> Favicon</h3>
    {row('favicon.ico','ICO','Favicon ICO')}{row('favicon.svg','SVG','Favicon SVG')}{resolutions('favicon','Favicon',32)}</section>
    <section><h3><img src="{base}icone.svg" alt="" width="40" height="40"> Ícone do aplicativo</h3>
    {row('app.svg','SVG','Ícone SVG')}{resolutions('app','Ícone do aplicativo',192)}</section>
    <section><h3>Estilos, fonte e relevo</h3>{extras}</section></div>
    <details><summary>Exemplo de uso no HTML</summary><pre><code>{snippet}</code></pre></details></section>
    <div id="copy-status" role="status" aria-live="polite"></div>
    <dialog id="copy-manual" aria-labelledby="copy-label"><form method="dialog">
    <label id="copy-label" for="copy-value">Copie a URL selecionada</label>
    <input id="copy-value" readonly><button>Fechar</button></form></dialog>
    <script src="/copiar.js" defer></script>"""
    return page(key,guide,base)


def build(out, catalog, preview=False):
    publish = Publisher(out)
    publish.put('site.css', Path('site/site.css').read_bytes())
    publish.put('copiar.js', Path('site/copiar.js').read_bytes())
    cards=''
    for key,(name,role,_) in brands.items():
        releases=catalog[key]
        if not releases or any(type(n) is not int or n<1 for n in releases):
            raise ValueError(key)
        current=max(releases)
        available=[f'v{n}' for n in sorted(releases)]
        index={'latest':f'v{current}', 'versoes':{}}
        published=set()
        for number in sorted(releases,reverse=True):
            version=f'v{number}'
            commit=None if preview and number==current else releases[number]
            files=assets(key,name,commit)
            identity=tuple(sorted(files.items()))
            if identity in published:
                raise ValueError(f'Identidade repetida: {key}/{version}')
            published.add(identity)
            names,groups=prepare(files)
            if number==current:
                latest=names
            slugs=sorted(names.values())
            index['versoes'][version]={'base':f'{origin}/{key}/{version}/','arquivos':slugs}
            html=guide_page(key,version,available,names,latest,groups)
            publish.release(key,version,name,files,names,html,number==current)
        publish.put(f'{key}/versoes.json', (json.dumps(index,indent=2)+'\n').encode())
        cards+=f"""<article><a class="board" href="/{key}/latest/"><img src="/{key}/latest/{latest['horizontal-cor.svg']}" alt="{name}"></a>
    <div class="caption"><span>{role}</span><a href="/{key}/latest/" aria-label="Manual e arquivos de {name}">Manual e arquivos <span aria-hidden="true">↗</span></a></div></article>"""
    home=f"""<section class="hero"><div><p class="eyebrow">Guinalz　 /　 Guia de marca</p>
<h1>Identidade visual<span>.</span></h1><p>Manuais, cores e arquivos oficiais da Guinalz e de seus produtos.</p></div>
<img src="/guinalz/latest/{slug('simbolo-inversa.svg')}" alt=""></section>
<h2>Marcas</h2><div class="trio">{cards}</div>"""
    publish.put('index.html', page('',home).encode())
    publish.put('CNAME', b'marca.guinalz.com\n')
    print('Páginas geradas em',out)


if __name__=='__main__':
    build(Path('_site'), versions, '--previa' in sys.argv)
