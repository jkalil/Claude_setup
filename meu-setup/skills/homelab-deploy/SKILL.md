---
name: homelab-deploy
description: "Sobe, atualiza ou conserta app na \"VPS local\"/homelab do usuário (srvdev, ssh ubuntu-app, 192.168.18.165) e o põe no painel homelab.siriussys.com.br (Serviços, Abrir logado, senha). Use quando ele disser \"sobe na minha VPS local\", \"coloca no homelab\", \"não aparece no painel\", \"não abre pelo painel\", \"esqueci a senha do homelab\", \"auto login\", \"evolution/n8n na VPS\"."
---

# Homelab (srvdev)

Responder em pt-BR. "VPS local" e "homelab" são o **srvdev**, não o Zima: o usuário corrigiu isso em 02/11/2026, depois que um app foi parar no Zima.

| | |
|---|---|
| Host | `ssh ubuntu-app` (192.168.18.165, Ubuntu, usuário `jkalil` no grupo docker) |
| Zima (NAS, **não** é deploy) | `ssh zima` (192.168.18.163) |
| Apps | `/srv/apps/<nome>/` com `compose.yml` próprio |
| Stacks | `/srv/apps/stacks/<svc>/compose.yml`, rede docker `infra`: evolution (:8085), n8n (:5678), postgres pgvector e redis (só 127.0.0.1), qdrant, rustfs (:9000), mailpit, uptime-kuma, adminer |
| Firewall | ufw libera 8000-9999 e 80/443 só para 192.168.18.0/24 |
| Domínio público | Cloudflare Tunnel por systemd; as rotas ficam no dashboard Cloudflare, sem token de API aqui |

Apps no ar: `painel` (homelab.siriussys.com.br, :8099), `saude360` (saude360.siriussys.com.br, :47360), `minhascaixas`, `evolution-midia`.

## Subir ou atualizar um app

1. Escolha uma porta livre entre 8000 e 9999: `ssh ubuntu-app "docker ps --format '{{.Names}} {{.Ports}}'"`.
2. Envie a fonte com **`scp -r`**. Nunca use `tar … | ssh` quando o usuário for rodar no PowerShell 5.1, porque o pipe corrompe o binário. No Git Bash do Claude o tar com pipe funciona.
3. Rode `ssh ubuntu-app "cd /srv/apps/<nome> && docker compose up -d --build"`. O `&&` só funciona dentro das aspas no PowerShell.
4. Confira `curl -sI http://192.168.18.165:<porta>` e os logs com `docker logs --tail 50 <container>`.
5. O painel lista sozinho todo container, sem cadastro.
6. Domínio público: o usuário cria a rota no Cloudflare. Entregue o hostname e o serviço `http://localhost:<porta>`.

Container não alcança `192.168.18.165` (bloqueado pelo ufw). Dentro do docker, use o nome do serviço na rede `infra`, por exemplo `rustfs:9000`.

Saúde 360: toda mudança termina publicada e conferida no servidor. O usuário não quer receber "falta subir".

## Painel (homelab.siriussys.com.br)

- FastAPI + SQLite, container `painel`, dados em `/srv/apps/painel/data/painel.db`. A fonte fica em `G:\APP\estudante\painel`.
- **Abrir** num container sem domínio monta `https://homelab…:PORTA`, que não abre. Isso não é app quebrado. Para entrar sem senha, cadastre o app em **Abrir logado**: é um formulário de login guardado cifrado.
- Aba **VPS Contabo** (acessos de outra máquina, 143.95.189.12): não tem tela de edição. Para regravar o grupo inteiro: `docker exec -i painel python -m app.cli remotos "VPS Contabo" < lista.json`.
- **Senha esquecida:** `ssh ubuntu-app docker exec painel python -m app.cli senha admin` gera uma senha nova e imprime. Quem roda é o usuário, para a senha não passar pelo chat.

## Evolution

Para ver a apikey: `docker exec evolution printenv AUTHENTICATION_API_KEY`. Não repita a chave no chat.
O histórico completo só chega depois de reconectar o QR. Logout não apaga mensagens; só "excluir instância" apaga.

## Regras

- Não grave senha nem token em código, compose versionado ou chat. Use `.env` no servidor.
- Teste com conta ou dado temporário e apague depois. Nunca use os dados reais do Saúde 360.
- Comandos para o usuário rodar: assuma PowerShell (`$env:USERPROFILE`, `scp -r`, `&&` só entre aspas).
