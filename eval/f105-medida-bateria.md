# F10.5: bateria final de precisão (definição fixada ANTES de escrever as perguntas)

Pedido do dono em 24/11/2026: fechar a F10 com uma bateria de perguntas maior que as 24 do grupo novo, publicar o resultado no README e usá-lo num post no LinkedIn (publicado por ele). Esta etapa **mede**; não tem meta a cumprir, e o número vai para o README qualquer que seja.

## O conjunto: 150 perguntas novas (`eval/golden_f105.csv`)

Mesmas colunas de `eval/golden.csv`. Mesma proporção de categorias das 60:

| Categoria | Perguntas |
|---|---:|
| factual_textual | 38 |
| numerica | 38 |
| agregacao_filtro | 25 |
| tematica_global | 25 |
| multi_hop | 12 |
| fora_do_escopo | 12 |
| **total** | **150** |

### Sorteio das páginas (para não escolher as fáceis)

- **Universo:** páginas do PDF (1 a 423) com pelo menos 400 caracteres de texto ou ao menos uma tabela, **menos** as páginas que são gabarito de qualquer pergunta já existente (`golden.csv`, `golden_novas.csv`, `golden_agregacao.csv`, `golden_entidades.csv`). Assim nenhuma pergunta nova cai numa página em que o sistema já foi ajustado.
- **Sorteio:** `uv run python -m indexer.f105 sortear` (semente fixa 105) embaralha o universo e embaralha a lista de 138 categorias (as 150 menos as 12 fora do escopo). A i-ésima categoria recebe a próxima página da fila. A multi-hop recebe **duas** páginas seguidas da fila. A lista sai em `eval/f105-sorteio.json` e entra no mesmo commit desta medida.
- **Página que não serve para a categoria sorteada** (ex.: numérica numa página só de texto; multi-hop sem ligação real entre as duas páginas): a categoria pega a próxima página da fila, e a página pulada volta para o fim da fila. Cada pulo fica registrado no sorteio, com o motivo.
- **Temática:** a página sorteada define o tema (a seção dela). A pergunta pede um panorama desse tema, e o gabarito traz os pontos-chave com as páginas.
- **Fora do escopo (12):** escritas sem sorteio, cobrindo os mesmos tipos das 60: outra empresa, cotação, previsão, conselho de investimento, conhecimento geral e dado posterior ao documento.

### Regras de escrita

- Escrevo eu (Claude), lendo a página pelo texto e pelas tabelas em Markdown do documento indexado (v7). O leitor de páginas (`indexer.f105 pagina N`) **não mostra** a descrição nem as perguntas que o LLM gerou para cada tabela na indexação, que entram no índice e dariam vantagem ao sistema.
- Cada pergunta tem: gabarito, página(s), evidência (trecho curto que sustenta o gabarito) e, nas numéricas, valor e unidade.
- Pergunta em português natural, como um analista perguntaria, sem copiar a frase do documento.
- **Nenhuma pergunta é rodada no sistema antes do congelamento.** O congelamento é um commit com o sha256 de `eval/golden_f105.csv` anotado aqui. Depois dele, o CSV não muda.
- **Gabarito errado achado depois:** não se edita o congelado. Uma errata lista a pergunta e o conserto, e o relatório mostra os dois números, o congelado e o corrigido.

## A medida

- **Degraus:** **A3**, a busca vetorial com documento-pai e reranker, a linha de base (Python, `indexer.avaliar --degrau a3`), e **A6**, o agente completo (`npm run avaliar:ablacao -- --degrau a6`). O código, os modelos e o índice são os da v1 (`v1.0.0`), e o juiz é o mesmo, Gemma 4 26B-A4B (ADR-028 e ADR-030). Uma execução de cada.
- **Métricas:** as da v1: correção, fidelidade, recall de contexto, page recall@1/@6, página citada, acerto numérico e latência p50/p95.
- **Incerteza:**
  - IC de 95% por *bootstrap* (10.000 reamostragens das perguntas, semente 105) para a correção, a página citada e o acerto numérico de cada degrau;
  - IC da diferença A6 − A3 por *bootstrap* pareado (as mesmas perguntas nos dois degraus).
  - Por categoria, só a média: com 12 a 38 perguntas, o intervalo é largo e é mostrado como tal.
