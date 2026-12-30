"""Gera somente os recursos públicos incluídos no catálogo."""
from pathlib import Path
import json
import sys
from catalogo import Publisher, assets, origin, variants, versions

brands = {
    'guinalz': ('Guinalz', 'Holding', 'O corte de 45° sugere a diagonal do z na curva do G. O triângulo arredondado completa o canto e permanece separado mesmo em uma tinta.'),
    'guinalzid': ('GuinalzID', 'Identidade e acesso', 'A assinatura compartilha a Vértice com a Guinalz. Escreva GuinalzID junto, com ID em maiúsculas. O ícone do aplicativo usa fundo azul-noite.'),
    'compasso': ('Compasso', 'Gestão de assinaturas', 'Os arcos formam a inicial do nome. O ponto abóbora indica a próxima data e tem posição fixa. Não o desloque para representar progresso ou pagamento.'),
}
def page(key,body,canonical='/'):
    name = brands[key][0] if key else 'Guinalz'
    links = ''
    for slug,(label,*_) in brands.items():
        current = 'aria-current="page"' if key==slug else ''
        links += f'<a {current} href="/{slug}/latest/">{label}</a>'
    return f"""<!doctype html><html lang="pt-BR"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} · Identidade visual</title>
<meta name="description" content="Manual de identidade visual, paleta e arquivos oficiais de {name}. Logotipos e assinaturas em SVG, PNG e 3D.">
<link rel="canonical" href="{origin}{canonical}">
<link rel="icon" href="/guinalz/latest/favicon.svg">
<link rel="stylesheet" href="/guinalz/latest/marca.css">
<link rel="stylesheet" href="/site.css">
</head><body>
<header><div class="wrap"><a class="mark" href="/"><img width="34" height="34" src="/guinalz/latest/simbolo-cor.svg" alt="Guinalz"> Central de marcas</a>
<nav aria-label="Manuais">{links}</nav></div></header>
<main class="wrap">{body}</main>
<footer class="wrap"><a href="/">Central de marcas Guinalz</a><a href="#top">Voltar ao topo ↑</a></footer>
</body></html>"""

