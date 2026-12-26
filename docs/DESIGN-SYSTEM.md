# Design system "Editorial"

Identidade visual do davioliveira.tech desde 27/11/2026. Substitui o "Nocturne"
(teal sobre azul-marinho, carrosséis). A referência aprovada, com HTMLs, CSS e JS
do protótipo, está em `design-system-aprovado/`.

## Princípios

1. Nenhum conteúdo fica preso dentro de um card. Soluções, Estudos e Cursos são carrosséis (decisão de 26/12/2026); só Soluções fixa a página e passa os cards com a rolagem para baixo. Experiência é uma linha do tempo, e habilidades e formação ficam em grade. Nada rola por dentro de um card.
2. Tipografia e espaço criam a hierarquia. Divisórias finas substituem cartões e sombras.
3. Preto e branco dominam. O azul petróleo marca palavras-chave, estados e detalhes, nunca grandes superfícies. Ele substituiu o vermelho da aprovação em 28/11/2026; só os erros de formulário continuam em vermelho.
4. Fotografia natural (`static/images/profile-editorial*.webp`), sem efeitos. O enquadramento muda só por CSS.
5. A mesma linguagem no hub, no currículo, nos menus, nos diálogos e nos dois idiomas.

## Tokens (`static/css/style.css`, seção 1)

| Token | Claro | Escuro | Uso |
|---|---|---|---|
| `--bg` | `#fbfbfa` | `#141414` | Fundo da página e dos diálogos |
| `--surface` | `#f0f0ee` | `#1d1d1d` | Formulário, tags, selo "Atual", item selecionado |
| `--text` | `#1b1b1b` | `#f2f2ef` | Texto e botão sólido |
| `--muted` | `#626260` | `#aaa9a5` | Texto secundário (todo `<p>` por padrão) |
| `--border` | `#dcdcd8` | `#353534` | Divisórias e separadores decorativos |
| `--accent` | `#0c7792` | `#33adcc` | Azul petróleo (matiz 192°): destaques (`<em>`), foco, estados |
| `--accent-inverse` | `#33adcc` | `#0c7792` | Destaque sobre fundo invertido (ponto do ícone "d.") |
| `--error` | `#b3261e` | `#ff8a80` | Erros de formulário (vermelho de propósito: é estado, não destaque) |
| `--header` | `#fbfbfa` | `#141414` | Cabeçalho sólido |

Contraste medido: todos os pares de texto passam WCAG AA nos dois temas. O mínimo é 4,52:1 (accent sobre surface no claro); `#0c7792` é o tom mais claro e vivo desse matiz que ainda passa ali.
O tema escuro vale com `html[data-theme="dark"]`. Sem JS, ele segue `prefers-color-scheme`.

Fontes: **Manrope** (títulos e marca, até 800), **DM Sans** (corpo e controles) e mono do sistema (terminal e símbolos técnicos), todas pelo Google Fonts.
Corpo de 16px / 1.65. Raio de 2–3px nos controles e imagens e de 5px nos diálogos.

## Marca e ícone

- Ícone "d." (quadrado arredondado, "d" e ponto azul petróleo `#33adcc`), desenhado com formas, sem depender de fonte.
- Favicon: `static/images/favicon.svg`, com `favicon-32.png` de reserva e `apple-touch-icon.png` (180px, quadrado cheio).
- Cabeçalho e rodapé: o mesmo desenho em SVG inline (`core/_brand_icon.html`) ao lado de `davi.oliveira`, com 32px (28px no celular). No tema claro é igual ao favicon; no escuro as cores se invertem (quadrado claro, "d" escuro), porque usam `--text`, `--bg` e `--accent-inverse`.

## Layout

- Container: `min(1280px, 100% - 112px)`. O gutter cai para 36px até 1200px e 20px até 700px.
- Cabeçalho sticky de 88px (76px até 980px, 72px até 700px). Até 980px a nav vira menu móvel.
- Breakpoints: `1600` (mín.), `1200`, `980`, `700` e `370` (máx.).
- Grades: habilidades 3→2→1, formação 3→1, contato 2→1.
- Carrosséis (slides por vista, de desktop → até 980px → até 700px): Soluções 2 → 2 → 1; Estudos e Cursos 3 → 2 → 1. No celular o slide tem 86%, com a ponta do próximo à vista.

## Carrossel de arrastar (`.carousel`, `core/_carousel_controls.html`)

