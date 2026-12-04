#!/usr/bin/env bash
# Testa as senhas conhecidas em cada .pfx da pasta e mostra titular (CN NOME:CNPJ) e validade do certificado do titular.
# Uso: bash testar_pfx.sh "G:/APP/PauloContador/Certificadso" [senha extra...]
# Mostra a senha que abriu porque foi o usuário quem passou a lista; não grave esta saída em arquivo versionado.
pasta="$1"; shift
senhas=(12345678 123456 12341234 "$@")
cd "$pasta" || exit 1
for f in *.pfx; do
  ok=""
  for s in "${senhas[@]}"; do
    r=$(MSYS2_ARG_CONV_EXCL='*' certutil -p "$s" -dump "$f" 2>&1)
    if ! echo "$r" | grep -q "INVALID_PASSWORD\|FALHOU\|FAILED"; then
      cn=$(echo "$r" | grep -m1 -oE "CN=[^,]+:[0-9]{11,14}")
      # o NotAfter que vem logo antes do Requerente do titular é o do certificado dele (os primeiros são das ACs)
      ate=$(echo "$r" | grep -B40 -m1 -E "Requerente: CN=[^,]+:[0-9]{11,14}" | grep "NotAfter" | tail -1 | sed 's/^ *NotAfter: //')
      echo "OK    | $f | senha=$s | ${cn#CN=} | ate $ate"
      ok=1; break
    fi
  done
  [ -z "$ok" ] && echo "ERRO  | $f | nenhuma senha conhecida abre"
done