- **Comparação com a v1:** lado a lado com as 60 e as 24, sem misturar os conjuntos.
- **Rodada inválida:** se mais de 5% das perguntas tiverem erro do sistema ou falha do juiz (infraestrutura, como HTTP 500/502), a rodada é refeita e contada, e as perguntas não mudam. Abaixo de 5%, essas perguntas contam como zero e são listadas.
- **Relatório:** `eval/resultados/f105-bateria.md`, gerado por `uv run python -m indexer.f105 relatorio`, sem LLM.

## Ressalvas já sabidas

- As perguntas e os rótulos de calibração do juiz são do Claude, não de um especialista no documento. O sorteio de páginas tira a escolha das páginas, não a do texto da pergunta.
- Uma execução por degrau: a variância do Qwen (temperatura 0,2) e do juiz não é medida. O IC por bootstrap mede a incerteza da amostra de perguntas, não a do modelo.
- Mesma máquina e mesmo índice da v1. A latência vale para esta máquina.

## Congelamento (24/11/2026)

- `eval/golden_f105.csv`: 150 perguntas (38/38/25/25/12/12), sha256 `6efb5316d37a80f95126b0ceb94ca0f2d99fffcb8cdf2a55ce3e72245ed5019c`. Daqui em diante o arquivo não muda; gabarito errado vira errata.
- Validação mecânica antes do congelamento: `uv run --no-project --with pypdfium2 python -I eval/validar_golden.py --csv eval/golden_f105.csv --novas` com `erros: []`. A evidência de cada pergunta casa com o texto das páginas citadas no PDF e a `ausencia` das 12 fora do escopo não aparece no PDF.
- Páginas puladas pela regra: 74, registradas com o motivo em `eval/f105-sorteio.json` (numérica 44, agregação 11, temática 11, multi-hop 8). A maior parte eram currículos de administradores, que não têm quantidade para uma numérica nem tema para uma temática. Efeito: as numéricas caíram mais em páginas de tabelas e transações com partes relacionadas. Isso vai como ressalva no relatório.
- Desvio de procedimento: além do leitor `indexer.f105 pagina`, li as páginas pelo texto do próprio PDF (pypdfium2, o mesmo que o validador usa). Nenhum dos dois mostra a descrição nem as perguntas geradas pelo LLM na indexação.
- Nenhuma das 150 perguntas foi rodada no sistema antes deste commit.
- Relatório: `uv run python -m indexer.f105 relatorio` (lê `eval/resultados/f105-a3.json` e `f105-a6.json` e as pastas em `data/avaliacao/`), testado antes com notas sintéticas fora do repositório.

## Correção antes de rodar (28/11/2026)

O texto fixo das ressalvas do relatório (`indexer.f105 relatorio`) dizia "O juiz é o mesmo Qwen local da v1". Isso está errado: o juiz desta medida e da v1 é o Gemma 4 26B-A4B (`MODELO_JUIZ` em `indexer/avaliar.py`, ADR-028). Só a frase mudou. Nenhum cálculo, pergunta ou métrica foi alterado.

## Pedido do dono durante a r1 (28/11/2026)

Na r1 do A3, a pergunta **B106** voltou com `HTTPError: HTTP Error 500` (a 106ª, a primeira com erro). Pela regra acima, abaixo de 5% ela conta como zero e é listada. O dono pediu: "anota essa pergunta e no final da bateria refaz ela". Fica registrado antes de refazer:

- A regra fixada não muda. O número oficial é o da r1, com a pergunta com erro valendo zero.
- Depois do A6 e do juiz, cada pergunta com erro de sistema (do A3 ou do A6) é refeita **uma vez**, no mesmo degrau, com o mesmo código e o mesmo juiz, e o resultado sai numa linha à parte: "com as perguntas refeitas". O relatório mostra os dois números, e nenhuma outra pergunta é refeita.
- A refação é contada como execução, na tabela abaixo.

## Decisão do dono: consertar o reranker e rodar a bateria de novo (28/11/2026)

Os dois erros do A3 (B106 e B120) são HTTP 500 no `/v1/rerank`, confirmados no log do llama-swap. É a dívida da F9.3: o reranker roda com `-c 4096`, e uma chamada de 24 Pais longos estoura o contexto. O reranker só atua na consulta, então o conserto não exige reindexar. O dono decidiu: "pode esperar a bateria terminar, fazer esse conserto e depois rodar a bateria de novo". Fica registrado antes de tudo:

