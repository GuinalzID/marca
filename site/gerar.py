"""Gera somente os recursos públicos incluídos no catálogo."""
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile, ZIP_DEFLATED
import sys

out = Path('_site')
official = Path('oficial')
preview = '--previa' in sys.argv
brands = {
    'guinalz': ('Guinalz', 'Holding', 'O corte de 45° sugere a diagonal do z na curva do G. O triângulo arredondado completa o canto e permanece separado mesmo em uma tinta.'),
    'guinalzid': ('GuinalzID', 'Identidade e acesso', 'A assinatura compartilha a Vértice com a Guinalz. Escreva GuinalzID junto, com ID em maiúsculas. O ícone do aplicativo usa fundo azul-noite.'),
    'compasso': ('Compasso', 'Gestão de assinaturas', 'Os arcos formam a inicial do nome. O ponto abóbora indica a próxima data e tem posição fixa. Não o desloque para representar progresso ou pagamento.'),
}
variants = {'cor':'Colorida','inversa':'Inversa','preta':'Preta','branca':'Branca','cinza':'Cinza'}
def copy(source,destination):
    if source.is_symlink() or not source.is_file():
        raise ValueError(source)
    destination.parent.mkdir(exist_ok=True,parents=True)
    copyfile(source,destination)

def page(key,body):
    root = '../' if key else './'
    name = brands[key][0] if key else 'Guinalz'
    links = ''
    for slug,(label,*_) in brands.items():
        current = 'aria-current="page"' if key==slug else ''
        links += f'<a {current} href="{root}{slug}/">{label}</a>'
    return f"""<!doctype html><html lang="pt-BR"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} · Identidade visual</title>
<meta name="description" content="Manual de identidade visual, paleta e arquivos oficiais de {name}. Logotipos e assinaturas em SVG, PNG e 3D.">
<link rel="canonical" href="https://marca.guinalz.com/{key+'/' if key else ''}">
<link rel="icon" href="{root}guinalz/web/favicon.svg">
<link rel="stylesheet" href="{root}guinalz/web/guinalz.css">
<link rel="stylesheet" href="{root}site.css">
</head><body>
<header><div class="wrap"><a class="mark" href="{root}"><img width="34" height="34" src="{root}guinalz/svg/simbolo-cor.svg" alt="Guinalz"> Central de marcas</a>
<nav aria-label="Manuais">{links}</nav></div></header>
<main class="wrap">{body}</main>
<footer class="wrap"><a href="{root}">Central de marcas Guinalz</a><a href="#top">Voltar ao topo ↑</a></footer>
</body></html>"""

copy(Path('site/site.css'),out/'site.css')
cards=''
for index,(key,(name,role,intro)) in enumerate(brands.items(),1):
    folder=out/key
    compass=key=='compasso'
    src=official/'compasso' if compass else official
    web=src/'web' if compass else src/'web'/key
    files=[]
    def asset(source,rel):
        copy(source,folder/rel)
        files.append(rel)
    for size in ['16','24','32','48','64']:
        asset(web/f'favicon-{size}.png',f'web/favicon-{size}.png')
    for size in ['180','192','512','1024']:
        asset(web/f'app-{size}.png',f'web/app-{size}.png')
    for file in ['app.svg','favicon.ico','favicon.svg']:
        asset(web/file,'web/'+file)
    for file in ['OFL.txt']+(['compasso.css','fraunces.woff2','paleta.css'] if compass else ['guinalz.css','plus-jakarta-sans.woff2']):
        asset(src/'web'/file,'web/'+file)
    model='compasso' if compass else 'guinalz'
    asset(src/'3d'/(model+'.glb'),'3d/'+model+'.glb')
    asset(src/'3d/vista.png','3d/vista.png')
    if not preview:
        asset(src/(name+'.pdf'),'manual.pdf')
    def figure(base,label,tone):
        stem=base+'-'+tone
        for ext in ['png','svg']:
            rel=ext+'/'+stem+'.'+ext
            asset(src/rel,rel)
        title=variants[tone]
        caption=title if base=='avatar' else label
        dark=' dark' if base!='avatar' and tone in ['inversa','branca'] else ''
        return f"""<figure><div class="sample{dark}"><img alt="{name} · {label.lower()} · {title.lower()}" src="svg/{stem}.svg"></div>
            <figcaption><b>{caption}</b><a download aria-label="Baixar {label} · versão {title.lower()} em SVG" href="svg/{stem}.svg">SVG</a><a download aria-label="Baixar {label} · versão {title.lower()} em PNG" href="png/{stem}.png">PNG</a></figcaption></figure>"""
    samples=''
    for tone,title in variants.items():
        figures=''.join(figure(base,label,tone) for base,label in [
            ('simbolo','Símbolo'),(key,'Horizontal'),('vertical' if compass else key+'-vertical','Vertical')])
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
    kit=name+'-Oficial.zip'
    guide=f"""<section class="guide"><div class="intro"><div>
    <p class="eyebrow">{role}　 /　 {'01' if compass else 'Vértice'}</p>
    <h1>{name}</h1><p>{intro}</p>
    <div class="actions"><a class="primary" href="manual.pdf">Abrir manual PDF</a><a download href="{kit}">Baixar kit ZIP ↓</a><a href="#arquivos">Ver arquivos</a><a href="#avatares">Avatares</a></div></div>
    <div class="showcase"><img src="svg/{key}-cor.svg" alt="Assinatura oficial {name}"></div></div>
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
    <div class="actions"><a download href="web/app.svg">Ícone SVG</a><a download href="web/app-1024.png">PNG 1024</a><a download href="web/favicon.ico">Favicon</a>
    <a download href="web/{model}.css">CSS</a><a href="web/OFL.txt">Licença da fonte</a><a href="3d/vista.png">Ver relevo</a><a download href="3d/{model}.glb">Modelo GLB</a></div></section>"""
    (folder/'index.html').write_text(page(key,guide),encoding='utf-8')
    with ZipFile(folder/kit,'w',ZIP_DEFLATED) as z:
        for rel in files:
            z.write(folder/rel,name+'/'+rel)
    cards+=f"""<article><a class="board" href="{key}/"><img src="{key}/svg/{key}-cor.svg" alt="{name}"></a>
    <div class="caption"><span>{role}</span><a href="{key}/" aria-label="Manual e arquivos de {name}">Manual e arquivos <span aria-hidden="true">↗</span></a></div></article>"""
home=f"""<section class="hero"><div><p class="eyebrow">Guinalz　 /　 Guia de marca</p>
<h1>Identidade visual<span>.</span></h1><p>Manuais, cores e arquivos oficiais da Guinalz e de seus produtos.</p></div>
<img src="guinalz/svg/simbolo-inversa.svg" alt=""></section>
<h2>Marcas</h2><div class="trio">{cards}</div>"""
(out/'index.html').write_text(page('',home),encoding='utf-8')
(out/'CNAME').write_text('marca.guinalz.com\n')
print('Páginas geradas em',out)
