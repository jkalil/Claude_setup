# Junta settings.base.json no settings.json do Claude sem apagar as outras chaves.
# shortcut: chave de 1o nivel substitui inteira (ex.: permissions perde o allow antigo); serve para maquina nova.
$p = Join-Path $env:USERPROFILE '.claude\settings.json'
$s = if (Test-Path $p) { Get-Content $p -Raw -Encoding UTF8 | ConvertFrom-Json } else { [pscustomobject]@{} }
$b = Get-Content (Join-Path $PSScriptRoot 'settings.base.json') -Raw -Encoding UTF8 | ConvertFrom-Json
foreach ($c in $b.PSObject.Properties) { $s | Add-Member -Force -NotePropertyName $c.Name -NotePropertyValue $c.Value }
# UTF-8 sem BOM: o Claude nao le JSON com BOM.
[IO.File]::WriteAllText($p, ($s | ConvertTo-Json -Depth 50), (New-Object Text.UTF8Encoding $false))
