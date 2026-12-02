# ADR-086 · Resultado da F11: o candidato v1.1 ganha +0,155 de correção no conjunto cego, o aceite falha pela latência, e o dono decide aceitar o custo (`v1.1.0`)

- **Estado:** aceita (01/12/2026). Registra o resultado da medida (`eval/f11-medida-melhoria.md`) e, separada dele, a decisão nova do dono sobre a latência.
- **Data:** 2026-12-01
- **Tarefa(s):** F11.8, F11.9

## Contexto

A F11 foi aberta em 30/11/2026 para subir a correção do A6, que era 0,62 nas 150 (r2, `v1.0.1`). A medida fixou o aceite antes de qualquer conserto:
- ganho de correção A6 v1.1 − A6 v1.0.1 ≥ +0,05, com o IC pareado inteiro acima de zero;
- fora do escopo ≥ 7 de 8;
- nas 60 e nas 24, no máximo 0,05 abaixo da v1;
- latência p50 ≤ 1,5 × a da `v1.0.1`.

Também fixou a consequência: "se o critério falhar, a F11 fica `[~]`, o resultado é publicado como está, e o próximo passo é do dono".

O conjunto de teste (`eval/golden_f11.csv`, 100 perguntas em páginas sorteadas, semente 11) foi congelado pelo sha256 antes do primeiro conserto, e rodou uma vez só, na F11.8.

Os consertos que entraram no candidato, cada um com aceite e rodadas próprios:
- **F11.3, evidência inteira para o redator.** O redator cortava cada evidência em ~1.500 caracteres. Aceite não cumprido; ficou pela regra das 3 rodadas.
- **F11.4, busca por nome próprio.** Cumprido.
- **F11.5, revisão de completude depois do redator.** Aceite não cumprido em 3 rodadas; ficou porque não piorou nada.
- **F11.6, contas e contagens por código.** Cumprido.
- **F11.7, recusa indevida de normas e órgãos externos.** Cumprido.

## Resultado (F11.8, 01/12/2026, relatório `eval/resultados/f11-melhoria.md`)

| Critério | Medido | Vale? |
|---|---|---|
| Ganho de correção ≥ +0,05, IC pareado acima de zero | **+0,155** (IC 0,085 a 0,230); v1.1 0,82 × v1.0.1 0,67 | sim |
| Fora do escopo ≥ 7 de 8 | 8 de 8 | sim |
| As 60 ≥ 0,82 | 0,925 | sim |
| As 24 ≥ 0,72 | 0,833 | sim |
| p50 ≤ 1,5 × a da v1.0.1 | 38,0 s × 24,2 s = **1,57 ×** | **não** |

Outros números do teste:
- página citada 0,93 × 0,86;
- acerto numérico 0,93 × 0,83;
- p95 111,7 s × 47,6 s;
- por pergunta, 30 sobem, 6 caem e 64 ficam iguais;
- todas as categorias sobem; a agregação vai de 0,76 para 0,94.

Execuções contadas: 6. A 1ª da `f11-a6-base` foi inválida (worktree sem `.env`, 0 respostas). Nenhuma pergunta teve erro do sistema ou falha do juiz.

## Consequência

1. **Pela regra, a `v1.0.1` continuaria sendo a versão congelada.** A F11.9 (tag `v1.1.0`) tinha como aceite "aceite da F11.8 cumprido". Marcar a v1.1 por conta própria seria aceite pós-hoc. A troca só aconteceu pela decisão do dono, registrada abaixo.
2. O código do `main` é o candidato v1.1. A tag `v1.0.1` aponta para a versão de referência, e o README publica os dois resultados.
3. **O custo de latência vem de dois consertos**, a revisão (F11.5) e as contas (F11.6), que são chamadas a mais ao modelo de 35B. Era o risco escrito antes de rodar, com 1,67 × nas 150.
4. Ficavam abertos para o dono os caminhos abaixo. Ele escolheu o primeiro, como está na seção seguinte:
   - aceitar o custo, como decisão nova e registrada como tal;
   - uma rodada nova, pré-registrada, para cortar latência, por exemplo revisão só quando o crítico marca `incompleta`, medida num conjunto que não seja o `golden_f11.csv`;
   - encerrar com a `v1.0.1`.

## Decisão do dono (01/12/2026, ~21:00, depois de ver o resultado)

Nas palavras do dono: "tudo bem a latência maior se a precisão aumentou".

- É uma **decisão nova**, tomada depois de ver o número, e fica registrada como tal. **Não** é aceite da F11.8, que segue com o aceite não cumprido. O limite de 1,5 × não foi reescrito.
- Consequência: a v1.1 vira a versão, com a tag `v1.1.0` no commit que registra esta decisão. A `v1.0.1` segue marcada como a referência anterior.
- O custo fica publicado: p50 38,0 s contra 24,2 s e p95 111,7 s contra 47,6 s, nesta máquina.
- O vídeo de arquitetura ganhou, em 02/12/2026, uma cena da v1.1 (S32b, de 6:39 a 7:02). Ela mostra as contas, a revisão e o resultado no conjunto cego. Só essa fala foi gerada de novo, e as outras 33 cenas não mudaram.

## Ressalvas

- Uma execução de cada versão. O IC mede a amostra de perguntas, não a variação entre execuções. Na bateria de 150, 20 respostas do A6 mudaram de nota entre duas execuções sem mudança de código.
- O gabarito do conjunto de teste foi escrito por um assistente de IA (Claude), que conhecia os pontos fracos do sistema. O sorteio tira a escolha da página, não a do texto da pergunta, e uma amostra de 20 foi aprovada pelo dono.
- A latência vale para esta máquina (RX 9070 16 GB, 32 GB de RAM).
