# Design Softcom (Hub Softcom)

Padrão visual da Softcom, lido do **Hub Softcom** (https://hub.softcomtecnologia.com, "Conexão dos Mecanismos") em
21/11/2026: tela de login e tela logada. Use ao criar ou reformar telas do Super Softcom, GMSti, SPED ou qualquer
ferramenta da franquia que deva "parecer Softcom".

**No Super Softcom já está pronto:** perfis "Softcom Hub" (padrão) e "Softcom Hub Escuro" em `static/tema.js`
(`estilo: "hub"` → `body.fx-hub` + `fx-omni`), acabamento em `static/hub.css`, login em `static/login.html`.
Em tela nova do Super Softcom, use as variáveis do tema (`--bg`, `--panel`, `--text`, `--muted`, `--accent`, `--ok`,
`--warm`, `--hot`, `--line`) e as classes existentes (`.card`, `.kpi`, `button.primary`, `.badge`, `.seg-tabs`). Não
cravar cor.

## Tokens
| Token | Claro | Escuro |
|---|---|---|
| ink (texto forte, ícone/fundo escuro) | `#0D0D0E` | — |
| mostarda (marca, ação principal) | `#E3B400` (hover `#C79C00`) | `#E3B400` |
| manteiga (destaque suave) | `#F6E6A6` / `#FFF3CD`, borda `#FFD56A` | mostarda 9% sobre a superfície |
| fundo | `#F1F1F0` | `#243B43` |
| superfície / superfície 2 | `#FFFFFF` / `#FAFAFA` | `#2C4751` / `#34525C` |
| texto / muted / faint | `#0D0D0E` / `#6E6E73` / `#9A9A9F` | `#F2F4F3` / `#A3B5B9` / `#708488` |
| borda / borda forte | `#E6E6E4` / `#D8D8D5` | `#36545E` / `#456771` |
| menu lateral (petróleo) | `#243B43`, hover `#2E4A54`, ativo `#355560` | `#1A2B32`, ativo `#2C4751` |
| texto do menu / forte / cabeçalho de grupo | `#AEBEC3` / `#F4F4F2` / `#6F868C` | igual |
| sucesso / erro / info | `#2EA05A` / `#D64545` / `#2F7ED8` | `#5FCF8A` / `#FFB3B3` / `#5AA2E8` |
| raio | cartão 10 · botão/campo 7 · modal/login 16 | igual |
| sombra | só no hover: `0 1px 2px rgba(13,13,14,.05), 0 8px 24px rgba(13,13,14,.04)`; pop: `0 4px 12px rgba(13,13,14,.1), 0 16px 48px rgba(13,13,14,.1)` | `rgba(0,0,0,.3–.42)` |

Contraste: mostarda **não** serve como cor de texto sobre branco (≈1,9:1). Texto em mostarda só sobre fundo escuro
(menu, login, ink); no claro, mostarda é fundo (botão, selo, traço) com texto ink.

## Tipografia
- **Inter** na interface; **JetBrains Mono** em rótulos, trilha, teclas e números de código.
- Título da página 21px/800, `letter-spacing -0.02em`. Saudação/hero 30px/800 `-0.9px`. Título de cartão 15–16,5px/700.
- **Kicker**: mono 10,5–11px, MAIÚSCULO, `letter-spacing .12–.18em`, cor faint (no escuro: mostarda).
- Trilha do topo ("HUB SOFTCOM › INÍCIO"): mono 10,5px MAIÚSCULO `.14em`, faint.
- Rótulo de campo 12,5px/600 muted. Descrição 13,5px muted, `line-height 1.5`.

## Medidas (lidas do Hub logado em 21/11/2026)
- Menu lateral **264px**; lista com padding 8×12×12; item 13,5px/400 (ativo 600), padding 7×10, ícone 17px e
  espaço ícone→texto 11px, raio 8; cabeçalho de grupo padding 10×10×5.
- Topo 71px, padding 12×26; trilha com margem inferior 3px.
- Conteúdo com padding **34×38**; tela inicial com largura máx. 1080px.
- Título de seção ("MÓDULOS"): mono 10,5px MAIÚSCULO `.12em` faint, margem 4×0×12 (24 acima quando vem depois de bloco).
- Cartão padding 20×20×22; topo do cartão (ícone) margem inferior 16; nome 16,5/700 margem inferior 6;
  descrição 13,5px, entrelinha 20,25 (1,5). Grade de cartões com espaço de 16px.
- No Super Softcom os itens do menu têm legenda (`.nav-desc`): no Hub ela quebra linha inteira, nunca "…".

## Componentes
- **Menu lateral**: fundo petróleo, marca "Hub Softcom" 14,5/700 + subtítulo mono 9,5px mostarda, cabeçalhos de grupo
  MAIÚSCULOS 10,5/700 `.12em` `#6F868C`, item 13,5px raio 8 padding 7–9×10, ativo `#355560` texto branco 600 com
  ícone mostarda; logo "by softcom" no rodapé.
- **Barra do topo**: branca, padding 12×26, título + trilha à esquerda; busca 40px (`#FAFAFA`, borda, raio 7) com
  tecla `Ctrl K` em mono (raio 5, borda); ícones de tema e notificação; avatar 34px quadrado ink raio 8, iniciais mono.
- **Cartão de módulo**: branco, borda 1px, raio 10, padding 20×20×22; ícone 42px em quadrado ink raio 10 com ícone
  mostarda; nome 16,5/700; descrição muted 13,5; estrela de favorito no canto; no hover sobe 2px, ganha sombra e
  mostra seta "→" mostarda.
- **Traço mostarda** 42–48×4px raio 2 acima do título de destaque (boas-vindas, login).
- **Botões** 40px, raio 7, 14px/600 `-0.01em`: primário mostarda com texto ink (hover `#C79C00`); "ink" preto com
  texto branco; "ghost" branco com borda forte; perigo vermelho; bloco 46px no login; `:active` desce 1px.
- **Campo** 46px, raio 7, borda forte; foco = borda ink + halo `0 0 0 3px rgba(227,180,0,.18)`; ícone à esquerda faint.
- **Selos** 20–22px, raio 5, 10,5px/700 MAIÚSCULO `.06em`: primário mostarda, suave manteiga (texto `#6B5A00`),
  escuro ink, "on" verde 13%, "off" cinza 16%.
- **Abas / modos** ("segmented"): trilho `#FAFAFA` com borda e raio 10, padding 4; item ativo branco com borda e sombra.
- **Modal**: raio 16, borda, sombra pop; cabeçalho 18×20 com ícone mostarda e título 16/700; rodapé à direita.
- **Gaveta lateral (drawer)** para detalhe de cliente: nome 18/800, subtítulo faint 11,5.
- **Estado vazio**: centralizado, ícone, título 16/700, texto 13,5 muted, largura máx. 360.

## Login
Duas colunas (1,05fr | 1fr). Esquerda escura `#16262C` com foto + degradê escuro e brilho mostarda no canto inferior
esquerdo; marca no topo; traço mostarda, kicker mono mostarda, título 46px/800 com a parte final em mostarda, texto
`#D6DDE0`; rodapé mono MAIÚSCULO `.12em`. Direita: fundo `#F1F1F0`, cartão 380px raio 16 padding 36×34, título 26/800,
seletor de modo em "segmented", campos 46px, botão primário mostarda em bloco, dica faint 11px.

> Conferido no CSS do Hub logado (27/11/2026): tokens acima (:root) estão certos; NÃO ajustar por print (o print desloca cor). Menu = var(--side-bg) + ::before com radial-gradient(130% 50% at 15% -8%, rgba(227,180,0,.12)…), radial(90% 40% at 90% 108%, .05) e linear(rgba(255,255,255,.035), transparent 22%, rgba(0,0,0,.14)); borda direita rgba(0,0,0,.22); ativo ::before 3px, top/bottom 6px, left -12px, raio 0 3 3 0; item folha 13,5/400 padding 7×10 gap 10. Escuro [data-theme=dark] é GRAFITE: bg #212629, surface #2a3134, surface-2 #333a3d, texto #F2F4F3/#aab2b5/#7d878c, borda #394044/#4b5458, menu #191d1f, hover #292f32, ativo #323a3e, texto menu #b2babd, borda menu #2d3337. Selos: on rgba(46,160,90,.13)+#1F8048, soft #F6E6A6+#6B5A00, warn rgba(214,69,69,.13)+#D64545. .btn 40px 14/600 raio 7 (.sm 38/13), .topbar-search 40px #FAFAFA borda #E6E6E4, .icon-btn 40 raio 9, .rel-table th 11px .06em muted, células 11×12.
