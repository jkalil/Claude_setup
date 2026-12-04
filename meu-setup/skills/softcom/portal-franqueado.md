# Portal do Franqueado: ações que gravam

Portal: `portaldofranqueado.softcomsistemas.com.br` (PHP/Zend). O mapa completo das telas está em `G:\APP\Supersoftcom\docs\MAPA_PORTAL.md`.
A regra geral da SKILL.md continua: **raspagem só por GET**. Este arquivo cobre as poucas gravações que o usuário pede, e cada uma precisa de confirmação dele.

## Use o código do Super Softcom, não o navegador

| Ação | Função (`G:\APP\Supersoftcom\app\`) |
|---|---|
| Ver a OC antes de mexer | `oc_finalizar.preview(oc_id)` |
| Finalizar (apontamento) | `oc_finalizar.finalizar(oc_id, servico, assunto, chegada, saida, marcada)` |
| Arquivar | `oc_finalizar.arquivar(oc_id, tipo="AG")` |
| Trocar técnico | `oc_finalizar.trocar_tecnico(oc_id, tecnico_id)`; lote em fila: `transferir_lote(ids, tecnico_id)` |
| Encerrar cancelados ou pagos em lote | `encerrar_cancelados(ids)`, `encerrar_pagos(ids)` |
| Regras automáticas (motivo contém X → técnico Y) | `oc_regras.py`, tela Ocorrências › ⚙ Regras |
| OC de SPED gerado | `oc_sped.py`, disparada pelo usuário no app SPED |

Código novo só vale depois de **reiniciar o Super Softcom** (`start.bat`, porta 8765). Pergunte antes de reiniciar.

## Encerrar OC (padrão do usuário)

- Hora Marcada, Chegada e Saída = **08:00**. Assunto **SUPORTE** (sempre). Serviço realizado curto. Enviar (`POST ocorrencia/save`).
- Depois arquivar (`GET ajax/archive/id/N/tipo/AG`). Pelo navegador, o link de arquivar foi bloqueado duas vezes pela permissão: entregue o link para o usuário clicar.
- OC de SPED: o portal não tem assunto "SPED"; use **"TEC SPED"**.
- Arquivar **não** aparece na Agenda: a situação continua ABERTA. Para saber se está arquivada, abra `agenda/detail/id/N` e procure o botão "Desarquivar".
- O detalhe da OC às vezes traz senha do cliente em texto puro. Não copie para log nem para o chat.

## Trocar técnico

- O técnico é o select **`usuario_partner_id`** ("Usuário Partner", 8 usuários da franquia) do `ocorrencia/form`.
- `suporte_ret` ("Valeu", 547 da matriz) **não** é o técnico.
- OC aberta pela matriz (ADM_BOT, Pollyana…) vem sem Usuário Partner marcado.
- Se o portal disser que "já existe OC em transferência", use a fila (`transferir_lote`), uma OC por vez.

## Agenda

- O filtro início/fim é a data de **retorno**, não a de abertura.
- Cada consulta devolve no máximo **50 linhas**. Para ver todas as abertas, leia `status=1` em janelas.

## Cadastrar prospectado (Comercial › Cadastro)

Formulário `comercial/prospectado/form/table/prospectado`, salvo por `POST …/save`.
- WhatsApp (`responsavel_fone`) só aceita dígitos. Com máscara dá "O tamanho ... é maior que".
- Na aba Acompanhamento, `assunto2`, `retorno` e `motivo2` são **obrigatórios**, e o erro só aparece depois do Enviar.
  Padrão: ATIVO / retorno +7 dias / "Retorno do contato ativo: apresentar SoftShop/TEF.".
- "Contador (Indicação)" (`indicacao_partner`) é select2 por AJAX: injete `<option value=id>` e preencha `quem_indicou` com o mesmo id.
- Molde de restaurante do contador PAULO RICARDO (id 30106): RESTAURANTE / SOFTCOMSHOP / OBRIGATORIEDADE FISCAL / origem CONTADOR / PIX / software 250 / mensal 250.

## Tipos de OC

**AG** = cliente, **CO** = comercial, **PA** = contador.
