# Padrão de Git

## Commit

- Um commit por passo que funciona. Não junte coisas diferentes.
- Mensagem em português, no imperativo, curta: `Adiciona botão de apagar item`.
- Antes do commit, olhe o que vai entrar (`git status`, `git diff`). Nada de `.env`, `tmp/` ou arquivo gigante.

## Branch

- `main` sempre funciona.
- Mudança grande vai numa branch: `git switch -c tela-de-login`. Terminou e testou: junta na `main`.

## Publicar (pergunte antes)

- `git push`, criar repositório no GitHub, deploy e release só com o meu "pode".
- Repositório novo nasce **privado**. Público só se eu pedir.
- Nunca `git push --force` nem `git reset --hard`.

## Versão

- Use `1.0.0`: o último número sobe em correção, o do meio em novidade, o primeiro quando quebra algo antigo.
- Cada versão publicada ganha uma linha em `docs/PROGRESSO.md`.