1. **A r1 termina como está**: A3, A6, juiz, relatório e a refação das perguntas com erro, como na seção acima. Os números da r1 são os da v1 (`v1.0.0`) e não mudam.
2. **Conserto (v1.0.1)**, com aceite fixado agora:
   - config do reranker em `infra/llama-swap.yaml` com contexto por documento de pelo menos 4.096 tokens (`-c` e `-np` explícitos);
   - cliente Python (`indexer.reranker`) e TS (`api/src/llm/cliente.ts`): num erro HTTP do rerank, refazer em duas metades; se uma metade ainda falhar, os Pais dela ficam com a ordem da recuperação, sem nota, e a falha é contada no resultado;
   - **aceite:** as chamadas de rerank das perguntas que falharam (B106 e B120, e outras que falharem na r1) voltam 200 com o conserto; o rerank de 24 Pais mantém o limite de 2 s do ADR-023 na mediana das 20 perguntas de `eval/perguntas_latencia.txt`; a suíte `interface` do Playwright continua verde.
3. **r2 da bateria**: o A3 e o A6 nas mesmas 150 perguntas congeladas, com o mesmo juiz, a mesma regra de rodada inválida e os nomes `f105r2-a3` e `f105r2-a6`. As linhas da r2 entram na tabela de execuções antes de rodar.
4. **Relatório:** a r1 (v1.0.0) e a r2 (v1.0.1) lado a lado, sem misturar. O README traz as duas, e diz qual é qual.

## Execuções (toda rodada é contada)

