---
name: veloz-plantao
description: "Plantão do Provedor Veloz (ISP na PB: POPs Alhandra, Conde, Caapora, Jacumã). Ler o Grafana/Zabbix (grafana.provedorveloz.com.br), dizer se há incidente e onde, e mexer no painel de plantão em G:\\APP\\Veloz_RedeDiagnostico. Use quando o usuário falar \"veloz\", \"plantão\", \"caiu a internet\", \"clientes offline\", \"BGP\", \"PPPoE caiu\", \"PON caiu\", \"o que está vermelho no grafana\", \"painel da veloz\"."
---

# Plantão Veloz

Responder em pt-BR. O material fica em `G:\APP\Veloz_RedeDiagnostico`. **Leia o README de lá primeiro**; esta skill é o atalho.

| Arquivo | Uso |
|---|---|
| `01_SUPER_IMPORTANTES.md` | os 10 números, valor normal e o que fazer quando ficam vermelhos |
| `02_TOPOLOGIA.md` | links, EDGEs, switches, OLTs e CGNAT, com IPs e interfaces |
| `03_MAPA_GRAFANA.md` | os 48 dashboards e quando abrir cada um |
| `04_ESTADO_2026-11-20.md` | o que já estava errado no levantamento. Não é incidente novo. |
| `painel/` | painel de plantão (semáforo + bip) |

## Regra de ouro

**Só leitura.** O usuário `jonatha` é Viewer no Grafana 7.5.17. Nunca tente alterar Grafana, Zabbix ou equipamento.
Investigue **de cima para baixo**: link → BGP → EDGE/PPPoE → switch → OLT/PON → cliente. Quando um nível de cima cai, os de baixo caem junto.

## Ler o Zabbix pelo Grafana

No browser pane, com o Grafana já logado pelo usuário:

```js
await fetch('/api/datasources/1/resources/zabbix-api', {
  method: 'POST', headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({datasourceId: 1, method: 'trigger.get',
    params: {only_true: 1, monitored: 1, min_severity: 3, output: ['description','priority','lastchange'],
             selectHosts: ['name'], sortfield: 'lastchange', sortorder: 'DESC', limit: 50}})
}).then(r => r.json())
```

- `params` tem que ser **objeto**, não array. Os métodos úteis são `host.get`, `trigger.get` e `item.get`.
- O datasource 6 (DownDetector) falha no DNS. Ignore.

## Atalhos do diagnóstico

- BGP diferente de **6** (Established) = sessão caída.
- PPPoE: o normal é ~4.400 em Alhandra e ~1.450 em Conde. Uma queda de centenas em minutos é incidente.
- ONUs: Dying-gasp = falta de **energia**; LOS/LOBi = **fibra** rompida.
- O link UP FIBRA de Conde é reserva: ~0 bps é o normal dele.
- Itens de ONU são trapper (delay 0). Não estranhe se não houver intervalo de coleta.

## Painel de plantão

- Jeito principal: abrir `painel/favorito.html`, arrastar o botão para os favoritos e clicar nele com o Grafana logado. Não precisa de senha.
- Mudou o `painel.html`? Rode `python painel\gerar_favorito.py` e peça para o usuário arrastar o botão de novo.
- O browser pane **não** alcança o localhost do shell e não age em abas `file://`. Para testar, injete o código na aba do Grafana com `javascript_tool`.
- Jeito alternativo (PC ou TV dedicado): `painel\iniciar_painel.bat`, que abre em `http://127.0.0.1:8780` e usa o token de `veloz.env`. Não mostre esse arquivo no chat.

## Resposta no plantão

Comece pelo veredito ("tudo normal" ou "incidente em X"). Depois dê o nível afetado, o número atual × o normal, desde quando, e o próximo passo do `01_SUPER_IMPORTANTES.md`.
