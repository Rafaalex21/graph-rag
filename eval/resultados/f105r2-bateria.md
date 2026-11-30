# F10.5: bateria final de precisão (r2 (v1.0.1))

Execuções: A3 `f105r2-a3`, A6 `f105r2-a6`. Gerado por `uv run python -m indexer.f105 relatorio`, sem LLM. Medida: `eval/f105-medida-bateria.md`. Golden: `eval/golden_f105.csv`, 150 perguntas, sha256 `6efb5316d37a80f95126b0ceb94ca0f2d99fffcb8cdf2a55ce3e72245ed5019c`.

## Resultado geral (IC de 95% por bootstrap, 10.000 reamostragens, semente 105)

| Degrau | Métrica | n | Média | IC 95% |
|---|---|---|---|---|
| A3 | correção | 150 | 0,51 | 0,43 a 0,58 |
| A3 | página citada | 138 | 0,58 | 0,50 a 0,66 |
| A3 | acerto numérico | 49 | 0,47 | 0,33 a 0,61 |
| A6 | correção | 150 | 0,62 | 0,56 a 0,68 |
| A6 | página citada | 138 | 0,86 | 0,80 a 0,91 |
| A6 | acerto numérico | 49 | 0,71 | 0,59 a 0,84 |

## Diferença A6 − A3 (bootstrap pareado: as mesmas perguntas nos dois degraus)

| Métrica | n | Diferença | IC 95% |
|---|---|---|---|
| correção | 150 | 0,11 | 0,02 a 0,20 |
| página citada | 138 | 0,28 | 0,19 a 0,38 |
| acerto numérico | 49 | 0,24 | 0,06 a 0,45 |

## Correção por categoria (só a média; com 12 a 38 perguntas o intervalo é largo)

| Categoria | n | A3 | A6 |
|---|---|---|---|
| factual | 38 | 0,41 | 0,61 |
| numérica | 38 | 0,51 | 0,79 |
| agregação | 25 | 0,56 | 0,36 |
| temática | 25 | 0,52 | 0,54 |
| multi-hop | 12 | 0,25 | 0,46 |
| fora do escopo | 12 | 0,92 | 1,00 |

## Latência (segundos, desta máquina)

| Degrau | p50 | p95 | máximo |
|---|---|---|---|
| A3 | 6,2 | 16,7 | 26,2 |
| A6 | 25,4 | 54,1 | 80,1 |

## Ao lado da v1 (conjuntos separados, sem misturar)

| Conjunto | Degrau | n | Correção | Página citada | Acerto numérico |
|---|---|---|---|---|---|
| as 60 (golden) | A3 | 60 | 0,54 | 0,47 | 0,24 |
| as 60 (golden) | A6 | 60 | 0,87 | 0,89 | 0,86 |
| as 24 (golden_novas) | A3 | 24 | 0,48 | 0,48 | 0,30 |
| as 24 (golden_novas) | A6 | 24 | 0,77 | 0,76 | 0,80 |
| as 150 (F10.5) | A3 | 150 | 0,51 | 0,58 | 0,47 |
| as 150 (F10.5) | A6 | 150 | 0,62 | 0,86 | 0,71 |

## Perguntas com erro do sistema ou falha do juiz (contam como zero na correção)

- A3 (f105r2-a3): nenhuma
- A6 (f105r2-a6): nenhuma

Linhas `status=500` do `/v1/rerank` no log do llama-swap guardado depois da geração (não viram erro da pergunta: o A6 segue na ordem da busca, e o cliente TS refaz cada 5xx uma vez, então duas linhas podem ser um rerank perdido só):

- A3: 0 (`data/avaliacao/f105r2-a3-swap.log`)
- A6: 0 (`data/avaliacao/f105r2-a6-swap.log`)

## Ao lado da rodada anterior (as mesmas 150 perguntas)

| Degrau | Rodada | Correção | Página citada | Acerto numérico | Erros do sistema/juiz |
|---|---|---|---|---|---|
| A3 | `f105-a3` | 0,49 | 0,58 | 0,47 | 2 |
| A3 | `f105r2-a3` | 0,51 | 0,58 | 0,47 | 0 |
| A6 | `f105-a6` | 0,63 | 0,87 | 0,78 | 0 |
| A6 | `f105r2-a6` | 0,62 | 0,86 | 0,71 | 0 |

## Ressalvas

- Páginas puladas pela regra da medida: 74 (numérica 44, agregação 11, temática 11, multi-hop 8). A maioria eram currículos de administradores sem quantidade; por isso as numéricas tendem a cair em páginas de tabelas e transações, e a amostra delas não representa o documento inteiro.
- Uma execução por degrau: o IC mede a incerteza da amostra de perguntas, não a variância do modelo nem a do juiz.
- O juiz é o mesmo da v1, Gemma 4 26B-A4B, calibrado na F3.4 contra 20 rótulos manuais (ADR-030); nesta bateria não houve calibração humana nova.
- Mesma máquina e mesmo índice da v1; a latência vale para esta máquina.