- O trilho (`.carousel-track`) é uma rolagem horizontal de verdade com `scroll-snap`. Toque e trackpad usam a rolagem nativa, o mouse arrasta via JS (pointer events) e o slide encaixa ao soltar.
- Um clique simples continua abrindo o projeto ou o link. Depois de um arrasto, o clique de soltar é descartado.
- Rolagem para baixo (`data-carousel-pin`, só em Soluções): com mouse, a partir de 981px, o palco (`.carousel-stage`) fica fixo e a rolagem da página passa os cards; depois do último, a página segue. A posição da página manda no trilho, então setas, arrasto, teclado, Tab e `#projeto-<id>` rolam a página. `PIN_RATIO`, em `main.js`, define quanto rolar por card.
- O palco só fixa quando cabe inteiro abaixo do cabeçalho. Em notebook baixo a imagem do card encolhe; se nem assim couber, no toque ou com animações reduzidas, fica o carrossel comum.
- Controles: contador (`01–02 / 04`) e setas Anterior/Próximo ao lado do título, que avançam uma "página" e desabilitam nas pontas, e a barra de progresso abaixo dos cards. Só aparecem quando há o que rolar.
- Teclado: o trilho é focável (`role="region"`, `aria-roledescription="carrossel"`), e ← → mudam de página. O Tab percorre os links dos slides, e o navegador traz o slide focado para a vista.
- O link `#projeto-<id>` rola o trilho até o card.
- Sem JS, a barra de rolagem nativa fica visível. Na impressão, o carrossel vira grade de duas colunas.
- A ponta do próximo slide aparece cortada na borda: é o sinal de que o trilho continua. No desktop e no tablet, `--per-view` define os slides inteiros por vista (2 em Soluções, 3 em Estudos e Cursos no desktop) e `--peek` a fração visível do próximo (0,12, sempre abaixo de 0,5 para o contador e as setas contarem só os inteiros). No celular, o trilho define `--slide` direto (86%). Quando tudo cabe (ex.: só 2 projetos), o JS marca `.is-static` e a ponta some.
- Para mudar quantos slides cabem por vista, ajuste `--per-view` (e `--gap`) na classe do trilho (`.projects-track`, `.studies-track` ou `.certs-track`); no celular, `--slide`.
- Ao mudar `style.css` ou `main.js`, troque o `?v=` deles em `base.html`.

## Linha do tempo (`.timeline`, `core/_experience.html`)

- Data à esquerda, linha e cargo à direita; até 700px a linha encosta na esquerda e a data sobe para cima do cargo.
- A linha se preenche com a rolagem (`--progress`). Sem JS ou com animações reduzidas, ela fica neutra.

## Movimento

- Curto e uma vez só: 0,5s, 18px para cima, com `--ease-out`. Nada se repete nem anda sozinho.
- Entrada das seções (`.reveal`, em `main.js`): os seletores estão na lista `REVEAL`. Só o que está abaixo da dobra ao abrir a página é animado; os cards de uma grade entram em sequência de 0,06s.
- Topo do currículo: só CSS (`rise` e `settle`). A foto desliza sem começar invisível, para não atrasar a primeira imagem.
- Troca de página: `@view-transition` no CSS, com fusão de 0,22s e o cabeçalho parado. Do card para o projeto (e na volta), a imagem cresce ou encolhe: o `main.js` dá ao card o nome `project-cover`, que a capa da página já tem. Só pode haver um elemento com esse nome por página. Sem suporte no navegador, a página abre normalmente.
- Galeria e imagem ampliada: a tela anterior some por cima da nova, só depois que a nova carregou (`swapImage`).
- Com animações reduzidas no sistema, sem JS e na impressão, tudo já está visível.

## Páginas e templates

| Página | Template | Partials |
|---|---|---|
| Cabeçalho, rodapé, paleta e terminal | `templates/base.html` | `_section_links.html` (nav do currículo, desktop e móvel) |
| Hub `/` (link-in-bio) | `core/home.html` | `_hub_icon.html` |
| Currículo `/curriculo/` | `core/curriculo.html` | `_hero`, `_disciplines`, `_about`, `_projects` (+ `_project_card`, `_project_media`, `_project_links`, `_study_card`), `_skills`, `_experience`, `_education`, `_contact` |
| Projeto `/projetos/<slug>/` | `core/projeto.html` | `_project_gallery`, `_project_media` |
| Não encontrada (404) | `404.html` | Usa os estilos da página do projeto e lista as Soluções |

Âncoras fixas: `#inicio`, `#projetos`, `#habilidades`, `#experiencia`, `#formacao` e `#contatos`. Cada projeto também tem a âncora `#projeto-<id>`.

## Conteúdo do admin → interface

| Dado | Onde aparece | Observação |
|---|---|---|
| Projeto (`Project`) | Card, página do projeto, sitemap e busca ⌘K | Categorias: **Soluções** (um card por projeto) e **Estudos** (coleções: os 4 primeiros estudos de cada uma, intercalados, em cards só de texto que abrem o código; `STUDIES_PER_COLLECTION`, em `views.py`). O card de Soluções, os links das coleções e a busca abrem a página do projeto. Sem imagem, uma capa neutra com o nome do repositório. Sem links, nenhum botão aparece. |
| Experiência (`Experience`) | Linha do tempo, do cargo mais recente ao mais antigo | Selo "Atual" via `Experience.is_current` (período com "até hoje", "present" etc.). |
| Categoria de skill (`SkillCategory`) | Matriz de habilidades | O símbolo técnico (`{ }`, `SQL`, `AI`…) sai do campo `icon` via o filtro `skill_symbol`. |
| Certificação (`Certification`) | Carrossel de cursos | Todos, na ordem do admin. Total e horas são calculados dos registros (`certification_hours`). |
| Botões do hub | `apps/core/links.py` | `get_hub_links()` (o primeiro é o botão sólido) e `get_social_links()`. Destinos duplicados são descartados. |

