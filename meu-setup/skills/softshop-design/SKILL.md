---
name: softshop-design
description: Melhora o visual de toda tela do front SOFTSHOP (Access 2003) que for editada — grade limpa no estilo aprovado pelo usuário, faixas alternadas sem traço/linha branca, campos digitáveis em amarelo, botões no padrão Softcom, setas navegando linhas — e prova com print antes/depois. Use sempre que mexer numa tela do SOFTSHOP (Trator, migração 9.26) ou quando o usuário disser "melhora o design", "tá estranho", "linha branca", "cinza escuro", "botão afastado".
---

# Design de tela SOFTSHOP (aplicar em toda tela mexida)

Base: "Estilo de grade aprovado" e "Checklist obrigatório de design e desempenho" em `softcom/migracao-2003.md`.
Teste e prova: skill `softshop-testar`.

## Grade (subformulário contínuo)

- **Altura da linha múltipla de 15 twips** (1 px = 15 twips a 96 dpi): 315 = 21 px, 435 = 29 px. Fora disso a faixa
  alternada (`clsAlternateColor`, pinta em pixel inteiro) desalinha e aparece traço por linha.
- Controles que pintam fundo/borda (caixas `Rectangle`, texto de destaque) com **Top 0 e Height = altura da linha**:
  sobra entre caixa e linha vira "linha branca estranha".
- Bordas: nenhuma nos campos (`BorderStyle 0`); separador, se preciso, claro (`14540253`), nunca `4210752` escuro.
- Campo só leitura: `BackStyle 0` (a faixa aparece). Campo digitável: amarelo `13434879` (`BackStyle 1`).
- Cinza alternado claro: `OnLoad = [Event Procedure]` com
  `Util_AlternateColor_SetFormLoad Me` → `Me.Section(acDetail).BackColor = 15132390` → `Set fbc = New clsAlternateColor: fbc.SetForm Me`
  (`Private fbc As clsAlternateColor` tem de estar no topo do módulo; declaração depois de procedimento não compila).
- Setas: `KeyPreview = True`, `OnKeyDown = [Event Procedure]`, `Form_KeyDown` com ↓/↑ sem Shift →
  `Dirty = False`, `Recordset.MoveNext/MovePrevious` (EOF/BOF volta), `KeyCode = 0`. Não pôr em grade cujo combo
  precisa da seta para a lista (autocomplete).
- Títulos: mesmo Left/Width da coluna, mesma altura, sem ":"; números à direita, texto/código à esquerda.

## Tela

- Botões no padrão Softcom: copie `PictureData` de botão nativo (Aplicar/Limpar Filtros, Fechar, Novo); imagem nova
  gerada com PIL no mesmo estilo (DIB = BMP sem os 14 bytes do cabeçalho). Botões do mesmo grupo colados, mesma altura.
- Rótulo de botão centralizado (`TextAlign 2`), largura igual ao botão.
- Sem moldura dupla (caixa atrás de botão), sem área branca sobrando, telas centralizadas.

## Como aplicar

Script COM próprio (modelo `trator/novo/of_fix/aplicar_of.py`): abre a cópia, `OpenForm(nome, 1)` (estrutura),
muda `Controls(...)`/`Section(0)`, código por `Module.ProcStartLine/InsertLines` (no fim do módulo), fecha com
salvar. Backup `trator_v2c_antes_<assunto>.mdb` antes. Depois: compilar, testar em uso, print com zoom antes/depois,
sobreposição igual ou menor que antes, tempo de abertura igual ou melhor.
