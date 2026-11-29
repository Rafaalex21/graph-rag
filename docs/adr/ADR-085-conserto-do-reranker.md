# ADR-085 · Conserto do reranker (v1.0.1): 4.096 tokens por slot e rerank em metades num erro HTTP

- **Estado:** aceita (29/11/2026); aceite fixado antes em `eval/f105-medida-bateria.md` (bbe82db)
- **Data:** 2026-11-29
- **Tarefa(s):** F10.5

## Contexto

Na r1 da bateria F10.5 (150 perguntas, código `v1.0.0`), duas perguntas do A3 (B106 e B120) caíram com HTTP 500 no `/v1/rerank`. O A6 levou outras 18 linhas de 500 no log do llama-swap, que o agente engoliu (no máximo 9 reranks perdidos, porque o cliente TS refaz cada 5xx uma vez). É a dívida aberta na F9.3 (ADR-080: ~1,3% das chamadas).

Diagnóstico (29/11):

- Nenhum Pai sozinho passa do contexto: na B106 o maior tem 1.658 tokens, e cada um dos 3 maiores sozinho volta 200.
- O servidor do reranker subia com `-c 4096` e `-np` automático, ou seja, 4 slots com **KV unificado**: os 4 Pais processados ao mesmo tempo dividiam 4.096 tokens. Quatro Pais de ~1.600 tokens não cabem, e o servidor responde "Context size has been exceeded".
- O estouro depende do que já está no cache dos slots, e por isso é raro. A B106 e a B120 falharam de novo na refação (código congelado), mas a B120 passou numa chamada isolada.

## Decisão

1. **Config** (`infra/llama-swap.yaml`): `-c 16384 -np 4 --no-kv-unified -ub 4096 -b 4096 -fa on`. São 4 slots com 4.096 tokens **cada**. O maior Pai enviado (corte de 6.000 caracteres) fica em ~1.700 tokens, com folga, e cabe inteiro num lote físico.
2. **Clientes** (`indexer.reranker` e `api/src/llm/cliente.ts`): num erro HTTP do rerank, a chamada com dois ou mais textos é refeita em duas metades. Os textos de uma metade que ainda falhar ficam sem nota (`None`/`null`) e na ordem da recuperação, e a saída conta o caso (`sem_nota` no Python, `rerank: "parcial"` com aviso no TS). Um texto sozinho, ou um erro que não seja HTTP, continua subindo.

## Aceite (medido em 29/11, na mesma máquina e no mesmo índice)

| Critério | Resultado |
|---|---|
| Chamadas de rerank que falharam na r1 voltam 200 | B106 e B120 (24 Pais cada): 200 com a config nova; na antiga, a B106 dá 500 |
| Mediana do rerank de 24 Pais ≤ 2 s (ADR-023), perguntas de `eval/perguntas_latencia.txt` | **1,17 s** (máx. 1,62 s) nas 22 perguntas do arquivo (o registro dizia 20; o arquivo tem 22). Na config antiga, no mesmo índice: 1,02 s (máx. 1,79 s), com 2 HTTP 500 recuperados pelas metades |
| Suíte `interface` do Playwright verde | **236/236** (`npx playwright test --project=interface`, 1,2 min) |

O conserto custa ~15% na mediana (1,02 → 1,17 s). Os dois casos sintéticos de pior caso (os 24 maiores Pais do banco e 24 textos no limite de caracteres) ficam em torno de 2,0 a 2,6 s **nas duas configs**, acima dos 2 s. Isso não é aceite deste conserto, mas fica registrado. A medida do ADR-023 (p50 0,58 s) é de um índice anterior, com Pais menores (8.218 tokens por chamada contra 13.053 hoje), e não se compara.

Também conferido ao vivo: o cliente TS com a chamada da B106 na config antiga deixou 2 linhas de 500 (a tentativa e a nova tentativa) e depois voltou com as 24 notas pelas metades, em 4,6 s.

## Consequências

- A r2 da F10.5 (`f105r2-a3`, `f105r2-a6`) roda com este conserto, e o relatório mostra r1 (`v1.0.0`) e r2 (`v1.0.1`) lado a lado.
- O reranker usa um pouco mais de VRAM (KV de 16.384 tokens de um modelo de 0,6B), o que não mudou o perfil `consultar`.
- Fica a lição de registro: o A6 não guarda a saída das ferramentas no `respostas.jsonl`, então uma falha engolida só aparece no log do llama-swap.
