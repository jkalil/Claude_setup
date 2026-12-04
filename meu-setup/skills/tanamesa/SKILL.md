---
name: tanamesa
description: "Gera o pacote mensal do programa Tá na Mesa (refeição R$ 13,31, meta diária de cupons) para o contador Paulo: matriz com aba Conferência, primeiro e último cupom, relatório analítico, cupons em PDF (DANFCE), resumo em imagem e Declaração Mensal de Fornecimento de Refeições. Use quando o usuário disser \"tanamesa\", \"tá na mesa\", \"gera os relatórios de <cliente>\" com XMLs de NFC-e em G:\\APP\\PauloContador\\mesNN\\<cliente>, \"declaração mensal de refeições\", \"meta diária\"."
---

# Tá na Mesa (pacote mensal do Paulo Contador)

Responder em pt-BR. Tudo fica em `G:\APP\PauloContador`. Scripts em `_ferramentas\`. Para venda comum, sem meta, use o skill **conferencia**.

## Entrada e saída

- Entrada: `mesNN\<cliente>\` com zip/rar das NFC-e (exportação do Softcom). O usuário diz a pasta de saída (`<cliente>_saidas`).
- Saída, tudo solto na pasta (sem subpasta por CNPJ):
  - `matriz_AAAA-MM.xlsx` (abas Matriz, Conferência, Por série, Notas dias divergentes, Auditoria)
  - `primeiro_ultimo_AAAA-MM.xlsx`
  - `NFCe_<CIDADE>_AAAA-MM.pdf` (cupons separados por dia útil)
  - `Relatorio Analitico - <CIDADE> - <CNPJ> - AAAA-MM.pdf`
  - `Declaracao - <CIDADE> - <CNPJ> - AAAA-MM.pdf` (2 páginas, layout do modelo, Calibri)
  - `resumo_AAAA-MM.png`
  - `_pacotes\<CNPJ>_AAAA-MM\` (zip dos XMLs, CSV manifesto, `xml adicional` = o que passou da meta)

## Passos

1. Extrair cada arquivo em `<cliente>\xml\<n>\` com `"/c/Program Files/7-Zip/7z.exe" x -y -o<dir> <arq>`. XML avulso solto na pasta do cliente: copiar para `xml\avulso\`. Se o usuário trocar os arquivos, apagar `xml\` e a pasta de saída antes de refazer.
2. Perfilar antes de rodar (script Python curto): CNPJs, chaves únicas, cStat (100/150 autorizada), séries, contagem por dia, `qCom` (cupom com 2 refeições), formas de pagamento. Zips duplicados (mesmas chaves) devem ser avisados ao usuário.
3. Rodar, com `PAULO_ENTRADA=<cliente>\xml` e `PAULO_SAIDA=<saida>`:
   ```bash
   cd "G:/APP/PauloContador"
   export PAULO_ENTRADA="G:/APP/PauloContador/mesNN/<cliente>/xml" PAULO_SAIDA="G:/APP/PauloContador/mesNN/<saida>"
   python _ferramentas/matriz_setembro.py AAAA-MM
   ./.venv/Scripts/python.exe _ferramentas/gerar_pdf_nfce.py <CNPJ> <META> AAAA-MM [--permitir-incompleto]
   python _ferramentas/relatorio_analitico.py AAAA-MM
   python _ferramentas/declaracao.py AAAA-MM
   ```
   - `gerar_pdf_nfce.py` roda no `.venv` (BrazilFiscalReport). Os outros rodam no `python` do sistema (openpyxl, pymupdf).
   - Um `gerar_pdf_nfce.py` por CNPJ; podem rodar em paralelo.
   - `<META>` vem da saída da matriz (`meta/dia N`): tabela `META` do `matriz_setembro.py` ou a quantidade diária mais frequente nos XMLs.
   - Fonte da meta: planilha do usuário `mesNN\clientes_quantinhas.xlsx` (Cidade, CNPJ, Tipo, Razão Social, URL, **quantidade** = meta/dia).
     Quando ela mudar, gravar a meta nos dois lugares e manter iguais: tabela `META` do `matriz_setembro.py` e
     `cadastro_declaracao.json` › `nfe_tanamesa.meta_dia` (backup antes). Feito 02/12/2026 com 11 CNPJs (Lucena 1-5, Padre Pio 1-4,
     Condado, Iderlan). G R Alimentos (Cacimbas, Salgadinho, Desterro) não estão na planilha: meta ainda sai dos XMLs.
   - Dia útil abaixo da meta: só gera com `--permitir-incompleto`. Avisar o usuário.
4. Conferir e relatar: tabela por empresa (meta, cupons no pacote, valor, primeiro → último, situação) e os pontos de atenção da aba Conferência.

## Regras de negócio (decididas pelo usuário)

- Nota válida: NFC-e com cStat 100 ou 150. Sem protocolo fica fora (avisar).
- Por dia útil entram as primeiras `<meta>` notas por horário; as seguintes vão para `xml adicional`. Um dia não compensa outro. Sábado, domingo e feriado (`FERIADOS`) ficam fora.
- Primeiro e último número: só da **série principal** (a de mais cupons). Nota de outra série é "complemento": entra no PDF e no analítico, nunca vira o primeiro/último (não pode virar "1 a 18574").
- Conta do cliente: `último − primeiro + 1`, menos as lacunas, mais o complemento, dá o total autorizado. A aba Conferência mostra isso passo a passo.
- Declaração:
  - O subsídio é sempre o padrão `SUBSIDIO_PADRAO = 12.31` por refeição (`declaracao.py`). Ignorar a forma de pagamento do XML (tPag 15/16 variam e há erro de digitação).
  - Refeições = soma de `qCom` (cupom com 2 marmitas conta 2).
  - Item b) = primeira e última da série principal. Item c) fica "R$ XXXX" como no modelo.
- Responsável, CPF, razão curta, município com acento e endereço do cadastro ficam em `_ferramentas\cadastro_declaracao.json`. Campo vazio = usa o XML (responsável e CPF saem em branco).
  - Validar os dígitos do CPF antes de gravar.
  - Falta responsável: procurar em `G:\APP\Supersoftcom\data\supersoftcom.db`, tabela `cliente` (campo `extra` → `portal.responsavel`). Lá não há CPF: pedir ao usuário.

## Declaração complementar (cupom reaproveitado)

Quando o contador da SEFAZ manda reaproveitar um cupom que passou da meta para cobrir um dia que faltou 1:
```bash
PAULO_SAIDA=<saida> ./.venv/Scripts/python.exe _ferramentas/declaracao_complementar.py AAAA-MM <CNPJ> <nº reaproveitado>
```
- Gera `Declaracao Complementar - <CIDADE> - <CNPJ> - AAAA-MM.pdf`, lendo o manifesto do pacote.
- Página 1: identificação, o texto "no dia X faltou 1 cupom; nos dias Y e Z passaram", o quadro reaproveitado / não utilizado (série, nº, emissão, valor, chave) e a assinatura com nome e CPF.
- Depois vêm os DANFCE dos cupons que passaram.
- Não mexe no pacote, no analítico nem na declaração mensal.
- Primeiro caso: Silas 11/2026, nº 11410 reaproveitado para 23/11 e nº 13412 não utilizado.

## Armadilhas

- PDF ou xlsx aberto no Windows dá `Permission denied`: pedir para fechar, ou gerar em temp e copiar.
- Saída de verificação com acentos: usar `PYTHONIOENCODING=utf-8`.
- Edição de script com acento via `python -c` no bash falha: usar Edit/Write ou heredoc em arquivo.

## NF-e de finalização do mês (CFOP 5929)
Depois do pacote, a NF-e para a Secretaria usa a quantidade e o primeiro/último cupom daqui. Modelo e texto do empenho: skill **configurar** → `nfe-mensal-tanamesa.md`.
