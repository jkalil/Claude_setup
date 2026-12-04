# Padrão de segurança

## Segredos

- Senha, token e chave de API ficam no arquivo `.env`, nunca no código.
- O `.env` está no `.gitignore`. Para mostrar quais variáveis existem, crie um `.env.example` com os nomes e **sem** os valores.
- Vazou um segredo num commit? Troque o segredo no serviço. Apagar o commit não basta.
- Nunca mostre um segredo no chat nem no log.

## Dados que vêm de fora

- Tudo que o usuário digita pode ser malicioso. Para mostrar na tela, use `textContent`, nunca `innerHTML` com texto do usuário.
- Banco de dados: use consulta com parâmetro, nunca junte texto do usuário na SQL.

## Dados pessoais

- Guarde só o que precisa. Nome, CPF, telefone e endereço são dados pessoais (LGPD).
- Dado pessoal não vai para log, print nem exemplo.

## Instalar pacote

- Antes de instalar: o pacote é conhecido? Tem manutenção recente? Muita gente usa?
- Instale só no projeto, nunca no computador inteiro sem perguntar.
- Desconfie de nome parecido com um famoso (`reactt`, `lodahs`).

## Ferramentas de IA

- Skill, plugin ou MCP de terceiro: leia o que ele faz antes de instalar.
- MCP que pede chave de acesso recebe a chave pelo `.env` ou pela config, nunca colada no chat.
