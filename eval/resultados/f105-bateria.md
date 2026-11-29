# F10.5: bateria final de precisão

Execuções: A3 `f105-a3`, A6 `f105-a6`. Gerado por `uv run python -m indexer.f105 relatorio`, sem LLM. Medida: `eval/f105-medida-bateria.md`. Golden: `eval/golden_f105.csv`, 150 perguntas, sha256 `6efb5316d37a80f95126b0ceb94ca0f2d99fffcb8cdf2a55ce3e72245ed5019c`.

## Resultado geral (IC de 95% por bootstrap, 10.000 reamostragens, semente 105)

| Degrau | Métrica | n | Média | IC 95% |
|---|---|---|---|---|
| A3 | correção | 150 | 0,49 | 0,42 a 0,56 |
| A3 | página citada | 138 | 0,58 | 0,50 a 0,66 |
| A3 | acerto numérico | 49 | 0,47 | 0,33 a 0,61 |
| A6 | correção | 150 | 0,63 | 0,56 a 0,69 |
| A6 | página citada | 138 | 0,87 | 0,81 a 0,92 |
| A6 | acerto numérico | 49 | 0,78 | 0,65 a 0,88 |

## Diferença A6 − A3 (bootstrap pareado: as mesmas perguntas nos dois degraus)

| Métrica | n | Diferença | IC 95% |
|---|---|---|---|
| correção | 150 | 0,14 | 0,05 a 0,23 |
| página citada | 138 | 0,29 | 0,20 a 0,38 |
| acerto numérico | 49 | 0,31 | 0,12 a 0,49 |

## Correção por categoria (só a média; com 12 a 38 perguntas o intervalo é largo)

| Categoria | n | A3 | A6 |
|---|---|---|---|
| factual | 38 | 0,39 | 0,61 |
| numérica | 38 | 0,51 | 0,78 |
| agregação | 25 | 0,54 | 0,42 |
| temática | 25 | 0,46 | 0,58 |
| multi-hop | 12 | 0,21 | 0,38 |
| fora do escopo | 12 | 0,92 | 1,00 |

## Latência (segundos, desta máquina)

| Degrau | p50 | p95 | máximo |
|---|---|---|---|
| A3 | 6,8 | 17,4 | 29,0 |
| A6 | 25,2 | 50,3 | 99,9 |

## Ao lado da v1 (conjuntos separados, sem misturar)

| Conjunto | Degrau | n | Correção | Página citada | Acerto numérico |
|---|---|---|---|---|---|
| as 60 (golden) | A3 | 60 | 0,54 | 0,47 | 0,24 |
| as 60 (golden) | A6 | 60 | 0,87 | 0,89 | 0,86 |
| as 24 (golden_novas) | A3 | 24 | 0,48 | 0,48 | 0,30 |
| as 24 (golden_novas) | A6 | 24 | 0,77 | 0,76 | 0,80 |
| as 150 (F10.5) | A3 | 150 | 0,49 | 0,58 | 0,47 |
| as 150 (F10.5) | A6 | 150 | 0,63 | 0,87 | 0,78 |

## Perguntas com erro do sistema ou falha do juiz (contam como zero na correção)

- A3 (f105-a3): B106, B120
- A6 (f105-a6): nenhuma

Linhas `status=500` do `/v1/rerank` no log do llama-swap guardado depois da geração (não viram erro da pergunta: o A6 segue na ordem da busca, e o cliente TS refaz cada 5xx uma vez, então duas linhas podem ser um rerank perdido só):

- A3: sem log guardado
- A6: 18 (`data/avaliacao/f105-a6-swap.log`)

## Ressalvas

- Páginas puladas pela regra da medida: 74 (numérica 44, agregação 11, temática 11, multi-hop 8). A maioria eram currículos de administradores sem quantidade; por isso as numéricas tendem a cair em páginas de tabelas e transações, e a amostra delas não representa o documento inteiro.
- Uma execução por degrau: o IC mede a incerteza da amostra de perguntas, não a variância do modelo nem a do juiz.
- O juiz é o mesmo da v1, Gemma 4 26B-A4B, calibrado na F3.4 contra 20 rótulos manuais (ADR-030); nesta bateria não houve calibração humana nova.
- Mesma máquina e mesmo índice da v1; a latência vale para esta máquina.