| Rodada | Degrau | Início | Resultado | Notas |
|---|---|---|---|---|
| r1 | A3 | 28/11/2026 | **feita** (fim 29/11 06:48): correção 0,49 (IC 0,42–0,56), página citada 0,58, acerto numérico 0,47; erros do sistema B106 e B120 (HTTP 500 no `/v1/rerank`, 2/150 < 5%, contam zero); juiz sem falha | `uv run python -m indexer.avaliar executar --degrau a3 --nome f105-a3 --golden ../eval/golden_f105.csv`, que gera e julga no mesmo processo. Antes disso: relógio conferido com a internet, `git fsck` limpo, 7.463 arquivos de cache válidos, SignalRGB fechado. Só o Neo4j e o llama-swap no ar. **Pausada às 14:35 a pedido do dono** (precisou do PC), no juiz do A3, com as 150 respostas geradas e 138 julgadas; juízo íntegro (nenhuma linha cortada). Retoma pelo mesmo comando, que pula as já julgadas. **Retomada em 29/11 às 06:43** pelo `infra/rodar-f105.ps1`, depois de o PC ser religado (boot 06:37) e da checagem: relógio igual ao da internet, `git fsck` limpo, 7.373 arquivos de cache válidos, app do SignalRGB fechado (o serviço segue com 15 MB e não pode ser parado sem administrador). A primeira pergunta depois da retomada carrega o modelo a frio, o que pode pesar na latência. Durante o juiz do A6 (29/11, ~69/150), o SignalRGB tinha reaberto sozinho e a RAM livre estava em 0,4 GB: a pedido do dono, fechei o SignalRGB, o Steam, o Discord, o wallpaper e o OpenVPN (RAM livre voltou a ~3 GB com o juiz carregado); nenhuma pergunta deu erro, e o juiz seguiu sem parar. |
| r1 | A6 | 28/11/2026 → 29/11 | **feita** (gerar 06:48–08:01, julgar até 12:02): correção 0,63 (IC 0,56–0,69), página citada 0,87, acerto numérico 0,78; nenhum erro do sistema registrado, mas ver a ressalva abaixo (18 HTTP 500 do rerank engolidos) | `npm run avaliar:ablacao -- --degrau a6 --nome f105-a6 --golden eval/golden_f105.csv`, depois `uv run python -m indexer.avaliar executar --degrau a6 --nome f105-a6 --golden ../eval/golden_f105.csv`, que julga. Roda depois do A3, na mesma pilha. |
| r1 refeitas | A3 | 29/11/2026 | registrada antes de rodar | Pedido do dono (seção acima): B106 e B120, uma vez, com o mesmo código (`v1.0.0` + os commits só de registro), o mesmo índice e o mesmo juiz. `eval/golden_f105_refeitas_a3.csv` é um recorte do congelado (só as duas linhas, copiadas pelo `csv` do Python; sha256 do congelado conferido, `6efb5316…`; sha256 do recorte `b655b1fe…`). Comando: `uv run python -m indexer.avaliar executar --degrau a3 --nome f105-a3-refeitas --golden ../eval/golden_f105_refeitas_a3.csv`. O A6 não tem pergunta com erro do sistema para refazer. |
| r1 refeitas (tentativa 1) | A3 | 29/11 12:04 | **falhou antes de responder**: o `avaliar` aquece os modelos com a 1ª pergunta do conjunto (`sistema(casos[0])`, fora do tratamento por pergunta), e a 1ª do recorte é a B106, que deu de novo HTTP 500 no `/v1/rerank` e derrubou o processo em 10 s. Leitura: o erro da B106 se repete com o código congelado (não é transitório). Nada foi gravado. |
| r1 refeitas (tentativa 2) | A3 | 29/11 12:04 | **mesmo erro**: a B120 também deu HTTP 500 no `/v1/rerank` no aquecimento (5 s). Conclusão da refação: os dois erros se repetem com o código congelado; a linha "com as perguntas refeitas" é igual ao número oficial (as duas seguem valendo zero) e não é publicada à parte. | Só a B120 (`eval/golden_f105_refeitas_a3_b120.csv`, recorte do recorte), mesmo comando com `--nome f105-a3-refeitas-b120`. Se ela também derrubar o aquecimento, o resultado é o mesmo da B106: erro repetido. Não há terceira tentativa; a B106 não é refeita de novo, porque o aquecimento não deixa o código congelado registrá-la como erro. |
| r2 | A3 | 29/11/2026 → 30/11 | **feita** (gerar 29/11 12:26–12:45; julgar até a pausa de 13:18, retomada 30/11 07:15, fim 09:23): correção 0,51 (IC 0,43–0,58), página citada 0,58, acerto numérico 0,47; **nenhum erro do sistema** (B106 e B120 respondidas e julgadas certas, 1,0); juiz sem falha; **0 linhas de 500 do rerank** (0 em `f105r2-a3-swap-p1.log`, até a pausa, + 0 em `f105r2-a3-swap.log`, depois dela; o relatório cita só o segundo arquivo) | Código `v1.0.1` (tag sobre 4275294, ADR-085: reranker com 4 slots de 4.096 tokens e rerank em metades num erro HTTP), mesmo índice, mesmo juiz, as mesmas 150 perguntas congeladas. `.\infra\rodar-f105.ps1 -Rodada r2`, que roda `indexer.avaliar executar --degrau a3 --nome f105r2-a3` e guarda o log do llama-swap em `data/avaliacao/f105r2-a3-swap.log`. Aceite do conserto já cumprido antes da r2 (ADR-085): B106/B120 200, mediana do rerank 1,17 s, `interface` 236/236. **Pausada às 13:18 de 29/11 a pedido do dono** (precisou do PC): geração do A3 completa (150 respostas, **nenhum erro do sistema**, nenhuma linha de 500 do rerank no log), juiz em 23/150, arquivos íntegros. O log do llama-swap até a pausa ficou em `data/avaliacao/f105r2-a3-swap-p1.log` (o reinício apaga o log em memória; na retomada, a contagem do A3 soma este arquivo e o que o script guardar). Retoma por `.\infra\rodar-f105.ps1 -Rodada r2`, que pula as já feitas. **Retomada às 07:15 de 30/11** com o mesmo comando: o PC reiniciou às 07:04; relógio, `git fsck`, arquivos (150 respostas, juiz em 23 ids) e a configuração do reranker (`--no-kv-unified`) conferidos; SignalRGB, Steam, Discord, wallpaper e OpenVPN fechados. |
| r2 | A6 | 30/11/2026 | **feita** (gerar 09:23–10:35, julgar até 14:25): correção 0,62 (IC 0,56–0,68), página citada 0,86, acerto numérico 0,71; nenhum erro do sistema; juiz sem falha; **0 linhas de 500 do rerank** no log da geração (na r1, 18). Durante o juiz, com a RAM livre em 1,5 GB, o dono autorizou fechar a Steam (tinha reaberto sozinha) e o AMDChat (~0,5 GB); o ritmo do juiz não mudou (~1,5–1,7 min por pergunta) | Mesmo script: `npm run avaliar:ablacao -- --degrau a6 --nome f105r2-a6`, log do llama-swap em `data/avaliacao/f105r2-a6-swap.log` (as falhas do rerank que o agente engole saem dali), depois o juiz. Relatório: `indexer.f105 relatorio --a3 f105r2-a3 --a6 f105r2-a6 --saida f105r2-bateria.md --rotulo 'r2 (v1.0.1)' --anterior-a3 f105-a3 --anterior-a6 f105-a6`. A r1 (`f105-bateria.md`) não muda. |

