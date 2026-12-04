#!/bin/bash
# Entrega segura: recusa se o destino está aberto em algum Access (.ldb), copia, compacta, confere compilação e integridade.
# Uso: bash entregar.sh <origem.mdb> <destino.mdb>
set -u
export PYTHONIOENCODING=utf-8
X=G:/APP/_softcom-fronts/_bin
O="$1"; D="$2"; L="${D%.mdb}.ldb"
if [ -e "$L" ] && ! rm -f "$L" 2>/dev/null || [ -e "$L" ]; then
  echo "DESTINO EM USO ($L): feche o SOFTSHOP/Access que está com ele aberto. Nada foi copiado."; exit 2
fi
cp -f "$O" "$D" || exit 1
python -I -u $X/compactar2003.py "$D" || exit 1
echo "conferência: $(python -I -u $X/compilar2003.py "$D" | head -1)"
python -I -c "
import sys,win32com.client
db=win32com.client.Dispatch('DAO.DBEngine.120').OpenDatabase(sys.argv[1],False,True); print('abre íntegro; telas:',db.Containers('Forms').Documents.Count); db.Close()" "$D"
