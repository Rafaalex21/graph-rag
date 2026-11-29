<#
.SYNOPSIS
  F10.5 (eval/f105-medida-bateria.md): roda o A3 e o A6 nas 150 perguntas congeladas e gera o relatório.
  Serviços no ar antes: .\infra\neo4j.ps1 iniciar e o llama-swap (.\infra\swap.ps1). Log em data\avaliacao\f105-rodadas.log.
.EXAMPLE
  .\infra\rodar-f105.ps1              # A3, A6 (gerar e julgar) e o relatório
  .\infra\rodar-f105.ps1 -Fase a6     # só o A6
  .\infra\rodar-f105.ps1 -Rodada r2   # r2 (v1.0.1, ADR-085): f105r2-a3/f105r2-a6 e relatório ao lado da r1
#>
param([ValidateSet("tudo", "a3", "a6", "relatorio")][string]$Fase = "tudo", [ValidateSet("r1", "r2")][string]$Rodada = "r1")

$ErrorActionPreference = "Continue"
$raiz = Split-Path $PSScriptRoot -Parent
Set-Location $raiz
. (Join-Path $PSScriptRoot "dev-env.ps1") | Out-Null
$log = Join-Path $raiz "data\avaliacao\f105-rodadas.log"
New-Item -ItemType Directory -Force (Split-Path $log) | Out-Null

$pre = if ($Rodada -eq "r1") { "f105" } else { "f105$Rodada" }
$a3 = "$pre-a3"; $a6 = "$pre-a6"

function Registrar([string]$m) { Add-Content $log "[$(Get-Date -Format 'dd/MM HH:mm:ss')] $m" }
function Passo([string]$nome, [string]$dir, [string]$comando) {
  $t = Get-Date
  Registrar "INICIO $nome"
  Set-Location (Join-Path $raiz $dir)
  Invoke-Expression $comando 2>&1 | Select-Object -Last 8 | ForEach-Object { Add-Content $log "    $_" }
  Registrar "FIM    $nome saida=$LASTEXITCODE duracao=$([int]((Get-Date) - $t).TotalMinutes) min"
  Set-Location $raiz
}
# O log do llama-swap mostra as falhas do rerank que o agente engole (achado da r1, ADR-085).
function GuardarLogDoSwap([string]$nome) {
  try { (Invoke-WebRequest "http://127.0.0.1:8080/logs" -UseBasicParsing -TimeoutSec 20).Content | Set-Content -Encoding utf8 (Join-Path $raiz "data\avaliacao\$nome-swap.log") } catch { Registrar "sem log do llama-swap: $_" }
}

if ($Fase -in "tudo", "a3") {
  Passo "A3: gerar e julgar" "indexer" "uv run python -m indexer.avaliar executar --degrau a3 --nome $a3 --golden ../eval/golden_f105.csv"
  GuardarLogDoSwap $a3
}
if ($Fase -in "tudo", "a6") {
  Passo "A6: gerar" "api" "npm run avaliar:ablacao -- --degrau a6 --nome $a6 --golden eval/golden_f105.csv"
  GuardarLogDoSwap $a6
  Passo "A6: julgar" "indexer" "uv run python -m indexer.avaliar executar --degrau a6 --nome $a6 --golden ../eval/golden_f105.csv"
}
if ($Fase -in "tudo", "relatorio") {
  if ($Rodada -eq "r1") { Passo "relatorio" "indexer" "uv run python -m indexer.f105 relatorio" }
  else { Passo "relatorio" "indexer" "uv run python -m indexer.f105 relatorio --a3 $a3 --a6 $a6 --saida $pre-bateria.md --rotulo '$Rodada (v1.0.1)' --anterior-a3 f105-a3 --anterior-a6 f105-a6" }
}
Registrar "FASE $Fase $Rodada PRONTA"
