---
name: softshop-testar
description: Testa EM USO uma tela do front SOFTSHOP (Access 2003) depois de qualquer mudança, antes de dizer que funciona — abre com dados, executa o botão/rotina, confere o efeito no banco de teste, simula teclas, mede tempo, sobreposição e print com zoom. Use sempre que mexer em tela/VBA do SOFTSHOP (Trator, migração 9.26) e quando o usuário disser "testa", "não funcionou", "nada é adicionado", "deu erro ao clicar", "faça os testes".
---

# Teste em uso de tela SOFTSHOP

Regra: nada é "pronto" sem **efeito medido** (linha no banco, valor avaliado, print). Função chamada ≠ botão funcionando:
confira que o resultado aparece **onde o usuário olha** (ex.: Alto Giro gravava em CotacaoMercadorias, mas a Sugestão
lista `GestaoCompras_QtdVendasMes` e o Salvar apaga e refaz — "nada é adicionado").

Ferramentas em `G:\APP\_softcom-fronts\_bin` (detalhes em `LEIA-ME.md` e na skill `softcom` → `migracao-2003.md`).
Rode pelos scripts via Bash (`python -I <script>`); os MCP `softshop2003__*` estouram 900 s quando o Access demora a abrir.

## Roteiro

1. **Antes de mudar**: `testar2003.py <front> <pasta>\t_antes <plano.json>` com `["sobreposicao"]` e print. Guarde contagens.
2. **Siga o dado**: para cada botão pedido, ache no texto exportado (`exportar2003.py`, caminho ABSOLUTO) a tabela que a
   tela mostra (RecordSource do subformulário) e o que os outros botões fazem com ela (Salvar com DELETE, filtros).
3. **Cópia de teste** (nunca o front de trabalho): `cp trator_v2c.mdb of_x\teste.mdb` e funções auxiliares por
   `desenho2003.py teste.mdb plano_aux.json` (`"criar"` de `Public Function` na tela), por exemplo:
   - marcar itens de lista: `Me.lst.Selected(1) = True` e devolver `ItemData`;
   - simular tecla: `Form_KeyDown 40, 0` e devolver `Recordset.AbsolutePosition` antes → depois;
   - variável global sem setter (ex. `OrdemSelecionada`): função na tela aberta antes que atribui.
4. **Plano do teste** (`testar2003.py`): `{"tela", "antes": ["GestaoCompras_SetCotacaoSelecionada(1870)"], "espera",
   "depois": [["avaliar", "[Forms]![T].Fn(0)"], ["metodo", "Proc", true], ["sobreposicao"]]}`. Telas ficam abertas
   na ordem do plano (abra a tela-mãe primeiro).
5. **Banco** (`sqlcmd -S "localhost\SQLEXPRESS,5433" -E -C -d BaseTrator926`, `MSYS_NO_PATHCONV=1`): conte linhas antes/depois,
   confira repetição (2ª chamada não duplica) e **apague as linhas de teste** no fim (por ID).
6. **Print com zoom**: recorte e amplie com PIL (`crop` + `resize(NEAREST)`) a área mexida; compare com o print do
   usuário (leia pixels em linhas: `px[x,y]` ao longo da linha mostra faixa/traço/borda).
7. **Compilar** o front de trabalho (`compilar2003.py` → `compilado: True`).
8. Registrar no `ESTADO.md` do cliente: o que foi medido e o que **não** foi testado (tecla real, clique real).

## Armadilhas já pagas

- `Application.Eval` chama a função **2 vezes**: use contador `Static` e leia o par de valores.
- Diálogo "Windows Installer / configura o Office 2003" na abertura: atrasa; o script espera. Se exportar der
  `'NoneType' has no attribute 'SaveAsText'`, rode de novo (o Access não registrou a tempo).
- Filtro de tela que "não traz nada": confira os DADOS antes do código (ex.: loja FILIAL sem venda no período).
- `If ... Then a: b` numa linha só: tudo depois do `Then` é condicional.
- Erro OLE ao avaliar função de outra tela depois de `RecordSource` trocado: confira pelo banco, não pela tela.
- Nunca matar Access do usuário; entrega só por `entregar.sh` (recusa com `.ldb`).
