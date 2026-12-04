---
name: organizar-conversas
description: "Organiza as conversas do Claude desktop (aba Code) na barra lateral: põe cada uma na pasta (grupo) certa, renomeia pelo assunto real e aponta o que pode virar skill. Use quando o usuário pedir \"organiza as conversas\", \"coloca nas pastas\", \"renomeia pelo assunto\", \"cria uma pasta pra X\", \"onde está a conversa sobre Y\", \"o que pode virar skill\"."
---

# Organizar conversas

O usuário já pediu isso 6 vezes (26/10, 01/11 duas vezes, 12/11, 28/11 duas vezes). Responder em pt-BR.

## Ferramentas

Carregue de uma vez com ToolSearch:
`select:mcp__ccd_sidebar__list_groups,mcp__ccd_sidebar__create_group,mcp__ccd_sidebar__move_sessions,mcp__ccd_session_mgmt__list_sessions,mcp__ccd_session_mgmt__set_session_title,mcp__ccd_session_mgmt__list_events,mcp__ccd_session_mgmt__search_session_transcripts`

- `list_sessions {limit: 100}` traz título, `cwd` e `group` de cada conversa.
- `list_events {limit: 3-6}` mostra o fim de uma conversa. O fim nem sempre mostra o assunto. Para o começo, leia os primeiros pedidos no JSONL (abaixo).
- Conversa filha (tem `startedBy`) só se move junto com a mãe.
- Se uma mudança for recusada pela permissão, não insista: diga ao usuário qual conversa ficou e para qual pasta ela iria, para ele arrastar.

### Primeiros pedidos de cada conversa (mais rápido que list_events)

Os transcritos ficam em `C:\Users\jkalil\.claude\projects\<pasta-do-cwd>\*.jsonl`, por exemplo `G--APP-estudante` e `g--APP-Supersoftcom`. O id `local_…` da app não é o nome do arquivo. Case pelo título (`ai-title`/`custom-title`) e pela data.

```python
import json,glob,os
for f in sorted(glob.glob('G--APP-estudante/*.jsonl'),key=os.path.getmtime):
    ps=[];title=None
    for line in open(f,encoding='utf-8',errors='ignore'):
        try:o=json.loads(line)
        except:continue
        if o.get('type') in ('custom-title','ai-title'): title=o.get('customTitle') or o.get('aiTitle') or title
        if o.get('type')=='user' and len(ps)<3:
            c=o['message']['content']
            if isinstance(c,list): c=' '.join(x.get('text','') for x in c if isinstance(x,dict) and x.get('type')=='text')
            c=(c or '').strip()
            if c and not c.startswith(('<','[Request','Base directory')): ps.append(c[:140])
    print(title,'|',' // '.join(ps))
```

## Pastas atuais (28/11/2026)

| Pasta | O que vai nela |
|---|---|
| Organização | organizar conversas, renomear, esta skill |
| Super Softcom | o app `G:\APP\Supersoftcom` (CRM: cobrança, OC, prospectados, dashboard, comissão) |
| Softcom | SOFTSHOP: bases de cliente, ODBC, front Access, migração 9.26, fiscal de cliente, MCP softcomShop |
| SPED AUTORIA | SPEDMILA/SPED, auditoria SEFAZ, legislação, contribuições |
| Estudante (dashboard) | `G:\APP\estudante` (Jarvis): Instagram, cursos, RAG, resumos, estúdio |
| Infra (Zima, VPS, disco) | Zima, srvdev/homelab, VPS, disco cheio, backup, ferramentas do Claude, PC |
| Organizador de Arquivos | `G:\APP\Organizador de Arquivos` |
| Minha Saúde | Saúde 360 |
| Meu Curso | o curso dele, MCPs e skills para o curso |
| Obsidian / Evernote | notas |
| Veloz | plantão do Provedor Veloz |
| Transbordo | transbordo.jkalil.com.br |

O `cwd` engana: muita conversa de Super Softcom ou Softcom rodou em `G:\APP\estudante`. Decida pelo assunto.
**Super Softcom ≠ Softcom:** mexer no app Super Softcom vai em "Super Softcom"; mexer na base ou no front do SOFTSHOP de um cliente vai em "Softcom".

## Título

- pt-BR, até ~60 caracteres, no formato `Projeto/cliente: assunto`. Exemplos: "Farma Arena: inventário e SNGPC", "Super Softcom: card do cliente e regras automáticas de OC".
- Troque títulos vagos ("Olá", "Teste pequeno PDF"), em inglês gerado pela app ("… directory navigation", "… connection setup") ou com erro de digitação.
- Conversa longa muda de assunto: use o assunto principal ou os dois maiores, unidos por "+".
- Não renomeie o que já está bom.

## O que pode virar skill

Vira skill o que se repete em 3 ou mais conversas e tem passo a passo ou armadilha que custou retrabalho. Antes de propor, confira `C:\Users\jkalil\.claude\skills\`: quase tudo de Softcom cabe como arquivo dentro da skill `softcom`, em vez de skill nova.

## Fechamento

Liste as renomeações (antes → depois), o que mudou de pasta e o que foi recusado. Diga o que você não leu inteiro.