def guide_page(key,version,available):
    name,role,intro=brands[key]
    compass=key=='compasso'
    base=f'/{key}/{version}/'
    choices=''.join(f'<a href="/{key}/{v}/">{v}</a>' for v in reversed(available))
    def figure(shape,label,tone):
        stem=shape+'-'+tone
        title=variants[tone]
        caption=title if shape=='avatar' else label
        dark=' dark' if shape!='avatar' and tone in ['inversa','branca'] else ''
        return f"""<figure><div class="sample{dark}"><img alt="{name} · {label.lower()} · {title.lower()}" src="{base}{stem}.svg"></div>
            <figcaption><b>{caption}</b><a download aria-label="Baixar {label} · versão {title.lower()} em SVG" href="{base}{stem}.svg">SVG</a><a download aria-label="Baixar {label} · versão {title.lower()} em PNG" href="{base}{stem}.png">PNG</a></figcaption></figure>"""
    samples=''
    for tone,title in variants.items():
        figures=''.join(figure(shape,label,tone) for shape,label in [
            ('simbolo','Símbolo'),('horizontal','Horizontal'),('vertical','Vertical')])
        samples+=f'<section class="version"><h3>{title}</h3><div class="trio">{figures}</div></section>'
    avatars=''.join(figure('avatar','Avatar',tone) for tone in ['cor','inversa','cinza','preta','branca'])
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
    <div class="actions"><a class="primary" href="{base}manual.pdf">Abrir manual PDF</a><a href="{base}kit.zip" download="{name}-{version}.zip">Baixar kit ZIP ↓</a><a href="#arquivos">Ver arquivos</a><a href="#avatares">Avatares</a></div></div>
    <div class="showcase"><img src="{base}horizontal-cor.svg" alt="Assinatura oficial {name}"></div></div>
    <aside class="editions" aria-label="Versões da identidade">
    <div><b>Identidade {version}</b>{choices}<a href="/{key}/latest/">latest</a><a href="/{key}/versoes.json">Catálogo JSON</a></div>
    <p>Os downloads usam a versão {version}. Para acompanhar a mais recente, troque <code>/{version}/</code> por <code>/latest/</code> na URL.</p>
    <a href="{base}avatar-cor.svg">{base}avatar-cor.svg</a>
    <a href="/{key}/latest/avatar-cor.svg">/{key}/latest/avatar-cor.svg</a></aside>
    <h2>Aplicação da marca</h2><div class="rules">
    <div><h3>Área livre</h3><p>Considere H a altura do símbolo. Deixe H/4 nos quatro lados, a partir do desenho. Preserve as proporções.</p></div>
    <div><h3>Redução</h3><p>{minimum} Use o favicon a partir de 16 px.</p></div>
    <div><h3>{font}</h3><p>A assinatura tem ajustes próprios. Use o vetor em curvas para manter os detalhes. Nunca redigite o nome para reproduzi-la.</p></div></div>
    <h2>Paleta</h2><div class="chips">{chips}</div>
    <p>{detail} Reserve o abóbora para destaques. Evite usá-lo em textos sobre branco.</p></section>
    <section id="arquivos"><h2>Logotipo e logomarca</h2><p>Use a colorida sobre branco e a inversa sobre azul-noite. Em uma tinta, escolha a preta ou a branca. A cinza admite retícula.</p>
    {samples}</section>
    <section id="avatares"><h2>Avatares</h2>
    <p>O PNG de 1024 × 1024 px tem fundo sólido e margem para recorte circular. As versões bitonais usam preto sobre branco ou branco sobre preto.</p>
    <div class="avatars">{avatars}</div></section>
    <section class="other"><h2>Web e relevo</h2>
    <p>Os ícones incluem margem para telas pequenas. Mantenha as peças separadas sobre um suporte comum em aplicações físicas.</p>
    <div class="actions"><a download href="{base}app.svg">Ícone SVG</a><a download href="{base}app-1024.png">PNG 1024</a><a download href="{base}favicon.ico">Favicon</a>
    <a download href="{base}marca.css">CSS</a><a href="{base}ofl.txt">Licença da fonte</a><a href="{base}relevo.png">Ver relevo</a><a download href="{base}relevo.glb">Modelo GLB</a></div></section>"""
    return page(key,guide,base)


def build(out, catalog, preview=False):
    publish = Publisher(out)
    publish.put('site.css', Path('site/site.css').read_bytes())
    cards=''
    for key,(name,role,_) in brands.items():
        releases=catalog[key]
        if not releases or any(type(n) is not int or n<1 for n in releases):
            raise ValueError(key)
        current=max(releases)
        available=[f'v{n}' for n in sorted(releases)]
        index={'latest':f'v{current}', 'versoes':{}}
        published=set()
        for number in sorted(releases):
            version=f'v{number}'
            commit=None if preview and number==current else releases[number]
            files=assets(key,name,commit)
            identity=tuple(sorted(files.items()))
            if identity in published:
                raise ValueError(f'Identidade repetida: {key}/{version}')
            published.add(identity)
            slugs=sorted([*files,'kit.zip'])
            index['versoes'][version]={'base':f'{origin}/{key}/{version}/','arquivos':slugs}
            html=guide_page(key,version,available)
            publish.release(key,version,name,files,html,number==current)
        publish.put(f'{key}/versoes.json', (json.dumps(index,indent=2)+'\n').encode())
        cards+=f"""<article><a class="board" href="/{key}/latest/"><img src="/{key}/latest/horizontal-cor.svg" alt="{name}"></a>
    <div class="caption"><span>{role}</span><a href="/{key}/latest/" aria-label="Manual e arquivos de {name}">Manual e arquivos <span aria-hidden="true">↗</span></a></div></article>"""
    home=f"""<section class="hero"><div><p class="eyebrow">Guinalz　 /　 Guia de marca</p>
<h1>Identidade visual<span>.</span></h1><p>Manuais, cores e arquivos oficiais da Guinalz e de seus produtos.</p></div>
<img src="/guinalz/latest/simbolo-inversa.svg" alt=""></section>
<h2>Marcas</h2><div class="trio">{cards}</div>"""
    publish.put('index.html', page('',home).encode())
    publish.put('CNAME', b'marca.guinalz.com\n')
    print('Páginas geradas em',out)


if __name__=='__main__':
    build(Path('_site'), versions, '--previa' in sys.argv)
