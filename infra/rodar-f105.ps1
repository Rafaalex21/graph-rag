<#
.SYNOPSIS
  F10.5 (eval/f105-medida-bateria.md): roda o A3 e o A6 nas 150 perguntas congeladas e gera o relatório.
  Serviços no ar antes: .\infra\neo4j.ps1 iniciar e o llama-swap (.\infra\swap.ps1). Log em data\avaliacao\f105-rodadas.log.
.EXAMPLE
  .\infra\rodar-f105.ps1              # A3, A6 (gerar e julgar) e o relatório
  .\infra\rodar-f105.ps1 -Fase a6     # só o A6
#>
param([ValidateSet("tudo", "a3", "a6", "relatorio")][string]$Fase = "tudo")

$ErrorActionPreference = "Continue"
$raiz = Split-Path $PSScriptRoot -Parent
Set-Location $raiz
. (Join-Path $PSScriptRoot "dev-env.ps1") | Out-Null
$log = Join-Path $raiz "data\avaliacao\f105-rodadas.log"
New-Item -ItemType Directory -Force (Split-Path $log) | Out-Null

function Registrar([string]$m) { Add-Content $log "[$(Get-Date -Format 'dd/MM HH:mm:ss')] $m" }
function Passo([string]$nome, [string]$dir, [string]$comando) {
  $t = Get-Date
  Registrar "INICIO $nome"
  Set-Location (Join-Path $raiz $dir)
  Invoke-Expression $comando 2>&1 | Select-Object -Last 8 | ForEach-Object { Add-Content $log "    $_" }
  Registrar "FIM    $nome saida=$LASTEXITCODE duracao=$([int]((Get-Date) - $t).TotalMinutes) min"
  Set-Location $raiz
}

if ($Fase -in "tudo", "a3") {
  Passo "A3: gerar e julgar" "indexer" "uv run python -m indexer.avaliar executar --degrau a3 --nome f105-a3 --golden ../eval/golden_f105.csv"
}
if ($Fase -in "tudo", "a6") {
  Passo "A6: gerar" "api" "npm run avaliar:ablacao -- --degrau a6 --nome f105-a6 --golden eval/golden_f105.csv"
  Passo "A6: julgar" "indexer" "uv run python -m indexer.avaliar executar --degrau a6 --nome f105-a6 --golden ../eval/golden_f105.csv"
}
if ($Fase -in "tudo", "relatorio") {
  Passo "relatorio" "indexer" "uv run python -m indexer.f105 relatorio"
}
Registrar "FASE $Fase PRONTA"
