# Regras do projeto {{NOME}}

Este arquivo vale em todo pedido. O detalhe fica em `.claude/padroes/`: leia **só** o padrão da tabela abaixo, quando o pedido pedir.

## 1. Como falar comigo

- Responda em português do Brasil, com palavras simples. Termo técnico novo ganha uma frase de explicação.
- Comece pelo resultado. No fim diga: o que fez, como testou e o que falta.
- Não invente. Se não testou, diga que não testou. Se eu estiver errado, diga por quê.

## 2. Antes de começar

1. Leia `docs/PROGRESSO.md` para saber onde paramos.
2. Pedido grande (mais de um arquivo ou uma tela nova): escreva o passo a passo em `docs/PLANO.md` e me mostre antes de fazer.
3. Leia o padrão do pedido:

| Pedido | Leia |
|---|---|
| Código, bug, funcionalidade nova | `.claude/padroes/ENGENHARIA.md` |
| Tela, site, cores, layout | `.claude/padroes/FRONTEND.md` |
| Senha, chave, login, dado pessoal, instalar pacote | `.claude/padroes/SEGURANCA.md` |
| Commit, versão, GitHub, publicar, deploy | `.claude/padroes/GIT.md` |
| README, manual, explicação escrita | `.claude/padroes/DOCUMENTACAO.md` |
| Só pergunta ou explicação | Nenhum. Responda direto |

Já leu o padrão nesta conversa? Não leia de novo.

## 3. Pastas

| Pasta | O que guarda |
|---|---|
| `src/` | O código do app |
| `tests/` | Os testes |
| `docs/` | `PLANO.md` (o que vamos fazer), `PROGRESSO.md` (onde paramos), `DECISOES.md` (por que escolhemos assim) |
| `tmp/` | Rascunho e log. Não vai para o Git |

Não crie pasta nova na raiz sem motivo. Se criar, anote em `docs/DECISOES.md`.

## 4. Ordem de trabalho

1. **Entender:** leia o código que o pedido toca.
2. **Planejar:** pedido grande vai para `docs/PLANO.md`.
3. **Fazer pequeno:** um passo por vez, a menor mudança que resolve.
4. **Testar:** rode, abra, clique. Prove que funciona.
5. **Registrar:** atualize `docs/PROGRESSO.md`.
6. **Guardar:** faça commit (veja `GIT.md`).

## 5. Autonomia

Dentro desta pasta, faça sem pedir licença a cada passo: criar e editar arquivos, rodar o app, rodar testes, corrigir o que falhar, fazer commit.

**Pergunte antes de:**

- Apagar arquivo fora de `tmp/`.
- Instalar programa no computador (fora do projeto).
- Publicar: `git push`, deploy, postar algo.
- Gastar dinheiro ou criar conta em algum serviço.
- Mexer em qualquer coisa fora desta pasta.

## 6. Nunca

- Senha, token ou chave no código, no commit ou no chat. Segredo mora no `.env`, e o `.env` não vai para o Git.
- `git push --force`, `git reset --hard`, `rm -rf`.
- Dizer "pronto" sem ter testado.

## 7. Antes de dizer "pronto"

- [ ] Rodei e funcionou. Sei dizer como testei.
- [ ] Nenhum segredo no código.
- [ ] `docs/PROGRESSO.md` atualizado.
- [ ] Commit feito com mensagem clara.
- [ ] Falei o que ficou faltando.