## Página do projeto (`/projetos/<slug>/`)

Voltar, categoria, título, resumo, tags e botões; depois a galeria (ou a capa) e a ficha, com o rótulo à esquerda e o conteúdo à direita. Cada bloco só aparece se o campo estiver preenchido no admin:

| Campo | Bloco | Formato |
|---|---|---|
| `context`, `problem` | Contexto, Problema | Texto |
| `flow` | Como funciona (etapas ligadas por setas) | Uma por linha: `etapa \| explicação` |
| `solution` | Solução | Um ponto por linha |
| `highlights` | Decisões técnicas | Uma por linha: `decisão \| por que importa` |
| `studies` | Estudos em destaque (no lugar de Problema e Solução nas coleções) | Um por linha: `pasta no repositório ou URL \| título \| o que foi praticado \| tecnologias` (as tecnologias, separadas por vírgula, são opcionais e aparecem no carrossel) |
| `skills` | Habilidades | Separadas por vírgula |
| `code_note` | Nota sob os botões (ex.: por que o código é privado) | Uma frase |

- O `slug` sai do título quando fica vazio. Mudar um slug publicado quebra os links já compartilhados.
- Título, descrição e imagem de compartilhamento são os do próprio projeto.
- Galeria: a miniatura troca a tela grande, e o clique na tela grande amplia ali mesmo (`<dialog class="lightbox">`), com setas, ← → e Esc. No celular em pé, a imagem ampliada desliza para os lados. Sem JS, os links abrem a imagem.

## Hub link-in-bio

Coluna central de 560px: foto pequena (96×120, ou 80×100 no celular), nome, tagline e uma linha de bio. Logo abaixo ficam os botões empilhados (Portfólio & currículo, Projetos, Baixar currículo PDF e Vamos conversar), seguidos dos botões das redes, em 4 colunas no desktop e 2 no celular.
Os 4 botões principais cabem na primeira tela de 360×640 a 1920×1080. Para acrescentar um botão, inclua um `HubLink` em `links.py`, sem mexer no template.

## Destaque colorido com segurança

- Texto fixo: fragmentos explícitos no template, por exemplo `{% trans "Ideias que viraram" %}<br><em>{% trans "soluções." %}</em>`.
- Texto do banco: filtro `|accent` (`apps/core/templatetags/portfolio.py`). Ele **escapa** o valor e envolve em `<em>` a primeira ocorrência de Python, Dados/Data, IA/AI, SQL, SOLID ou Software, nunca dentro de uma tag.

## Comportamentos (`static/js/main.js`, JS vanilla)

- **Tema**: chave `theme` no `localStorage`, aplicada antes da pintura (script inline no `<head>`). Segue o sistema até uma escolha manual.
- **Idioma**: POST do Django (`set_language`, com CSRF). O JS acrescenta a âncora atual ao `next`.
- **Menu móvel**: `aria-expanded`, fecha ao navegar e com Esc. Sem JS fica sempre aberto.
- **Diálogos** (`<dialog>`): um por vez. Fecham com Esc, botão ou clique no fundo. O foco volta ao controle que abriu o diálogo e, no caminho paleta → projeto/terminal, ao controle que abriu a paleta.
- **Paleta ⌘K**: seções, Hub, tema, idioma, PDF, GitHub, LinkedIn, terminal e projetos reais (`#palette-projects`, via `json_script`). Busca sem acentos, setas, Enter, Esc e estado vazio.
- **Terminal** (Ctrl/⌘+`): só visual. A saída é sempre `textContent`, e nada é executado.
- Textos do JS vêm do i18n do Django (`{% ui_strings %}` → `#pf-i18n`). Para traduzir, edite `locale/en/LC_MESSAGES/django.po` e rode `manage.py compilemessages`.

## Sem JavaScript

Conteúdo, links, menu móvel, troca de idioma e formulário de contato funcionam. Os controles que dependem de JS (tema, busca, menu, terminal, copiar e-mail, "Ver projeto") ficam escondidos.

## Verificações feitas na implementação

- `pytest`, `black`, `isort`, `manage.py check` e `makemigrations --check`.
- Edge headless, para site e referência, em PT/EN, nos dois temas e em 360, 390, 768, 1280, 1440 e 1920px: a página não rola na horizontal (só os trilhos), sem imagem quebrada, um `h1` por página e nenhuma exceção de JS.
- 67 verificações de interação com teclado e mouse reais: paleta, modais, retorno de foco, filtros, arrasto e setas dos carrosséis, terminal, tema, idioma com âncora, menu móvel, formulário com erro do servidor e sucesso.
- Limitação: o deslize por toque não pôde ser simulado no headless (nem a rolagem vertical responde a toque sintético). Ele depende só da rolagem nativa, e nenhum CSS ou JS a bloqueia.
