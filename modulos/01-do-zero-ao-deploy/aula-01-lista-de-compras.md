# Aula 1 — Minha lista de compras

> Hoje você vira chefe. O Claude é o seu programador.

## O que vamos construir

Uma lista de compras que abre no seu navegador:

- Você escreve "leite" e aperta Enter. O leite entra na lista.
- Você clica no leite. Ele fica riscado: já comprou.
- Você fecha e abre de novo. A lista continua lá.

Tudo roda no **seu** computador. Sem internet, sem servidor.

## Passo 1 — Criar o projeto

1. Dê dois cliques no botão **Novo projeto** da sua área de trabalho.
2. Escreva `lista-de-compras` e aperte **Enter**.
3. Na primeira vez ele pergunta seu nome e e-mail. É para o histórico do Git.

Ele cria a pasta `C:\Users\SEU-NOME\Projetos\lista-de-compras` já arrumada:

| O que tem | Para que serve |
|---|---|
| `CLAUDE.md` | As regras que o Claude segue neste projeto |
| `.claude/padroes/` | Os manuais: código, tela, segurança, Git, documentação |
| `src/` | Onde o código do app vai morar |
| `docs/` | O plano, onde paramos e por que escolhemos assim |

Pense no `CLAUDE.md` como o combinado da casa. O Claude lê antes de começar.

## Passo 2 — Abrir a pasta no Claude

1. Abra o Claude e vá na aba **Code**.
2. Escolha a pasta `C:\Users\SEU-NOME\Projetos\lista-de-compras`.

O Claude só mexe na pasta que você mostrar para ele.

## Passo 3 — Fazer o pedido

Copie e cole para o Claude:

```text
Crie uma lista de compras em um único arquivo src/index.html, sem instalar nada.
- Uma caixa de texto: escrevo o item, aperto Enter e ele entra na lista.
- Clicar no item risca ele. Um botão de lixeira apaga o item.
- Um botão "Limpar comprados" apaga os riscados.
- A lista fica salva no navegador quando eu fecho e abro de novo.
- Letras grandes, bonito e fácil de usar no celular também.
Quando terminar, abra o src/index.html no meu navegador.
```

O Claude vai pedir licença para criar o arquivo. Clique em **Permitir**.

## Passo 4 — Brincar

Coloque 3 coisas na lista. Risque uma. Feche o navegador. Abra o `src/index.html` de novo.

A lista continuou lá? **Você acabou de criar seu primeiro app.**

## Passo 5 — Pedir mudanças

Agora é só conversar. Experimente pedir:

- "Coloque a quantidade de cada item."
- "Mude a cor para verde."
- "Mostre quantos itens faltam comprar."

Não gostou? Diga: "desfaça a última mudança".

## O que você aprendeu

- Você não precisa saber programar para começar. Precisa saber **pedir**.
- Pedido bom é claro: diz **o que** quer e **como** você vai usar.
