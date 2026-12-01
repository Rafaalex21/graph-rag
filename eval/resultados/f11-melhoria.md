# F11.8: medida final da melhoria (v1.1 × v1.0.1)

Execuções: A6 v1.1 `f11-a6`, A6 v1.0.1 `f11-a6-base`, A3 v1.0.1 `f11-a3`; nas 60 `f11-a6-60` e nas 24 `f11-a6-24`. Gerado por `uv run python -m indexer.f11 relatorio`, sem LLM. Medida: `eval/f11-medida-melhoria.md`.

- Teste: `eval/golden_f11.csv`, 100 perguntas, sha256 `e637749143aacf47b99a7394aaac11d2df2eb3c2f0e844e4f8cc8fad8683cfee`.
- As 60: `eval/golden.csv`, sha256 `7fd99f106c77cb869bf108a8f918e71c65f4fcf8a2e4161b2e91fdd718bbcd5b`. As 24: `eval/golden_novas.csv`, sha256 `9305b0be1637aa6c470537867aa574c348d8c49af4aba7c75009d453bf9bbbcd`.

## Aceite: **NÃO CUMPRIDO**

| Critério | Medido | Vale? |
|---|---|---|
| Ganho de correção A6 v1.1 − A6 v1.0.1 ≥ +0,05, com o IC pareado inteiro acima de zero | 0,155 (IC 0,085 a 0,230) | sim |
| Fora do escopo: o v1.1 recusa ≥ 7 de 8 (nota 1,0: o gabarito é a recusa) | 8 de 8 | sim |
| as 60: correção do v1.1 ≥ 0,87 − 0,05 | 0,925 | sim |
| as 24: correção do v1.1 ≥ 0,77 − 0,05 | 0,833 | sim |
| Latência: p50 do v1.1 ≤ 1,5 × a do v1.0.1 | 38,0 s × 24,2 s (limite 36,4 s) | não |

Meta (não é aceite): 0,75 de correção no teste; o v1.1 teve 0,82.

## Resultado no teste (IC de 95% por bootstrap, 10.000 reamostragens, semente 11)

| Execução | Métrica | n | Média | IC 95% |
|---|---|---|---|---|
| A6 v1.1 | correção | 100 | 0,82 | 0,76 a 0,89 |
| A6 v1.1 | página citada | 92 | 0,93 | 0,88 a 0,98 |
| A6 v1.1 | acerto numérico | 42 | 0,93 | 0,83 a 1,00 |
| A6 v1.0.1 | correção | 100 | 0,67 | 0,59 a 0,74 |
| A6 v1.0.1 | página citada | 92 | 0,86 | 0,78 a 0,92 |
| A6 v1.0.1 | acerto numérico | 42 | 0,83 | 0,71 a 0,93 |
| A3 v1.0.1 | correção | 100 | 0,46 | 0,37 a 0,55 |
| A3 v1.0.1 | página citada | 92 | 0,50 | 0,40 a 0,60 |
| A3 v1.0.1 | acerto numérico | 42 | 0,55 | 0,40 a 0,69 |

## Diferenças pareadas na correção (as mesmas perguntas)

| Diferença | Média | IC 95% |
|---|---|---|
| A6 v1.1 − A6 v1.0.1 | 0,155 | 0,085 a 0,230 |
| A6 v1.1 − A3 v1.0.1 | 0,365 | 0,285 a 0,450 |

Por pergunta, v1.1 contra v1.0.1: 30 sobem, 6 caem, 64 ficam iguais.

## Correção por categoria no teste (só a média; com 8 a 25 perguntas o intervalo é largo)

| Categoria | n | A3 v1.0.1 | A6 v1.0.1 | A6 v1.1 |
|---|---|---|---|---|
| factual | 25 | 0,32 | 0,44 | 0,66 |
| numérica | 25 | 0,46 | 0,74 | 0,88 |
| agregação | 17 | 0,53 | 0,76 | 0,94 |
| temática | 17 | 0,47 | 0,76 | 0,85 |
| multi-hop | 8 | 0,19 | 0,44 | 0,69 |
| fora do escopo | 8 | 1,00 | 1,00 | 1,00 |

## Latência no teste (segundos, desta máquina)

| Execução | p50 | p95 | máximo |
|---|---|---|---|
| A6 v1.1 | 38,0 | 111,7 | 139,2 |
| A6 v1.0.1 | 24,2 | 47,6 | 98,8 |
| A3 v1.0.1 | 6,1 | 16,6 | 26,9 |

## Conjuntos da v1 (sem regressão)

| Conjunto | n | A6 v1 (congelado) | A6 v1.1 | Página citada | Acerto numérico |
|---|---|---|---|---|---|
| as 60 | 60 | 0,87 | 0,93 | 0,85 | 0,90 |
| as 24 | 24 | 0,77 | 0,83 | 0,81 | 0,80 |

## Perguntas com erro do sistema ou falha do juiz (contam como zero na correção)

- `f11-a6`: nenhuma
- `f11-a6-base`: nenhuma
- `f11-a3`: nenhuma
- `f11-a6-60`: nenhuma
- `f11-a6-24`: nenhuma

## Ressalvas

- Uma execução de cada: o IC mede a incerteza da amostra de perguntas, não a variância do modelo nem a do juiz. Nas 150 da F10.5, 20 de 150 respostas do A6 mudaram de nota entre duas execuções sem mudança de código.
- O juiz é o mesmo da v1, Gemma 4 26B-A4B (ADR-030); sem calibração humana nova.
- Mesma máquina e mesmo índice; a latência vale para esta máquina.
