<#
.SYNOPSIS
  F11.8 (eval/f11-medida-melhoria.md, "A medida final"): as 5 execuções em sequência e o relatório.
  Serviços no ar antes: .\infra\up.ps1 (Neo4j e llama-swap). Log em data\avaliacao\f11-rodadas.log.
  Pula a execução que já tem juizo.jsonl completo; para retomar, rode de novo.
.EXAMPLE
  .\infra\rodar-f11.ps1
#>
$ErrorActionPreference = "Continue"
$raiz = Split-Path $PSScriptRoot -Parent
$v101 = Join-Path (Split-Path $raiz -Parent) "graphrag-v101"   # worktree na tag v1.0.1
Set-Location $raiz
. (Join-Path $PSScriptRoot "dev-env.ps1") | Out-Null
$log = Join-Path $raiz "data\avaliacao\f11-rodadas.log"
New-Item -ItemType Directory -Force (Split-Path $log) | Out-Null

function Registrar([string]$m) { Add-Content $log "[$(Get-Date -Format 'dd/MM HH:mm:ss')] $m" }
function Passo([string]$nome, [string]$dir, [string]$comando) {
  $t = Get-Date
  Registrar "INICIO $nome"
  Set-Location $dir
  Invoke-Expression $comando 2>&1 | Select-Object -Last 8 | ForEach-Object { Add-Content $log "    $_" }
  Registrar "FIM    $nome saida=$LASTEXITCODE duracao=$([int]((Get-Date) - $t).TotalMinutes) min"
  Set-Location $raiz
}
function GuardarLogDoSwap([string]$nome) {
  try { (Invoke-WebRequest "http://127.0.0.1:8080/logs" -UseBasicParsing -TimeoutSec 20).Content | Set-Content -Encoding utf8 (Join-Path $raiz "data\avaliacao\$nome-swap.log") } catch { Registrar "sem log do llama-swap: $_" }
}
function Linhas([string]$arquivo) { if (Test-Path $arquivo) { @(Get-Content $arquivo | Where-Object { $_.Trim() -ne "" }).Count } else { 0 } }
function Feita([string]$nome, [int]$n) { (Linhas (Join-Path $raiz "data\avaliacao\$nome\juizo.jsonl")) -ge $n }

# Conferências antes de rodar: o conjunto de teste é o congelado em bed438a, e o worktree está na tag.
$congelado = "c758ba2ff78610126acc628120751d3c8b50e2e644998b0711a4a1c624225777"
$tmp = Join-Path $env:TEMP "f11-golden-congelado.csv"
cmd /c "git show bed438a:eval/golden_f11.csv > `"$tmp`""   # o cmd grava os bytes como vêm do git
$shaReal = (Get-FileHash $tmp -Algorithm SHA256).Hash.ToLower(); Remove-Item $tmp
git diff --quiet bed438a -- eval/golden_f11.csv; $mudou = $LASTEXITCODE
if ($shaReal -ne $congelado -or $mudou -ne 0) { Registrar "PARADA: golden_f11.csv diferente do congelado ($shaReal, mudou=$mudou)"; exit 1 }
$tag = (git rev-parse "v1.0.1^{commit}"); $wt = (git -C $v101 rev-parse HEAD); $sujo = (git -C $v101 status --porcelain --untracked-files=no)
if ($tag -ne $wt -or $sujo) { Registrar "PARADA: worktree $v101 não está limpo na v1.0.1 ($wt)"; exit 1 }
Registrar "CONFERIDO golden_f11 sha256 $shaReal; candidato $(git rev-parse --short HEAD); base $($wt.Substring(0,7)) (v1.0.1)"

$api = Join-Path $raiz "api"; $idx = Join-Path $raiz "indexer"
$julgar = "uv run python -m indexer.avaliar executar --degrau {0} --nome {1} --golden ../eval/{2} --metricas correcao"

# 1. A6 v1.1 no teste
if (-not (Feita "f11-a6" 100)) {
  Passo "A6 v1.1: gerar (teste)" $api "npm run avaliar:ablacao -- --degrau a6 --nome f11-a6 --golden eval/golden_f11.csv"
  GuardarLogDoSwap "f11-a6"
  Passo "A6 v1.1: julgar (teste)" $idx ($julgar -f "a6", "f11-a6", "golden_f11.csv")
}
# 2. A6 v1.0.1 no teste: gera no worktree da tag (a cópia do CSV congelado vai para lá), julga aqui
if (-not (Feita "f11-a6-base" 100)) {
  Copy-Item (Join-Path $raiz "eval\golden_f11.csv") (Join-Path $v101 "eval\golden_f11.csv") -Force
  Passo "A6 v1.0.1: gerar (teste, worktree da tag)" (Join-Path $v101 "api") "npm run avaliar:ablacao -- --degrau a6 --nome f11-a6-base --golden eval/golden_f11.csv"
  GuardarLogDoSwap "f11-a6-base"
  New-Item -ItemType Directory -Force (Join-Path $raiz "data\avaliacao\f11-a6-base") | Out-Null
  Copy-Item (Join-Path $v101 "data\avaliacao\f11-a6-base\respostas.jsonl") (Join-Path $raiz "data\avaliacao\f11-a6-base\respostas.jsonl") -Force
  Passo "A6 v1.0.1: julgar (teste)" $idx ($julgar -f "a6", "f11-a6-base", "golden_f11.csv")
}
# 3. A3 v1.0.1 no teste: a busca do Python não mudou desde a tag (só ganhou o índice table_ft, que o A3 não usa)
if (-not (Feita "f11-a3" 100)) {
  Passo "A3 v1.0.1: gerar e julgar (teste)" $idx ($julgar -f "a3", "f11-a3", "golden_f11.csv")
}
# 4 e 5. A6 v1.1 nas 60 e nas 24
foreach ($c in @(@("f11-a6-60", "golden.csv", 60), @("f11-a6-24", "golden_novas.csv", 24))) {
  if (-not (Feita $c[0] $c[2])) {
    Passo "A6 v1.1: gerar ($($c[1]))" $api "npm run avaliar:ablacao -- --degrau a6 --nome $($c[0]) --golden eval/$($c[1])"
    Passo "A6 v1.1: julgar ($($c[1]))" $idx ($julgar -f "a6", $c[0], $c[1])
  }
}
Passo "relatorio" $idx "uv run python -m indexer.f11 relatorio"
Registrar "F11.8 PRONTA"