## Achado depois da r1: o A6 também levou HTTP 500 do reranker, sem registrar (29/11/2026)

Lendo o log do llama-swap (`/logs`, desde o reinício de 29/11 às 06:43, que cobre o fim do juiz do A3, a geração inteira do A6 e o juiz do A6), há **18 respostas HTTP 500 em `/v1/rerank`**, todas na janela da geração do A6. No agente em TS, `buscar_trechos` (e `entidade`) tratam a falha do reranker como refinamento perdido: os Pais seguem na ordem da busca, com um aviso na saída da ferramenta, e a pergunta não vira erro. Por isso o relatório diz "A6: nenhuma" na lista de erros do sistema.

- O número oficial da r1 não muda: a regra fixada conta erro do sistema, e nenhuma pergunta do A6 falhou.
- Não dá para dizer quais perguntas tiveram o rerank perdido: o `respostas.jsonl` do A6 guarda a lista de ferramentas, não a saída delas. **Correção da contagem (29/11, antes da r2):** o cliente TS (`ClienteLlm`) refaz uma vez toda chamada que volta 5xx, então um rerank perdido deixa **duas** linhas de 500 no log, e um 500 seguido de sucesso deixa uma. As 18 linhas são, portanto, **no máximo 9 chamadas de rerank perdidas** (2f + r = 18), em no máximo 9 das 150 perguntas. Conferido ao vivo: a chamada da B106 pelo cliente TS na config antiga deixou 2 linhas de 500 e depois voltou com as 24 notas pelas metades (conserto v1.0.1).
- Vai como ressalva no relatório e no README. É mais um motivo do conserto v1.0.1, e o aceite dele (seção acima) passa a valer também para o A6: na r2, contar as falhas do rerank pelo log do llama-swap nas duas gerações.

## Errata do relatório (29/11/2026, antes de gerá-lo de novo)

A tabela "Ao lado da v1" do relatório da r1 lia as execuções `v1-a6` e `v1n-a6` para o A6 das 60 e das 24. Elas são da **F9.1, de antes do conserto da F9.4** (correção 0,59 e 0,46). O A6 congelado na v1 é a r3 da F9.4, `f94r3-a6` e `f94r3n-a6` (0,87 e 0,77), que o `indexer.f95` e o README usam. O A3 (`v1-a3`, `v1n-a3`) estava certo.

- Conserto: só os dois nomes em `indexer/f105.py`. Nenhuma pergunta, nota, métrica ou número das 150 muda.
- O relatório da r1 é gerado de novo com o conserto (sem LLM). Comparar o 0,63 das 150 com o 0,87 das 60 é o que a tabela deve mostrar: a queda é o que se espera de um conjunto em que o sistema não foi ajustado.

## Leitura da r2 (30/11/2026)

- **O conserto cumpriu o que prometia:** nas 300 respostas da r2 não há nenhum erro do sistema e nenhuma linha de 500 no `/v1/rerank` (na r1 eram 2 erros no A3 e 18 linhas no A6). B106 e B120, que davam erro na r1 (e de novo na refação com o código congelado), agora são respondidas e julgadas certas.
- **Os números ficam onde estavam.** Correção: A3 0,49 → 0,51 e A6 0,63 → 0,62, empates pela regra (diferença < 0,05). Página citada: 0,58 → 0,58 e 0,87 → 0,86. O acerto numérico do A6 foi de 0,78 para 0,71: das 49 perguntas, 5 mudaram (1 subiu, 4 caíram: B055, B076, B119, B136; subiu a B034), e o 0,78 da r1 está dentro do IC da r2 (0,59–0,84).
- **Isso mede a variação entre execuções, que a r1 sozinha não mostrava:** na correção, 9 das 150 perguntas mudaram de nota no A3 (2 delas são B106/B120) e 20 no A6 (9 subiram, 11 caíram). O A6 varia mais porque tem mais chamadas ao LLM por pergunta (agente, crítico, redator), além do juiz. Com uma execução por rodada não dá para separar o efeito do conserto dessa variação; por isso nenhuma das duas rodadas substitui a outra.
- **Publicação:** a r1 (`f105-bateria.md`, v1.0.0) e a r2 (`f105r2-bateria.md`, v1.0.1) ficam as duas, lado a lado, cada uma com a sua versão. O número de referência das 150 passa a ser o da r2, porque é o do código atual e não tem perguntas zeradas por erro do sistema; a r1 continua publicada como foi medida.
