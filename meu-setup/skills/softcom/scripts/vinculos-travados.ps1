# Lista vínculos do front SOFTSHOP que o Admin não consegue apagar/revincular (só leitura, não altera o .mdb).
# Uso: powershell -NoProfile -ExecutionPolicy Bypass -File vinculos-travados.ps1 "G:\APP\_softcom-fronts\<cliente>\<front>.mdb"
param([Parameter(Mandatory)][string]$Front)
$e  = New-Object -ComObject DAO.DBEngine.120
$db = $e.OpenDatabase($Front, $false, $true)
$sys = -2147483648  # dbSystemObject 0x80000000
$todos = @($db.TableDefs | ? { $_.Connect.Length -gt 0 })
$trav  = @($todos | ? { $_.Attributes -band $sys } | % { $_.Name })
"vinculos: $($todos.Count) ; travados (dbSystemObject + sem permissao do Admin): $($trav.Count)"
$trav
$db.Close()
