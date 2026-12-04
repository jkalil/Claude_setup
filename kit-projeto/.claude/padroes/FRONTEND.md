# Padrão de frontend

## Antes de desenhar

- Quem vai usar e em qual tela? Celular primeiro, depois computador.
- Qual é a ação principal da tela? Ela fica grande e fácil de achar.

## Visual

- Até 2 fontes. Texto do corpo com pelo menos 16px.
- Espaço é amigo: use múltiplos de 8px para margens e espaçamentos.
- Até 3 cores principais. Contraste do texto com o fundo de pelo menos 4,5 para 1.
- Fuja da "cara de IA": nada de gradiente roxo genérico, emoji decorando tudo e card dentro de card.

## Estados

Toda tela pensa em quatro situações:

1. **Vazio:** a lista não tem nada. Diga o que fazer: "Adicione seu primeiro item".
2. **Carregando:** mostre que está trabalhando.
3. **Erro:** diga o que houve e como resolver.
4. **Cheio:** muito item não pode quebrar a tela.

## Acessibilidade

- Todo botão funciona com o teclado (Tab e Enter).
- Imagem tem `alt`. Campo tem `label`.
- Botão de ícone tem nome: `aria-label="Apagar item"`.
- Área de toque com pelo menos 44px.

## Conferir

- Abra no navegador e tire um print.
- Teste com largura de 375px (celular) e de 1280px (computador).
- Veja o console do navegador: zero erro vermelho.
