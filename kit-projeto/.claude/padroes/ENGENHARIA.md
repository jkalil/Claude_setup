# Padrão de engenharia

## Escolher a ferramenta

- Comece pelo mais simples que resolve: HTML + CSS + JavaScript puro antes de framework.
- Antes de instalar uma biblioteca, veja se a linguagem já faz. Biblioteca nova exige motivo em `docs/DECISOES.md`.
- Use a versão estável (LTS) das ferramentas.

## Escrever código

- Nomes que explicam: `adicionarItem`, não `fn1`.
- Uma função faz uma coisa. Passou de 40 linhas? Divida.
- Comentário só para explicar o **porquê**, nunca o quê.
- Siga o estilo que o projeto já tem.
- Não deixe código morto, `console.log` de teste nem arquivo sem uso.

## Erros

- Todo dado que vem de fora (o que o usuário digita, arquivo, internet) pode vir errado. Confira antes de usar.
- Erro mostra mensagem que uma pessoa entende: "Escreva o nome do item", não `undefined`.
- Nunca engula erro calado: mostre ou registre.

## Testar

- Corrigiu um bug? Primeiro reproduza. Depois corrija. Depois prove que sumiu.
- Lógica com regra (conta, filtro, validação) ganha um teste em `tests/`.
- Tela: abra no navegador e clique em tudo que mudou. Teste também no tamanho de celular.
- Diga sempre **como** testou.

## Mudança pequena

- Mexa só no que o pedido precisa. Arrumação extra vira outro pedido.
- Mudou o nome de algo? Procure todos os lugares que usam.

## Dados

- Dado do usuário não pode sumir. Antes de mudar o formato salvo, faça o código ler o formato antigo também.
- Apagar dado em massa: pergunte antes.
