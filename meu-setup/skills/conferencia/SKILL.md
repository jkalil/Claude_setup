---
name: conferencia
description: "Gera os relatórios mensais de conferência de NFC-e SEM meta diária (venda comum de restaurante/comércio) para o contador Paulo: matriz com aba Conferência, primeiro e último cupom, relatório analítico, cupons em PDF (DANFCE) e resumo em imagem, com todas as notas autorizadas do mês, todos os dias. Sem declaração. Use quando o usuário disser \"conferencia\", \"conferência\", \"gera os relatórios de <cliente>\" e o cliente não for do Tá na Mesa (valores variados, venda no fim de semana)."
---

# Conferência de NFC-e sem meta (Paulo Contador)

Responder em pt-BR. Mesmo kit do skill **tanamesa** (`G:\APP\PauloContador\_ferramentas`), em modo sem meta. Se os XMLs forem de refeição de R$ 13,31 com quantidade fixa por dia, é Tá na Mesa: usar **tanamesa**.

## Passos

1. Extrair cada zip/rar em `mesNN\<cliente>\xml\<n>\` (7-Zip: `"/c/Program Files/7-Zip/7z.exe" x -y -o<dir> <arq>`).
2. Perfilar: CNPJs, chaves únicas, cStat, séries (cada caixa é uma série), contagem por dia, produtos. Listar as notas **sem protocolo** (série, nº, data, valor): ficam fora e o usuário precisa saber.
3. Rodar com `PAULO_SEM_META=1` e meta `0` no PDF:
   ```bash
   cd "G:/APP/PauloContador"
   export PAULO_ENTRADA="G:/APP/PauloContador/mesNN/<cliente>/xml" PAULO_SAIDA="G:/APP/PauloContador/mesNN/<saida>" PAULO_SEM_META=1
   python _ferramentas/matriz_setembro.py AAAA-MM
   ./.venv/Scripts/python.exe _ferramentas/gerar_pdf_nfce.py <CNPJ> 0 AAAA-MM
   python _ferramentas/relatorio_analitico.py AAAA-MM
   ```
   - Não rodar `declaracao.py`.
   - `PAULO_SEM_META` precisa estar no ambiente da matriz e do analítico. No PDF, o que liga o modo é a meta `0`.
4. Relatar: notas autorizadas (por série), valor total, primeiro → último, e as notas sem protocolo.

## Como o modo sem meta se comporta

- Todo dia do mês conta, inclusive sábado, domingo e feriado. Nada passa nem falta, e o esperado é o próprio total.
- A Matriz mostra "sem meta". A Conferência diz "sem meta diária (todas as notas do mês)".
- O PDF só cria separador para dias com venda.
- O primeiro/último da Conferência e do resumo usa a série principal (a de mais notas); a outra série aparece como "complemento". O `primeiro_ultimo_AAAA-MM.xlsx` traz uma linha por série.

## Saída

Na pasta `<saida>`, solto:
- `matriz_AAAA-MM.xlsx`
- `primeiro_ultimo_AAAA-MM.xlsx`
- `NFCe_<CIDADE>_AAAA-MM.pdf`
- `Relatorio Analitico - <CIDADE> - <CNPJ> - AAAA-MM.pdf`
- `resumo_AAAA-MM.png`
- `_pacotes\`
