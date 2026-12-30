# Guinalz, GuinalzID e Compasso

[Central de marcas](https://marca.guinalz.com/) · [Guinalz](https://marca.guinalz.com/guinalz/) · [GuinalzID](https://marca.guinalz.com/guinalzid/) · [Compasso](https://marca.guinalz.com/compasso/)

O GitHub Pages publica apenas o catálogo gerado por `python site/gerar.py` em `_site`. Cada marca tem um manual HTML, uma edição PDF, downloads individuais e um ZIP próprio. As edições públicas da Vértice recortam as regras aprovadas para cada nome. O estudo original e as alternativas continuam no repositório. Para outra marca, acrescente o catálogo, o manual e os ativos oficiais e valide os links e kits em uma geração limpa.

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

[Guinalz](https://marca.guinalz.com/guinalz/#avatares) · [GuinalzID](https://marca.guinalz.com/guinalzid/#avatares) · [Compasso](https://marca.guinalz.com/compasso/#avatares)

Para fotos de perfil, use os arquivos `avatar-*` das pastas `svg` e `png` de cada kit. O símbolo fica centralizado no quadrado, com fundo sólido e margem para o recorte circular. O PNG mede 1024 × 1024 px. Guinalz e GuinalzID compartilham a Vértice.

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
