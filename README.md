# Guinalz, GuinalzID e Compasso

[Central de marcas](https://marca.guinalz.com/) · [Guinalz](https://marca.guinalz.com/guinalz/latest/) · [GuinalzID](https://marca.guinalz.com/guinalzid/latest/) · [Compasso](https://marca.guinalz.com/compasso/latest/)

O GitHub Pages publica apenas o catálogo gerado por `python site/gerar.py` em `_site`. Cada marca tem um manual HTML, uma edição PDF, downloads individuais e um ZIP próprio. As edições públicas da Vértice recortam as regras aprovadas para cada nome. O estudo original e as alternativas continuam no repositório. Para outra marca, acrescente o catálogo, o manual e os ativos oficiais e valide os links e kits em uma geração limpa.

## URLs dos arquivos

Cada identidade tem uma versão numérica própria. Para fixar o desenho, use a URL canônica `https://marca.guinalz.com/{marca}/v{n}/{arquivo}`. Para acompanhar a versão mais recente da marca, substitua `v{n}` por `latest`. Os downloads nos manuais apontam para a versão numérica.

| Recurso | Versão fixa | Sempre atual |
| --- | --- | --- |
| Avatar Guinalz | [v1](https://marca.guinalz.com/guinalz/v1/avatar-quadrado-1024x1024-original.png) | [latest](https://marca.guinalz.com/guinalz/latest/avatar-quadrado-1024x1024-original.png) |
| Assinatura GuinalzID | [v1](https://marca.guinalz.com/guinalzid/v1/logotipo-horizontal-original-invertido.svg) | [latest](https://marca.guinalz.com/guinalzid/latest/logotipo-horizontal-original-invertido.svg) |
| Kit Compasso | [v1](https://marca.guinalz.com/compasso/v1/kit.zip) | [latest](https://marca.guinalz.com/compasso/latest/kit.zip) |

Escolha o tamanho e use o botão de cópia ao lado do formato. O botão da versão fixa copia a URL exata da edição exibida. O botão `latest` copia a URL da peça equivalente na edição mais recente. Se o navegador bloquear a cópia, a página mostra a URL selecionada.

```text
https://marca.guinalz.com/{marca}/{vN|latest}/{arquivo}

logotipo-{horizontal|vertical}-{variante}.svg
logomarca-{variante}.svg
avatar-{variante}.svg

logotipo-{horizontal|vertical}-{largura}x{altura}-{variante}.{png|webp}
logomarca-quadrado-{lado}x{lado}-{variante}.{png|webp}
avatar-quadrado-{lado}x{lado}-{variante}.{png|webp}

logotipo-{horizontal|vertical}-{largura}x{altura}-{variante}-animado.{webp|gif}
logomarca-quadrado-{lado}x{lado}-{variante}-animado.{webp|gif}
avatar-quadrado-{lado}x{lado}-{variante}-animado.{webp|gif}

favicon.ico
favicon.svg
favicon-{lado}x{lado}.{png|webp}
icone.svg
icone-{lado}x{lado}.{png|webp}
```

O logotipo inclui o nome. A logomarca é o símbolo isolado. O avatar tem fundo sólido. As variantes são `original` (colorida), `original-invertido`, `bitonal` (preta), `bitonal-invertido` (branca), `cinza` e, quando disponível, `cinza-invertido`. O sufixo `-animado` identifica apenas animações oficiais em GIF ou WebP.

SVG é escalável. Nos demais formatos de imagem, as medidas indicam os pixels reais. Para logotipos, logomarcas, avatares e ícones há larguras de 64, 96, 128, 180, 192, 256, 384, 512 e 1024 px, além da original. Favicons incluem 16, 24, 32, 48, 64, 96, 128, 192, 256 e 512 px. Veja os [exemplos para HTML](https://marca.guinalz.com/guinalz/latest/#web).

Os catálogos de [Guinalz](https://marca.guinalz.com/guinalz/versoes.json), [GuinalzID](https://marca.guinalz.com/guinalzid/versoes.json) e [Compasso](https://marca.guinalz.com/compasso/versoes.json) informam `latest` e as versões disponíveis. Para obter a URL canônica, concatene `base` com um nome de `arquivos` da versão desejada.

### Publicar uma nova identidade

Na pasta `site`, instale o Sharp com `npm ci --ignore-scripts`. Execute os comandos Python a partir da raiz do repositório. Para incluir animações oficiais, coloque o arquivo em `animacoes/{marca}/{forma}-{tom}.{gif|webp}` dentro da pasta oficial usada pela marca. Use os identificadores internos de forma e tom de [catalogo.py](site/catalogo.py), por exemplo `oficial/animacoes/guinalz/horizontal-cor.webp`. O gerador obtém as dimensões do arquivo. Só publique recursos aprovados.

1. Confira o desenho com `python site/gerar.py --previa` e sirva `_site` como raiz HTTP. Registre a alteração aprovada em `oficial/` em um commit local.
2. Em [site/catalogo.py](site/catalogo.py), acrescente à marca o próximo número e o SHA completo desse commit. Preserve as entradas anteriores. Atualize o texto do manual para a nova versão em [site/gerar.py](site/gerar.py) e mantenha as orientações das versões antigas. Registre a configuração antes de enviar ambos os commits.
3. Com o histórico Git completo, rode `python site/test_versoes.py`, `python site/gerar.py` e `python site/conferir.py`. O maior número de cada marca determina `latest`. A verificação compara a versão atual com os arquivos oficiais.

O gerador lê os arquivos do histórico Git. Em `_site`, caminhos de conteúdo idêntico usam vínculos físicos, inclusive `latest` e os endereços antigos sem versão. O empacotador do GitHub Pages expande esses vínculos para servir cada endereço diretamente. Os kits mantêm a organização interna original.

## Vértice

![Guinalz](oficial/svg/guinalz-cor.svg)

**A · Vértice original** é a identidade aprovada para a holding e o subsistema GuinalzID. As duas marcas compartilham o símbolo. A assinatura do subsistema acrescenta ID ao nome.

[Manual aprovado](oficial/Guinalz-Manual.pdf) · [Símbolo](oficial/svg/simbolo-cor.svg) · [Assinatura Guinalz](oficial/svg/guinalz-cor.svg) · [Assinatura GuinalzID](oficial/svg/guinalzid-cor.svg)

O manual original permanece íntegro. Na comparação das propostas, vale a coluna da Vértice e, nas páginas de detalhamento, a seção A. As orientações comuns de cor, respiro, redução e aplicação continuam vigentes. A1 a A4, B e C ficam disponíveis no histórico.

## Arquivos oficiais

[Baixar o kit oficial da Vértice com o manual](Guinalz-Vertice-Oficial.zip)

- Use [SVG em curvas](oficial/svg) para interfaces, diagramação e ampliação. Há assinaturas horizontais e verticais.
- Use [PNG](oficial/png) para imagens prontas, [GLB](oficial/3d) para relevo e [web](oficial/web) para atalhos, fonte e CSS. A fonte tem licença própria em [OFL](oficial/web/OFL.txt).
- Use `cor` sobre branco e `inversa` sobre azul-noite. Para uma tinta, escolha `preta` ou `branca`. A opção `cinza` admite retícula.

## Avatares

[Guinalz](https://marca.guinalz.com/guinalz/latest/#avatares) · [GuinalzID](https://marca.guinalz.com/guinalzid/latest/#avatares) · [Compasso](https://marca.guinalz.com/compasso/latest/#avatares)

Para fotos de perfil, use os arquivos `avatar-*` das pastas `svg` e `png` de cada kit. O símbolo fica centralizado no quadrado, com fundo sólido e margem para o recorte circular. Os PNGs e WebPs dos avatares vão de 64 a 1024 px. Guinalz e GuinalzID compartilham a Vértice.

| Arquivo | Símbolo | Fundo |
| --- | --- | --- |
| `avatar-cor` | Azul e abóbora | Branco |
| `avatar-inversa` | Branco e abóbora | Azul-noite |
| `avatar-cinza` | Tons de cinza | Branco |
| `avatar-preta` | Preto | Branco |
| `avatar-branca` | Branco | Preto |

## Consumo nos projetos

A fonte de verdade é [GuinalzID/marca](https://github.com/GuinalzID/marca). Use exclusivamente `oficial/` para Guinalz e GuinalzID. Cada projeto guarda os recursos necessários junto ao código e registra o commit de origem em `marca.json`. Os builds e os navegadores funcionam sem credenciais do repositório.

Com o clone de marca ao lado do consumidor, entre na raiz Git do consumidor. Para conferir a versão fixada, execute `node ../marca/consumir.mjs`. Para adotar uma revisão aprovada, atualize o clone da marca, confira o commit e execute `node ../marca/consumir.mjs --adotar`. Revise a alteração e versione o manifesto e os arquivos juntos. A verificação aponta divergências sem reescrever arquivos.

## Memória de design

- [Estudo 01](historico/01) reúne Órbita, Encontro, o comparativo e o pacote inicial com a Vértice.
- [Estudo 02](historico/02) conserva as quatro variações GZ, as pranchas e o suplemento. A Vértice original também está no pacote daquela rodada.

Uma proposta só substitui a identidade oficial mediante decisão explícita. Preserve a versão anterior e o manual aplicável antes da troca.

## Compasso · Gestor de assinaturas

[Compasso](oficial/compasso) usa a paleta oficial 01. Os arcos são azuis e o ponto é abóbora. O botão é azul no tema claro e azul-céu no tema escuro.

[Manual oficial](oficial/compasso/Compasso.pdf) · [Kit completo](Compasso-Oficial.zip) · [Estudo original e quatro opções de cor](historico/compasso/compasso)

O gestor consome os arquivos de `oficial/compasso/` com o mesmo comando de adoção. O aplicativo principal recebe apenas ativos públicos de interface para servir localmente. Os arquivos de estudo não são dependências de produção.
