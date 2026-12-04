# Aula 0 — Preparando o computador

> Hoje a gente não programa nada. Hoje a gente arruma a mochila.

## O que vai acontecer

Pense numa cozinha. Antes de cozinhar, você precisa de panela, fogão e um ajudante.

- **Git** é a caixinha que guarda cada versão do seu trabalho.
- **Node.js** é o motor que faz programas rodarem.
- **Claude** é o seu ajudante. Você fala, ele faz.
- **Plugins e skills** são truques que eu ensinei ao Claude:
  - **ui-ux-pro-max** e **frontend-design** deixam seus apps bonitos.
  - **ponytail** faz o Claude escrever pouco código e código simples.
  - **caveman** faz o Claude responder curto e direto.
  - **GSD** ajuda a planejar projetos grandes. Ele fica para mais tarde.
- **MCP** são mãos extras para o Claude:
  - **context7** busca o manual atualizado de cada ferramenta.
  - **playwright** e **chrome-devtools** deixam o Claude abrir o navegador e testar o seu app.

Você não precisa instalar nada disso sozinho. Um arquivo faz tudo.

## Antes de começar

- Computador com **Windows 10 ou 11**.
- Internet ligada.
- Uma conta no Claude com plano **Pro** ou maior. É ele que libera a aba **Code**.

## Passo 1 — Abrir a "telinha preta"

1. Aperte a tecla **Windows** e a tecla **R** juntas.
2. Escreva `cmd`.
3. Aperte **Enter**.

Abriu uma janela preta? Ela se chama **Prompt de Comando**. Não tenha medo dela.

## Passo 2 — Colar o comando mágico

Copie esta linha inteira, cole na janela preta (botão direito do mouse cola) e aperte **Enter**:

```bat
curl -L -o "%TEMP%\instalar.cmd" https://raw.githubusercontent.com/jkalil/Claude_setup/main/instalador/instalar.cmd && "%TEMP%\instalar.cmd"
```

Se o Windows perguntar **"Deseja permitir que este aplicativo faça alterações?"**, clique em **Sim**.

## Passo 3 — Esperar

O instalador mostra 6 passos. Pode levar uns 15 minutos.

No passo 6 aparece uma lista. Cada linha com ✔ é um truque que deu certo.

No fim aparece **PRONTO!** e o Claude abre sozinho.

## Passo 4 — Entrar no Claude

1. Clique em **Entrar** e use sua conta.
2. No alto da janela, clique na aba **Code**.

## Conferindo

- [ ] Apareceu **PRONTO!** na janela preta.
- [ ] O Claude abriu e você entrou na sua conta.
- [ ] Apareceu o botão **Novo projeto** na sua área de trabalho.

Tudo marcado? Mochila pronta. Na próxima aula a gente cria seu primeiro app.

## Deu errado?

| O que apareceu | O que fazer |
|----------------|-------------|
| Abriu a Microsoft Store | Clique em **Instalar** ou **Atualizar** e rode o comando mágico de novo |
| `[X] Algo deu errado` | Tire um print e mande no grupo do curso |
| `'curl' não é reconhecido` | Seu Windows é muito antigo. Atualize o Windows |
