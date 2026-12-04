# Telas centralizadas no monitor (padrão GMSti, vale para todo cliente)

O SOFTSHOP 9.26 abre as telas pop-up centralizadas na janela do Access, não no monitor (medido: de 445 a 561 px fora do centro).
São 3 peças, todas aplicadas pelo Access 2003 numa cópia, nesta ordem:

1. Módulo: `python -I importar2003.py <cópia> "5:Gmsti_Telas:<_bin>\centralizar\Gmsti_Telas.txt"`
2. Tela oculta com timer de 250 ms: `python -I nova_tela2003.py <cópia> <_bin>\centralizar\spec_centralizador.json`
3. Abrir a tela oculta no login: `python -I desenho2003.py <cópia> <_bin>\centralizar\plano_login_centralizar.json`
   (âncora em `entradaatendente`: `DoCmd.OpenForm "EntradaGestorPrecoAgendamento", WindowMode:=acHidden`, 1 vez na 9.26)

Conferir: `compilar2003.py` e depois `testar2003.py` com `["centro"]` em cada tela mexida (esperado: |dx| e |dy| ≤ 2 px).
Só centraliza pop-up com AutoCenter = Sim, visível e não maximizada, e uma vez só por abertura (o usuário pode mover depois).
Origem: Trator (`Trator_Telas`, 23/11/2026), generalizado na Forte da Limpeza (25/11/2026).
