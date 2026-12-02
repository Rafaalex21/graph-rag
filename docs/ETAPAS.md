# Etapas — GraphRAG Local

> Plano executável derivado de [`ARQUITETURA.md`](./ARQUITETURA.md). Este arquivo alimenta o painel de acompanhamento: altere-o, e o painel muda junto.
>
> **Versão:** 0.1 · 27/10/2026 · atualizado em 30/11/2026 (F0 a F9 condensadas, com o texto integral em [`ETAPAS-historico.md`](./ETAPAS-historico.md); F11 aberta e o artigo movido para ela)

## Como ler e editar

- Cada fase começa com `## F<n> · Título`.
- Linhas `> chave: valor` logo abaixo do título descrevem a fase (`objetivo`, `capítulos`, `modelos`, `entrega`, `esforço`).
- Tarefas: `- [ ]` pendente · `- [~]` em andamento · `- [x]` concluída · `- [!]` bloqueada. O identificador vem em negrito: `**F2.3**`.
- Sob cada tarefa, sub-itens `aceite:` (critério verificável), `depende:` (IDs) e `nota:`.
- Uma tarefa só se marca `[x]` quando o critério de aceite foi verificado — não quando o código "parece pronto".

## F0 · Fundações e ambiente
> objetivo: Ambiente reproduzível, com cada modelo medido nesta GPU antes de qualquer linha de RAG.
> capítulos: Apêndice A
> modelos: todos (download, verificação e medição)
> entrega: llama-swap com perfis funcionando, Neo4j com APOC e GDS, esqueleto dos três apps
> esforço: M
> histórico: notas, resultados e rodadas de cada tarefa em `docs/ETAPAS-historico.md`

- [x] **F0.0** Redigir a especificação v0.1 (`ARQUITETURA.md`, `ETAPAS.md`) e publicar o painel
  - aceite: documentos revisados por Primo
- [x] **F0.1** Criar o repositório com a estrutura da §10 e mover os documentos para `docs/`
  - aceite: commit inicial com README apontando para os documentos
  - depende: F0.0
- [x] **F0.2** Instalar o llama.cpp em dois builds (Vulkan e HIP/ROCm) e fixar a versão em `infra/models.lock.json`
  - aceite: `llama-server --list-devices` mostra a RX 9070 nos dois builds
- [x] **F0.3** Baixar os GGUF da matriz (§8) e registrar repositório, arquivo, quantização e SHA-256
  - aceite: `infra/verify_models.ps1` confere todos os hashes sem erro
- [x] **F0.4** Medir cada LLM com `llama-bench` (pp512 e tg128) nos dois backends
  - aceite: tabela em `docs/adr/ADR-001-backend.md`; backend escolhido para `indexar` e para `consultar`
  - depende: F0.2, F0.3
- [x] **F0.5** Calibrar `--n-cpu-moe` do Qwen3.6-35B-A3B para 2 × 16K de contexto
  - aceite: pico de VRAM ≤ 15,2 GB e de RAM ≤ 28 GB; geração ≥ 20 tok/s
  - depende: F0.4
- [x] **F0.6** Configurar o `llama-swap` com os perfis `indexar`, `vetorizar`, `consultar`, `consultar-rapido` e `avaliar`
  - aceite: `/v1/models` lista todos; `/v1/embeddings` e `/v1/rerank` respondem; troca de perfil ≤ 60 s
  - depende: F0.5
- [x] **F0.7** Subir o Neo4j 2026.10 com APOC e GDS, nativo no Windows (JDK portátil, sem Docker nem WSL2), com dados persistentes fora do pacote
  - aceite: `RETURN gds.version(), apoc.version()` responde; processo do Neo4j com ≤ 2 GB de RAM; escuta só em 127.0.0.1
- [x] **F0.8** Esqueleto dos três apps (indexador em Python com `uv`, API em TypeScript, web em Angular 22) com lint e testes vazios
  - aceite: `uv run pytest`, `npm test` e `ng test` verdes
  - depende: F0.1

## F1 · Corpus e parsing
> objetivo: Converter o documento sem perder página, seção, sinal ou escala — erros aqui contaminam tudo o que vem depois.
> capítulos: 2, 3
> modelos: Docling (layout + TableFormer) · Granite-Docling-258M como reserva
> entrega: DoclingDocument fiel, árvore de seções e normalizador numérico testado
> esforço: M
> histórico: notas, resultados e rodadas de cada tarefa em `docs/ETAPAS-historico.md`

- [x] **F1.1** Escolher o documento pelos critérios da §16 e registrar no ADR-009
  - aceite: ADR com fonte, número de páginas, idioma e condições de uso
- [x] **F1.2** Separar um recorte de até 80 páginas, com narrativa e tabelas, para os ciclos rápidos de F1 a F5
  - aceite: recorte salvo em `data/raw/` e descrito no ADR-009
  - depende: F1.1
- [x] **F1.3** Converter com Docling (OCR desligado, TableFormer *accurate*) e salvar o JSON
  - aceite: 100% das páginas com texto; tempo de conversão registrado
  - depende: F1.2
- [x] **F1.4** Remover cabeçalhos e rodapés repetidos e associar notas de rodapé
  - aceite: nenhuma linha repetida em mais de 30% das páginas
  - depende: F1.3
- [x] **F1.5** Construir a árvore de seções (título, nível, páginas)
  - aceite: o sumário gerado bate com o índice do PDF em ≥ 95% das entradas
  - depende: F1.3
- [x] **F1.6** Auditar 15 tabelas sorteadas contra o PDF (valores, sinais, escala, cabeçalhos)
  - aceite: ≥ 13 de 15 sem erro de valor; achados em `docs/auditoria-tabelas.md`
  - depende: F1.3
- [x] **F1.7** Implementar o normalizador numérico (pt-BR e EN, parênteses, "em milhões", %, p.b.)
  - aceite: ≥ 30 testes unitários passando

## F2 · Linha de base vetorial
> objetivo: Uma linha de base honesta — do RAG ingênuo ao avançado — contra a qual o grafo será medido.
> capítulos: 2, 3
> modelos: Qwen3-Embedding-0.6B · Qwen3-Reranker-0.6B · Qwen3.6-35B-A3B
> entrega: retriever de trechos com parent-document e rerank, respondendo com citações pela CLI
> esforço: M
> histórico: notas, resultados e rodadas de cada tarefa em `docs/ETAPAS-historico.md`

- [x] **F2.1** Gerar Pais (≈ 1.200 tokens, sem cruzar seção, com páginas) e Filhos (≈ 320 tokens, 12% de sobreposição, prefixo com o caminho da seção)
  - aceite: tokens contados via `/tokenize`; nenhum Pai acima de 1.600 tokens
  - depende: F1.5
- [x] **F2.2** Aplicar as *constraints* da §6.3 e carregar Document, Section, Parent e Child
  - aceite: consultas de sanidade da §6.4 sem órfãos
  - depende: F0.7, F2.1
- [x] **F2.3** Embutir os Filhos e criar `child_vec` (1024 dims, cosseno)
  - aceite: índice ONLINE; autoteste trecho → si mesmo com recall@1 ≥ 0,98
  - depende: F2.2
- [x] **F2.4** Criar `child_ft` e a busca híbrida em duas variantes: normalização pelo máximo (cap. 2) e RRF
  - aceite: vetor, híbrido-máximo e híbrido-RRF selecionáveis por flag
  - depende: F2.3
- [x] **F2.5** Retriever parent-document: k×4 filhos → deduplicação por Pai → top-k
  - aceite: nenhum Pai duplicado; ≤ 300 ms sem rerank
  - depende: F2.3
- [x] **F2.6** Reranquear os Pais com Qwen3-Reranker-0.6B via `/v1/rerank`
  - aceite: 24 Pais reranqueados em ≤ 2 s
  - depende: F2.5, F0.6
- [x] **F2.7** Tabelas: descrição e 3 a 5 perguntas hipotéticas por tabela, embutidas em `question_vec`
  - aceite: 100% das tabelas com perguntas; 10 revisadas à mão
  - depende: F2.2
- [x] **F2.8** Reescritas opcionais da consulta: step-back e HyDE
  - aceite: flags `--stepback` e `--hyde` na CLI
- [x] **F2.9** CLI `ask` respondendo só com o contexto e citando `[p. N]`
  - aceite: 5 perguntas de fumaça com a página correta
  - depende: F2.6

## F3 · Benchmark e avaliação v0
> objetivo: Medir a linha de base antes de construir o grafo; daqui em diante, toda mudança é um número.
> capítulos: 8
> modelos: Gemma 4 26B-A4B (juiz, perfil avaliar)
> entrega: golden set, harness de avaliação e tabela A0–A3
> esforço: M
> histórico: notas, resultados e rodadas de cada tarefa em `docs/ETAPAS-historico.md`

- [x] **F3.1** Redigir 60 perguntas com gabarito, na distribuição da §13.1
  - aceite: `eval/golden.csv` com pergunta, gabarito (texto ou Cypher), páginas e rota esperada
  - depende: F1.1
- [x] **F3.2** Implementar recall de contexto, fidelidade e correção com o juiz local (prompts do cap. 8); RAGAS como opção
  - aceite: as três métricas rodam no golden set inteiro sem intervenção
  - depende: F3.1, F0.6
- [x] **F3.3** Acrescentar page recall@k, acerto numérico (tolerância 0,5%) e latência p50/p95
  - aceite: relatório único por execução em `eval/resultados/`
  - depende: F3.2
- [x] **F3.4** Calibrar o juiz contra 20 rótulos manuais
  - aceite: concordância ≥ 80%
  - depende: F3.2
- [x] **F3.5** Rodar A0, A1, A2 e A3 e publicar a tabela
  - aceite: `eval/resultados/v0.md` com as quatro linhas e as métricas da §13.2
  - depende: F2.9, F3.3

## F4 · Grafo de domínio
> objetivo: Transformar o texto em fatos consultáveis — filtrar, somar e comparar exige estrutura, não similaridade.
> capítulos: 6
> modelos: Qwen3.6-35B-A3B com JSON Schema (perfil indexar)
> entrega: fatos financeiros, organizações, pessoas, segmentos, riscos e eventos no grafo, com lastro
> esforço: G
> histórico: notas, resultados e rodadas de cada tarefa em `docs/ETAPAS-historico.md`

- [x] **F4.1** Modelar em Pydantic os esquemas da §5 I-5, com descrição em cada campo e `Optional` onde puder faltar
  - aceite: JSON Schema gerado e versionado em `contracts/`
- [x] **F4.2** Extrair por Pai e por Tabela com `response_format: json_schema`, cache por hash e retomada
  - aceite: 100% de JSON válido; interromper e retomar não repete chamadas
  - depende: F4.1, F2.1
- [x] **F4.3** Lastro numérico: rejeitar fatos cujo valor normalizado não aparece na evidência
  - aceite: taxa de rejeição registrada; 30 fatos aceitos auditados com ≥ 95% corretos
  - depende: F4.2, F1.7
- [x] **F4.4** Importar com MERGE e IDs determinísticos
  - aceite: importar duas vezes não altera nenhuma contagem
  - depende: F4.3
- [x] **F4.5** Resolução de entidades: normalização, bloqueio, similaridade, confirmação por LLM e `apoc.refactor.mergeNodes`
  - aceite: 20 fusões auditadas com ≥ 90% corretas; aliases preservados
  - depende: F4.4
- [x] **F4.6** Catálogo de métricas canônicas (`Metric`) e mapeamento terminológico PT↔EN
  - aceite: ≥ 95% dos fatos ligados a uma métrica canônica
  - depende: F4.4

## F5 · Camada MS GraphRAG
> objetivo: Entidades, relações e comunidades resumidas para perguntas sobre "quem" e sobre "o todo".
> capítulos: 7
> modelos: Qwen3.6-35B-A3B · Qwen3-Embedding-0.6B
> entrega: entidades e relações resumidas, comunidades Leiden hierárquicas com relatórios embutidos
> esforço: G
> histórico: notas, resultados e rodadas de cada tarefa em `docs/ETAPAS-historico.md`

- [x] **F5.1** Fixar os tipos de entidade financeiros (§5 I-6) e o prompt de extração em JSON
  - aceite: prompt versionado; 5 Pais extraídos e revisados à mão
- [x] **F5.2** Extração aberta por Pai, com *gleaning* configurável
  - aceite: ganho do *gleaning* medido em 20 Pais e decidido em ADR
  - depende: F5.1
- [x] **F5.3** Convergir entidades abertas e de domínio pela mesma resolução da F4.5
  - aceite: nenhum par duplicado entre camadas na amostra de 30 entidades mais citadas (ajustado em 04/11/2026 com a aprovação do usuário: até 2 pares, todos documentados no ADR-040; a F5.8 mede de novo no documento inteiro)
  - depende: F5.2, F4.5
- [x] **F5.4** Resumir descrições de entidades e relações, com ranking e teto para supernós
  - aceite: nenhum prompt estoura o contexto; emissor resumido em dois níveis
  - depende: F5.3
- [x] **F5.5** Leiden hierárquico no GDS (peso = força), excluindo o emissor da projeção
  - aceite: modularidade e número de comunidades por nível registrados
  - depende: F5.4
- [x] **F5.6** Relatórios de comunidade em JSON e embeddings em `community_vec`
  - aceite: 100% com relatório válido; 10 revisados à mão
  - depende: F5.5
- [x] **F5.7** Embutir os resumos de entidade em `entity_vec`
  - aceite: índice ONLINE; busca "entidade → si mesma" com recall@1 ≥ 0,95
  - depende: F5.4
- [x] **F5.8** Indexar o documento inteiro (423 páginas) com o pipeline das fases F1 a F5, numa execução noturna
  - aceite: 423 páginas processadas; contagens do grafo registradas (Parent, Child, Table, FinancialFact, __Entity__, __Community__); consultas de sanidade da §6.4 sem órfãos; reexecutar não repete chamadas ao LLM
  - depende: F5.6, F5.7, F4.6

## F6 · Recuperadores de grafo
> objetivo: Cada pergunta encontra a ferramenta certa — templates para o previsível, Text2Cypher para o resto.
> capítulos: 4, 7
> modelos: Qwen3.6-35B-A3B · neo4j Text2Cypher Gemma 3 4B (comparação)
> entrega: busca local, busca global, templates Cypher e Text2Cypher com guarda-corpos
> esforço: G
> histórico: notas, resultados e rodadas de cada tarefa em `docs/ETAPAS-historico.md`

- [x] **F6.1** Busca local (Cypher do cap. 7 adaptado) com limites de trechos, comunidades e relações
  - aceite: perguntas "quem é…" do golden set com recall de contexto ≥ 0,8
  - depende: F5.7
  - nota: aceite com n = 3, e a configuração foi ajustada olhando essas três perguntas
- [x] **F6.2** Busca global *map-reduce* com escolha de nível e limiar de *rating*
  - aceite: ≤ 90 s no perfil `consultar`, com progresso por comunidade
  - depende: F5.6
- [x] **F6.3** Templates Cypher: `fato_financeiro`, `serie_metrica`, `comparar_segmentos`, `riscos`, `eventos`, `pessoas_cargos`
  - aceite: testes de contrato contra o grafo real
  - depende: F4.6
- [x] **F6.4** Text2Cypher com esquema (APOC), terminologia, *few-shot* e instruções de formato
  - aceite: acurácia de execução ≥ 70% nas perguntas de agregação
  - depende: F4.6
- [x] **F6.5** Guarda-corpos: sessão READ, cláusulas proibidas, `EXPLAIN`, `LIMIT`, tempo-limite e uma autocorreção
  - aceite: 20 entradas maliciosas ou malformadas bloqueadas sem escrita no banco
  - depende: F6.4
- [x] **F6.6** Comparar o especialista Text2Cypher Gemma 3 4B com o LLM principal
  - aceite: ADR com acurácia de execução e latência dos dois
  - depende: F6.4

## F7 · Agente e API
> objetivo: Orquestrar reescrita, rota, ferramentas, crítica e redação — e transmitir cada passo à interface.
> capítulos: 5
> modelos: Qwen3.6-35B-A3B · gpt-oss-20b (perfil rápido)
> entrega: API TypeScript com SSE, 12 ferramentas e telemetria
> esforço: G
> histórico: notas, resultados e rodadas de cada tarefa em `docs/ETAPAS-historico.md`

- [x] **F7.1** Cliente LLM em TypeScript (SDK OpenAI → llama-swap) com perfis, tempos-limite e `chat_template_kwargs`
  - aceite: testes de integração para chat, *tool call*, embeddings e rerank
  - depende: F0.6, F0.8
- [x] **F7.2** Atualizador de pergunta com decomposição em subperguntas
  - aceite: 10 perguntas compostas decompostas corretamente
  - depende: F7.1
- [x] **F7.3** Roteador com *tool calling* nativo e as ferramentas da §7.2 (oito na especificação, 12 no código, ADR-054)
  - aceite: acurácia de rota ≥ 85% no golden set
  - depende: F7.2, F6.1, F6.2, F6.3, F6.5
- [x] **F7.4** Crítico com uma rodada extra e critério de saída
  - aceite: nenhuma conversa ultrapassa duas rodadas; casos "ausente" respondidos como ausentes
  - depende: F7.11
- [x] **F7.5** Redator: citações por id → página, números em pt-BR, "não consta" quando faltar
  - aceite: 100% das afirmações numéricas citadas no golden set
  - depende: F7.4
  - nota: 93,75% na medida original; 100% pós-hoc, com a régua corrigida depois de ver o golden, aceito pelo dono em 07/11/2026
- [x] **F7.6** Endpoint SSE `/api/chat` e rotas `/api/fonte`, `/api/documento/pdf`, `/api/grafo`, `/api/saude`, `/api/feedback`
  - aceite: testes de contrato contra `contracts/api.openapi.yaml`; primeiro evento em ≤ 1 s
  - depende: F7.5
- [x] **F7.7** Telemetria em JSONL por requisição (rota, ferramentas, tokens, latência)
  - aceite: relatório diário gerado a partir dos logs
  - depende: F7.6
- [x] **F7.8** Executor de ferramentas em TypeScript: contrato `evidence[]`, `neo4j-driver` (sessão `READ`) e os templates Cypher da F6.3
  - aceite: `fato_financeiro`, `serie_metrica`, `comparar_segmentos`, `riscos`, `eventos` e `pessoas_cargos` devolvem, no grafo real, os mesmos valores, escalas, divergências e páginas que o Python nas perguntas do teste de contrato da F6.3; `pessoas_cargos` sem filtro recusa
  - depende: F7.3, F6.3
- [x] **F7.9** Buscas em TypeScript: `buscar_trechos`, `buscar_tabelas`, `entidade` e `resposta_ja_dada`
  - aceite: embedding de consulta e rerank pelo cliente da F7.1; page recall@k por regex nas perguntas do golden com gabarito não inferior ao do Python (F3.3), e T15 (cargo → pessoa) resolvida pela `entidade`
  - depende: F7.8, F6.1
- [x] **F7.10** `consultar_grafo` (Text2Cypher com guarda-corpos) e `panorama` (busca global) em TypeScript
  - aceite: guarda com 26 de 26 entradas maliciosas bloqueadas e sem escrita no grafo real; Text2Cypher com acurácia de execução ≥ 90% nas 10 perguntas de teste da F6.4; `panorama` em ≤ 60 s nas 10 perguntas da F6.2
  - depende: F7.8, F6.2, F6.4, F6.5
- [x] **F7.11** Agente: atualizador, roteador e executor em ondas, com `evidence[]` por subpergunta
  - aceite: as 60 perguntas do golden executam ponta a ponta sem erro de ferramenta, com a rota e o tempo de cada etapa registrados, e o page recall não é inferior ao do Python (reescrito em 07/11, pós-hoc, a pedido do dono do projeto: "…e o page recall em @6 não é inferior ao do Python, e em @1 e @3 fica a no máximo 2 perguntas de 55 dele"; o texto original, "não é inferior" em @1, @3 e @6, **não foi atendido**)
  - depende: F7.9, F7.10
  - nota: marcada [x] pelo dono com o aceite reescrito pós-hoc; pelo critério original (≥ o Python em todos os k), a v3 ficava abaixo em @1 e @3
- [x] **F7.12** Medir o redator e o agente em perguntas novas, fora do golden e de tudo o que já foi visto
  - aceite: pelo menos 20 perguntas novas, nas categorias do golden, com gabarito e páginas fechados **antes** de rodar; mede-se o page recall @1, @3 e @6 do agente (F7.11) e a parcela de afirmações numéricas citadas do redator (F7.5) com a régua final, sem ajustar prompt, régua nem limiar depois de ver o resultado; ADR compara com os valores do golden (agente v3 0,44/0,57/0,63; redator 100% pós-hoc) e diz se o aceite pós-hoc das duas tarefas se sustenta
  - depende: F7.5, F7.11
  - nota: nas 21 perguntas novas, os aceites pós-hoc da F7.11 e da F7.5 se sustentam
- [x] **F7.13** Modo rápido do agente (`profile: consultar-rapido`)
  - aceite: `POST /api/chat` com `profile: "consultar-rapido"` deixa de responder 400 e usa só a rodada 1 do ciclo, com o crítico apenas dizendo o que faltou (`podeBuscarMais: false`, ADR-060); mede-se, nas perguntas simples do golden, a parcela com resposta completa em ≤ 20 s (RNF-2) e a queda do page recall @3 frente ao perfil `consultar`, e o ADR registra os dois números
  - depende: F7.4, F7.6, F7.11
- [x] **F7.14** Telemetria: relatório agendado, rotação dos logs, notas ligadas às perguntas e custo do registrador medido
  - aceite: `infra/relatorio-diario.ps1` gera o relatório do dia anterior e remove os logs com mais de N dias (padrão 30), testado com logs de datas diferentes; o relatório mostra a nota de cada pergunta ligando o `/api/feedback` ao registro pelo `mensagemId`; a diferença de latência do `/api/chat` e de uma rota simples com e sem telemetria é medida e registrada em ADR
  - depende: F7.7

## F8 · Interface Angular
> objetivo: Um assistente que mostra o caminho: rota, Cypher, evidências e páginas a um clique.
> capítulos: —
> modelos: — (consome a API)
> entrega: chat com streaming, painel de rastro, visualizador de fontes e explorador de grafo
> esforço: G
> histórico: notas, resultados e rodadas de cada tarefa em `docs/ETAPAS-historico.md`

- [x] **F8.1** Shell em Angular 22 (standalone, signals, rotas), tema claro e escuro
  - aceite: build de produção sem avisos
  - depende: F0.8
- [x] **F8.2** Chat com streaming SSE (`fetch` + `ReadableStream`), markdown sanitizado e chips de citação
  - aceite: a tela mostra sinal de vida em ≤ 1 s e o texto aparece em pedaços, com a resposta terminando em ≤ 5 s depois do primeiro token, em 5 perguntas simples do golden (reescrito pós-hoc pelo dono do projeto em 09/11/2026; o original era "tokens aparecem em ≤ 5 s numa pergunta simples")
  - depende: F7.6, F8.1
  - nota: marcada [x] pelo dono com o aceite reescrito pós-hoc; pelo original (1º token ≤ 5 s), 0 de 5. O RNF-2 segue não cumprido
- [x] **F8.3** Painel "Rastro": reescrita, rota, Cypher, evidências e crítica em linha do tempo
  - aceite: todos os eventos da §11.1 representados
  - depende: F8.2
- [x] **F8.4** Visualizador de fonte com pdf.js: abre a página citada e destaca o trecho
  - aceite: 10 citações sorteadas abrem na página certa
  - depende: F8.2
- [x] **F8.5** Explorador do subgrafo usado na resposta, com expansão por clique
  - aceite: subgrafo de uma pergunta "quem é…" renderizado em ≤ 1 s
  - depende: F8.2
- [x] **F8.6** Configurações de perfil e modo de recuperação
  - aceite: trocar o modo muda a rota observada no Rastro
  - depende: F8.3
- [x] **F8.7** Selo de saúde e feedback por resposta
  - aceite: 5 perguntas do golden set feitas pela interface sem tocar no terminal
  - depende: F8.6
- [x] **F8.8** Testes E2E com Playwright (skill de testes E2E-first) dos fluxos da interface, com relatório reproduzível
  - aceite: `npx playwright test` verde e gera `playwright-report/`, `test-results/results.json` e traces; cobre chat com citação que abre a página certa, troca de modo que muda a rota no Rastro, resposta "não consta" e erro da API; um teste `@smoke` roda contra a pilha local real
  - depende: F8.7, F8.9, F8.10
- [x] **F8.9** Tela do usuário final (assistente) e modo técnico para desenvolvedores
  - aceite: as 5 perguntas do golden (T15, N01, G03, P01, F01) feitas só pela tela `/assistente` mostram em cada resposta o selo de estado certo, a fonte que abre a página certa do PDF, o passo a passo e a nota registrada; o modo técnico continua em `/chat`. Medida pré-registrada em `eval/f89-medida-assistente.md`
  - depende: F8.7
  - nota: 5 de 5 só na terceira rodada; as anteriores ficam contadas
- [x] **F8.10** Geração de gráficos, tabelas e arquivos do pacote Office pelo assistente
  - aceite: no `/assistente`, pedidos como "faça um gráfico do lucro líquido dos últimos anos", "monte uma tabela comparando os segmentos" e "gere uma planilha / um documento / uma apresentação com isso" devolvem o gráfico e a tabela na própria resposta e um arquivo `.xlsx`, `.docx` ou `.pptx` para baixar. O modelo local só escreve a **especificação** (JSON validado por esquema: tipo, título, séries, colunas, linhas); quem desenha e grava o arquivo é código determinístico. Cada número do gráfico, da tabela e do arquivo vem de um dado citado (fato do grafo ou trecho com página) e leva a página de origem; um pedido para o qual o documento não tem o dado recusa ("não consta") em vez de preencher. Medida pré-registrada em `eval/f810-medida-geracao.md` (pedidos fixados antes de rodar; cada número conferido contra o fato no grafo; cada arquivo relido pela biblioteca e aberto; regra de aceite fixada antes)
  - depende: F8.9
  - nota: fechada pela F8.10d (5 de 5, pedidos novos) depois do conserto do ADR-076; as rodadas A (2 de 5), B (4 de 5) e C (3 de 5) não cumpriram e ficam contadas
- [x] **F8.11** Visão dev na tela do assistente: o Rastro técnico com o design do `/assistente`, ligada e desligada por um botão
  - aceite: no `/assistente`, o botão "Visão dev" (interruptor, desligado por padrão, a escolha sobrevive ao recarregar) mostra, com o design da tela do usuário, tudo o que o modo técnico mostra de uma resposta: (1) em cada cartão, a rota, as ferramentas, o tempo total, os tokens e o estado; (2) num painel "Bastidores" ao lado, que se enche ao vivo enquanto a resposta chega, a linha do tempo (pergunta reescrita, rota, cada ferramenta com evidências e tempo, a consulta Cypher sempre à vista e com as linhas e o tempo, a crítica com o que faltou, o reparo e o fim), as evidências com tipo, nota e página (a página abre a fonte) e o subgrafo da resposta mais recente. Desligada, a tela fica igual à da F8.9. Medida: E2E em `e2e/tests/interface/visao-dev.spec.ts`, escritos antes do código e rodados contra a API falsa (roteiros "rastro" e "quem é"), todos verdes, inclusive em 375 px sem rolagem horizontal; a suíte `interface` inteira continua verde
  - depende: F8.9
  - nota (pedido): pedido do dono (27/11): "pra essa tela mais bonita implementa uma visão dev que dê para ligar e desligar e aí você … regrava o vídeo usando ela nessa versão dev que vai mostrar tudo que esse primeiro vídeo já tem porém com um design bem mais polido". O vídeo da F10.3 é regravado com ela (errata 3 de `eval/f103-roteiro-video.md`)
  - resultado (27/11): **aceite cumprido.** `visao-dev.spec.ts` deu 13/14 na 1ª execução. A falha era do código: o passo "Resposta pronta" repetia "Rota: …", e o texto da rota aparecia duas vezes. O rótulo virou "Ferramentas: …", sem mudar o teste. Na 2ª execução, a suíte `interface` inteira deu 236/236 em 1,3 min, com os 14 da visão dev e a aba Grafo depois de o desenho do subgrafo virar o componente `app-desenho-grafo`, que ela e os Bastidores agora compartilham. Conferido também na pilha real, fora da medida: com a G03 no automático, os Bastidores se encheram ao vivo, o roteador escolheu `consultar_grafo` e a consulta Cypher ficou à vista com "1 linha · 4,4 s". A resposta foi "398 … 698 … 1.096 [p. 368]", em 14,6 s, com 10 evidências na aba. A aba Grafo dizia "Nenhuma entidade nesta resposta", o que está certo para essa pergunta

## F9 · Avaliação final e bake-offs
> objetivo: Fechar a escada A0–A6 e escolher os modelos com números, não com impressões.
> capítulos: 8
> modelos: Qwen3.6-35B-A3B × gpt-oss-20b × Gemma 4 26B-A4B · Qwen3-Embedding 0.6B × 4B × EmbeddingGemma 2
> entrega: tabela de ablações, bake-offs e v1 congelada
> esforço: M
> histórico: notas, resultados e rodadas de cada tarefa em `docs/ETAPAS-historico.md`

- [x] **F9.1** Rodar A4, A5 e A6
  - aceite: `eval/resultados/v1-ablacao.md` com a escada completa
  - depende: F7.5, F3.5, F5.8
- [x] **F9.2** Bake-off do LLM principal: qualidade × latência × VRAM
  - aceite: ADR com a escolha final por papel
  - depende: F9.1
- [x] **F9.3** Bake-off de embeddings (reindexação completa por candidato)
  - aceite: ADR com recall de contexto e page recall@k de cada candidato
  - depende: F9.1
- [x] **F9.4** Corrigir as falhas recorrentes: novos *few-shots*, templates e limites (ciclo do cap. 8)
  - aceite: falhas das categorias mais fracas reduzidas à metade
  - depende: F9.2
  - nota: aceite cumprido só na terceira rodada; as duas primeiras ficam contadas
- [x] **F9.5** Congelar a v1: metas da §1.3 atingidas ou desvios justificados em ADR
  - aceite: `eval/resultados/v1.md` e tag `v1.0.0` no git
  - depende: F9.4, F8.8
  - nota: desvios justificados no ADR-082: RNF-2 (latência), RNF-6 (92% nas 60) e RNF-8 (RAM)

## F10 · Portfólio e acabamento
> objetivo: Deixar o projeto apresentável e reproduzível por quem nunca o viu.
> capítulos: —
> modelos: —
> entrega: README com números, scripts de subida, demonstração gravada
> esforço: P

- [x] **F10.1** README com arquitetura, tabela de ablações e GIF de demonstração
  - aceite: alguém de fora sobe o projeto seguindo só o README
  - nota: trechos curtos do documento podem ser publicados com a fonte citada, sem autorização prévia da RI (decisão do dono, revisão de 13/11/2026 do ADR-009)
  - depende: F9.5
  - nota (18/11/2026): o dono vai viajar de 19 a 23/11 e deixou o PC ligado com acesso remoto. À pergunta "Você autoriza agora as etapas F10.2 a F10.4, uma após a outra, enquanto viaja?", respondeu "Sim, pode seguir"; em seguida esclareceu que ainda desliga o PC em 18/11 e que a autorização **só passa a valer quando ele avisar que está saindo de viagem** ("depois eu vou te avisar que estou saindo de viagem e aí sim você pode seguir tudo"). **Aviso dado em 19/11/2026:** "pronto, agora eu vou deixar meu pc ligado e depois ir viajar, pode fazer até o final". A partir desse aviso, vale como o "vai" de cada uma dessas etapas, **só depois do aceite cumprido da anterior** (F10.1 → F10.2 → F10.3 → F10.4); uma etapa que não cumprir o aceite para a sequência até o dono decidir. Não autoriza publicar nada fora do repositório (o vídeo da F10.3 é publicado pelo dono, na conta dele)
  - andamento (24/11/2026): rodadas p2 e p3 do teste "de fora" falharam (erratas em `eval/f101-medida-readme.md`); a p4 roda num clone limpo desde 07:44, na indexação completa (tabelas-gerar em 46,4 min; extrair desde 08:47)
  - resultado (25/11/2026): **aceite cumprido na rodada p4**: `GET http://127.0.0.1:4200/` 200 e a T01 terminou em `fim`, com 2 citações (p. 6 e p. 145) e "União Federal, que detém 50,0%", conferido por mim; os 4 itens da regra cumpridos (README, rodada completa, rodadas contadas, GIF de 0,66 MB). Uma pausa a pedido do dono, três quedas de luz e um desligamento do PC, todos retomados pelo caminho do README (regra da errata 2), ~13 h 40 de trabalho efetivo. Defeito achado: caches da indexação sem escrita atômica, a consertar antes da F10.2. ADR-083
- [x] **F10.2** Scripts `infra/up.ps1` (sobe tudo) e `indexer run-all` (indexação completa)
  - aceite: máquina limpa → assistente respondendo com dois comandos (fora o download dos modelos)
  - depende: F9.5
  - resultado (27/11/2026): **aceite cumprido na rodada r3** (medida em `eval/f102-medida-subida.md`, fixada antes do código). Num clone limpo, `.\infra\instalar.ps1` e `.\infra\up.ps1` bastaram: o segundo indexou tudo e terminou sozinho com a API e a interface no ar. `GET /` 200; a T01 terminou em `fim` com 2 citações (p. 6 e p. 145) e "União Federal, que detém 50,0%", conferido por mim. ~11 h 35 de `up.ps1`, com uma pausa a pedido do dono e uma repetição do comando 2. Rodadas: r1 invalidada por erro meu de operação (`*>&1` no PowerShell 5.1); r2 falhou em `resolver-planejar` por um defeito latente (metade solta de par UTF-16 vinda do LLM derrubava a gravação do cache), consertado na errata 1 junto com o `up.ps1 -Parar`. README com o atalho. ADR-084
- [x] **F10.3** Vídeo de até 3 minutos mostrando rota, Cypher e citações
  - aceite: publicado e linkado no README
  - depende: F10.1, F8.11
  - andamento (27/11/2026): vídeo pronto na gravação g3, com 1 min 7 s e as 6 checagens do roteiro (`eval/f103-roteiro-video.md`, fixado antes) conferidas por mim. O arquivo está em `data/video/graphrag-local.webm`, fora do git. Antes dela, duas gravações foram contadas como falhas. A g1 falhou pela resposta errada da G03 no modo forçado Cypher e por defeitos do montador: o cartão final estava cortado e as esperas de leitura eram encurtadas. A g2 falhou pela mesma resposta errada. Errata 1: esperas de leitura e cartão do montador; Cypher com quebra de linha no Rastro. Errata 2: a G03 passou para o modo automático, onde o roteador escolhe o grafo. O defeito do modo forçado ficou registrado como dívida da v1. README com o lugar do link. **Regravado a pedido do dono (errata 3)**, no `/assistente` com a visão dev da F8.11. A g4 cumpriu as 6 checagens (68,3 s), mas o subgrafo saiu pequeno nos Bastidores. A errata 4 fez a caixa ocupar a altura do painel. A **g5** cumpriu as 6 checagens (68,5 s; T01 União 50,0% [p. 6], G03 398 + 698 = 1.096 [p. 368] com `consultar_grafo` e o Cypher à vista, E07 Broto com subgrafo de 17 entidades e 51 ligações) e é o vídeo a publicar: `data/video/graphrag-local.webm`, com cópia em `graphrag-local-g5.webm`. **Falta o dono publicar o vídeo e pôr o link**
  - nota (decisão do dono, 27/11/2026): "assim que o vídeo do tweenkit terminar e eu tiver gostado dele pode fechar a f10.3". O aceite escrito pede o vídeo "publicado e linkado no README", e publicar é com o dono. Quando ele disser que gostou do vídeo didático da arquitetura (Tweenkit, `data/video/arquitetura/`), a F10.3 vira [x] por decisão dele. O fechamento fica registrado como tal, e o link no README (comentário `LINK-DO-VIDEO`) continua pendente até ele publicar. A F10.5 ficou para outro dia, porque o dono vai desligar o PC
  - resultado (28/11/2026): **fechada por decisão do dono**, como registrado na nota acima. Ele aprovou o vídeo didático da arquitetura ("o vídeo ficou ótimo"), pedindo só o link do GitHub numa marca d'água discreta. A marca foi posta: `github.com/Rafaalex21` no centro do rodapé, em cinza monoespaçado, e o vídeo foi reencodado sem mudar a duração (6 min 50 s) nem o áudio. O arquivo é `data/video/arquitetura/arquitetura_graphrag.mp4`, e a versão sem marca ficou guardada ao lado. O critério escrito pede o vídeo "publicado e linkado no README". O dono fechou a etapa antes disso, e esse desvio fica registrado aqui. O link no README (comentário `LINK-DO-VIDEO`) continua pendente até ele publicar a demonstração (g5) e o vídeo da arquitetura. **Depois (28/11), a pedido do dono:** os dois vídeos entraram no repositório, em `docs/video/`. A demonstração é a g5, `demonstracao-rotas-cypher.webm`, 5,9 MB e idêntica byte a byte. A arquitetura, `arquitetura.mp4`, foi comprimida de 139 MB para 38,6 MB, em 1080p (H.264 CRF 22 e AAC 128k), com SSIM 0,996 contra o original e quadros de texto miúdo conferidos lado a lado. O README agora linka os dois arquivos. Eles ficam públicos quando o dono fizer o push
- [x] **F10.4** Bateria final de precisão: 150 perguntas novas sobre páginas sorteadas, medidas no A3 (busca vetorial) e no A6 (agente completo), com intervalo de confiança
  - nota (30/11/2026): numerada F10.5 até 30/11/2026, quando o artigo (antes F10.4) passou para o fim da F11. Os arquivos (`eval/f105-*`, `indexer.f105`, `golden_f105.csv`), o ADR-085 e os relatórios mantêm o nome antigo
  - aceite: `eval/golden_f105.csv` congelado (commit com sha256) antes de qualquer execução; `eval/resultados/f105-bateria.md` gerado por comando; números no README, quaisquer que sejam
  - nota (24/11/2026): pedida pelo dono para fechar a F10 com uma medida maior que as 24 do grupo novo e servir de base a um post no LinkedIn (o post é publicado por ele). Medida em `eval/f105-medida-bateria.md`, fixada antes de escrever as perguntas. Roda depois da F10.2 e da gravação do vídeo (mesma GPU)
  - andamento (24/11/2026): 150 perguntas congeladas em cfd7197 (38 numéricas, 38 factuais, 25 de agregação, 25 temáticas, 12 multi-hop e 12 fora do escopo; sha256 `6efb5316…5019c`), validadas contra o texto do PDF; 74 páginas puladas pela regra, com motivo. Falta rodar o A3 e o A6 (~4 h cada) e gerar o relatório
  - concluída (30/11/2026): aceite cumprido. O golden foi congelado em cfd7197 antes de qualquer execução, os relatórios são gerados por `indexer.f105 relatorio` sem LLM, e os números estão no README. Foram duas rodadas, cada uma com a sua versão. **r1** (`v1.0.0`, 28–29/11): A3 0,49 (IC 0,42–0,56) e A6 0,63 (0,56–0,69), com 2 erros do sistema no A3 (HTTP 500 do reranker, B106 e B120; refeitas a pedido do dono, deram o mesmo erro) e 18 linhas de 500 engolidas no A6. Com a decisão do dono, o reranker foi consertado (ADR-085, tag `v1.0.1`: 4 slots de 4.096 tokens sem KV unificado e rerank em metades num erro). **r2** (`v1.0.1`, 29–30/11, com uma pausa a pedido do dono): A3 0,51 (0,43–0,58) e A6 0,62 (0,56–0,68), sem erro do sistema e sem 500 do rerank; ganho pareado do A6 +0,11 (0,02–0,20). As duas rodadas empatam pela regra de 0,05, menos o acerto numérico do A6 (0,78 → 0,71, 3 de 49). Entre as rodadas, 9 perguntas mudaram de nota no A3 e 20 no A6, o que mede a variação entre execuções. A r1 fica publicada como foi medida, e a referência é a r2. Registro em `eval/f105-medida-bateria.md`; relatórios em `eval/resultados/f105-bateria.md` e `f105r2-bateria.md`
  - depende: F9.5

## F11 · Melhoria da correção do agente
> objetivo: Subir a correção do agente em perguntas nunca vistas, atacando as falhas que a bateria de 150 mostrou, e medir num conjunto novo e cego.
> capítulos: 5, 8
> modelos: Qwen3.6-35B-A3B · Gemma 4 26B-A4B (juiz)
> entrega: v1.1 medida contra a v1.0.1 em 100 perguntas novas, e o artigo técnico com os números finais
> esforço: M

- [x] **F11.1** Medida da fase escrita e commitada antes de qualquer código
  - aceite: `eval/f11-medida-melhoria.md` commitado antes das tarefas F11.2 a F11.8
  - nota (30/11/2026): aberta por decisão do dono ("abre a f11, vamos tentar melhorar o resultado antes de entregar"). O diagnóstico da r2 está na medida: das 34 erradas, 20 são "não encontrei", e em 15 delas a página certa estava nas evidências, mas o redator só lia os primeiros 1.500 caracteres de cada uma
- [x] **F11.2** Conjunto de teste cego `eval/golden_f11.csv`: 100 perguntas novas em páginas sorteadas (semente 11), fora de todo gabarito anterior
  - aceite: congelado num commit com o sha256 antes do primeiro conserto; validador sem erros; amostra de 20 enviada ao dono; nenhuma pergunta rodada no sistema antes da medida final
  - depende: F11.1
  - nota (30/11/2026): estado do conjunto:
    - 100 escritas e validadas (`erros: []`, 100 páginas distintas, 89 pulos com motivo), no commit `bed438a`.
    - Amostra de 20 em `eval/f11-amostra-revisao.md`, aprovada pelo dono sem correções.
    - Congelado com o sha256 `c758ba2f…5777` (conteúdo do git, LF), registrado na medida.
- [x] **F11.3** Evidência inteira para o redator: ele vê o trecho que responde, não só o começo de cada Pai
  - aceite: nas 15 da r2 com a página certa na evidência, o trecho do gabarito chega ao redator em ≥ 13 (era 2), e ≥ 9 delas passam a ter nota > 0
  - depende: F11.2
  - **fechamento (01/12/2026, decisão do dono):** fechada pela regra das rodadas, com o aceite **não cumprido**.
    - O juiz passou (11/15); o critério mecânico ficou em 12/15, abaixo da meta de 13. O teto deste conserto era conhecido antes de rodar.
    - O conserto fica no candidato porque não piorou nada: a correção nas 150 foi de 0,62 para 0,713 na f11d3.
    - Não é aceite pós-hoc: a regra de "sai ou fica se não piorar nada" foi escrita antes das rodadas.
  - nota (30/11/2026): `api/src/agente/janela.ts`, usado pelo redator e pelo crítico. O limite é igual para todas as evidências, 40.000 caracteres no total, e de cada evidência longa vai o trecho com mais palavras da pergunta, não o começo.
    - **Rodada 2 (f11d2):** juiz **11/15** com nota > 0 (era 0), **cumprido**. Mecânico **12/15**, **não cumprido**.
    - **Rodada 1 (f11d1, só o redator):** 11/15 e 8/15.
    - O teto de 11 foi sabido antes de rodar: a B066 e a B069 são falha de busca de tabela, e a B122 é limite da régua. A rodada 1 teve 11 e a rodada 2 teve 12 porque a busca extra do crítico trouxe a tabela da B082.
    - **Latência:** p50 de 45 s para 29 s nas 15, porque o crítico fecha na 1ª rodada.
    - **Sem aceite pós-hoc.** A f11d3, nas 150, confere se o conserto não piora nada. Detalhes em `eval/f11-medida-melhoria.md`.
- [x] **F11.4** Busca por nome próprio (pessoas, órgãos, comitês)
  - aceite: nas 5 falhas de busca da r2 (B002, B030, B035, B075, B117), a página do gabarito entra nas evidências em ≥ 4 (era 0)
  - depende: F11.2
  - nota (30/11–01/12/2026): o índice de texto `table_ft` (Neo4j, analisador `brazilian`) acha a tabela pelo nome próprio da pergunta.
    - **Cumprido na rodada 1 (f11d4):** a página do gabarito entrou nas evidências em **5/5**. O juiz deu nota > 0 em 2/5.
    - Rodadas 2 e 3 (f11d4b e f11d4c) trazem as tabelas irmãs da mesma página, porque o currículo fica partido em várias tabelas. Na f11d4b, o trecho do gabarito chegou ao redator em 4/5, com o juiz igual. A f11d4c juntou tudo numa evidência só e deu o mesmo resultado (4/5; juiz igual): o redator não liga o nome às linhas das tabelas irmãs. Esse é um limite que fica registrado.
- [x] **F11.5** Crítico parte por parte: pergunta com várias partes só sai com cada parte respondida ou declarada ausente
  - aceite: das 46 parciais da r2, ≥ 15 viram 1,0, e no máximo 5 das 70 certas caem
  - depende: F11.3
  - **fechamento (01/12/2026, decisão do dono):** fechada pela regra das 3 rodadas, com o aceite **não cumprido**.
    - Nas três rodadas, as parciais subiram (13, 25 e 27), mas caíram mais certas que o limite de 5 (6, 8 e 9).
    - A revisão fica no candidato pela condição de "não piorar nada" registrada antes da rodada 3: correção de 0,787 e nenhuma categoria pior que a f11d5.
  - nota (01/12/2026): o diagnóstico mostrou que o defeito está no **redator**, não no crítico. A maioria das parciais omite um detalhe que está nas evidências. O conserto foi para o redator e o aceite ficou o mesmo.
    - **Rodada 1 (f11d5):** regra 5 nova e `MAX_TOKENS` 1.000. 13/46 viram 1,0 e 6/70 caem: **não cumprido**. A correção nas 150 ficou em 0,737 (f11d3: 0,713), e o multi-hop caiu de 0,71 para 0,42.
    - **Rodada 2 (f11d5b):** revisão de completude (2ª passada do redator) e `MAX_TOKENS` 1.500. 25/46 viram 1,0, mas 8/70 caem: **não cumprido**. A correção nas 150 foi a 0,767 e o multi-hop voltou a 0,63. p50 de 37,6 s.
    - **Rodada 3 (f11d5c), a última:** a revisão não troca valor, não nega o que a evidência diz e confere o que não existe. O código já inclui as contas da F11.6. 27/46 viram 1,0, mas 9/70 caem: **não cumprido**. A correção nas 150 ficou em 0,787, e o p50 em 42,3 s.
    - **Decisão pela regra registrada antes de rodar:** a revisão sai, ou fica se a correção for ≥ 0,737 e nenhuma categoria cair mais de 0,05 contra a f11d5. As duas condições valem, e **a revisão fica no candidato**.
    - O aceite da tarefa não foi cumprido nas 3 rodadas e fica assim, sem aceite pós-hoc. O conserto entra na F11.8 pela regra das 3 rodadas.
    - Duas das quedas para 0 (B059 e B106) vêm das contas da F11.6, não da revisão.
    - O dono decidiu fechar como `[x]` com o aceite não cumprido escrito (01/12, ~16:00).
- [x] **F11.6** Contas e contagens por código: o modelo lista itens e valores com a evidência, e o código conta e soma
  - aceite: correção da agregação nas 25 da bateria de 150 de 0,36 para ≥ 0,55
  - depende: F11.3
  - nota (01/12/2026): o número do aceite já foi passado **sem este conserto**. Com a janela da F11.3, a agregação foi a 0,56 na f11d3 e a 0,68 na f11d5. Isso **não fecha a tarefa**, porque o aceite é do conserto por código, que não foi feito. **Decisão do dono:** fazer o conserto ("vamos tentar o fix pra ver se muda algo").
    - **Conserto:** `api/src/agente/contas.ts` (`2626483`). O modelo só extrai os itens com o `E#`; o código conta, soma e subtrai; o redator recebe um bloco `<contas>`. Antes de rodar, ficou registrada uma comparação contra a f11d5b, que isola o conserto.
    - **Rodada 1 (f11d6), cumprido:** agregação **0,76** (era 0,36 na r2; 0,64 na f11d5b). Correção nas 150: **0,793** (f11d5b 0,767). **4 das 6** de conta com 1,0. As três condições da comparação valem, e as contas ficam no candidato.
    - **Defeitos registrados:**
      - B106: a extração somou dois números do mesmo curso e a resposta afirma um total falso; o juiz não pegou.
      - B111: a contagem juntou linhas de outros administradores, que é o defeito das tabelas irmãs.
      - B109: a extração listou 6 das 8 práticas.
    - **Latência:** p50 de 40,8 s (f11d5b 37,6).
- [x] **F11.7** Recusa indevida: normas e órgãos externos descritos no formulário deixam de ser "fora do escopo"
  - aceite: B029, B055, B077 e B084 respondidas, e as 17 fora do escopo dos conjuntos vistos recusadas em ≥ 16
  - depende: F11.2
  - nota (30/11/2026): regra nova no roteador (`7e2daf6`), que manda chamar a ferramenta para lei, norma, órgão regulador, política monetária e programa de governo descritos no documento.
    - **f11d7:** **4/4 respondidas** (juiz: B029, B077 e B084 com 1,0; B055 com 0,5) e **17/17 fora do escopo recusadas**. **Cumprido.**
    - Nas 150 (f11d5), o fora do escopo seguiu em 1,00.
- [x] **F11.8** Medida final no conjunto cego: A6 v1.1 × A6 v1.0.1 (e o A3) nas 100, mais o A6 v1.1 nas 60 e nas 24
  - aceite: ganho de correção ≥ +0,05 com o IC pareado inteiro acima de zero; fora do escopo ≥ 7 de 8; nas 60 e nas 24, no máximo 0,05 abaixo da v1; latência p50 ≤ 1,5 × a da v1.0.1; relatório `eval/resultados/f11-melhoria.md` gerado por comando
  - depende: F11.3, F11.4, F11.5, F11.6, F11.7
  - preparação (01/12/2026): as dependências estão fechadas.
    - Pronto para rodar: o relatório `indexer.f11 relatorio`, testado com notas sintéticas, e o script `infra/rodar-f11.ps1`, que roda as 5 execuções em sequência e confere antes o sha256 do conjunto congelado e o worktree da tag.
    - Como cada execução roda está registrado em `eval/f11-medida-melhoria.md`, seção "F11.8: preparação". Juiz só na correção.
    - Tempo estimado: ~5 h 15.
    - **Risco registrado antes de rodar:** a latência. Nas 150, a p50 foi a 1,67 × a da v1.0.1, e o limite é 1,5 ×.
    - Roda com o "vai" do dono.
  - resultado (01/12/2026, 20:19): **aceite NÃO CUMPRIDO**, só pela latência, que era o risco registrado. Relatório em `eval/resultados/f11-melhoria.md`.
    - Correção no teste: **v1.1 0,82 × v1.0.1 0,67**, ganho pareado **+0,155 (IC 0,085 a 0,230)** ✔. Por pergunta, 30 sobem e 6 caem.
    - Fora do escopo 8/8 ✔. As 60: 0,925 ✔. As 24: 0,833 ✔.
    - **Latência: p50 38,0 s × 24,2 s = 1,57 ×**, e o limite é 1,5 × ✘.
    - 6 execuções contadas. A 1ª da base foi inválida: o worktree estava sem `.env` e não gerou nenhuma resposta.
    - Pela regra, a F11 fica `[~]` e o resultado é publicado como está. A F11.9 não roda, e o próximo passo é do dono.
  - decisão do dono (01/12/2026, ~21:00): "tudo bem a latência maior se a precisão aumentou".
    - É decisão nova, não aceite: o critério de latência segue não cumprido.
    - A tarefa fecha `[x]` por essa decisão, como a F11.3 e a F11.5 fecharam pela regra das rodadas.
- [x] **F11.9** Congelar a v1.1: tag `v1.1.0`, README com os números, ADR
  - aceite: aceite da F11.8 cumprido; números no README, quaisquer que sejam
  - nota (30/11/2026, pergunta do dono): conferir o vídeo didático da arquitetura (`data/video/arquitetura/narracao_completa.txt`) contra o que a v1.1 mudar. Ele narra "doze ferramentas", "no máximo duas rodadas" e os números da escada da v1 (A6 0,87). O que ficar desatualizado é regravado, ou o vídeo ganha um aviso de que mostra a v1.0
  - depende: F11.8
  - situação (01/12/2026, noite): **não roda.** O aceite da F11.8 não foi cumprido, e pela regra fixada antes a `v1.0.1` continua congelada; sem tag `v1.1.0` (ADR-086).
    - Feito o que não depende da tag:
      - ADR-086 com o resultado;
      - os números da F11 nos dois READMEs, publicados como estão;
      - a conferência do vídeo: o catálogo segue com 12 ferramentas, `MAX_RODADAS` segue 2 e os números narrados são os da v1, então nada a regravar enquanto a `v1.0.1` for a versão.
    - Verificação do `main` (candidato): `npx playwright test --project=interface` **236/236**; `npm run smoke` contra a API recompilada no `main` **1/1** (34,5 s).
    - **Fechada às ~21:00**, depois da decisão do dono de aceitar o custo de latência. A condição "aceite da F11.8 cumprido" foi trocada pela decisão dele, e a troca fica registrada aqui e no ADR-086.
    - O que foi feito:
      - a tag `v1.1.0`, local, no commit que registra a decisão (o push é com o dono);
      - os READMEs dizem que a versão é a `v1.1.0`;
      - o vídeo ganhou no README o aviso de que mostra a v1.0 (não foi regravado).
    - **Vídeo atualizado (02/12/2026), a pedido do dono:** uma cena nova, a S32b, entre o salto do A6 e o fecho, mostra as contas, a revisão e o resultado no conjunto cego.
      - Só essa fala foi gerada de novo: ElevenLabs, mesma voz e mesmo modelo, 352 créditos. As outras 33 não mudaram.
      - O vídeo passou de 6 min 50 s para 7 min 13 s, e o fecho diz `v1.1.0`.
      - A marca `github.com/Rafaalex21` foi aplicada como antes. O aviso de "mostra a v1.0" saiu do README.
- [x] **F11.10** Artigo técnico: "GraphRAG 100% local numa GPU de 16 GB", com os números medidos
  - aceite: rascunho revisado
  - **fechada (02/12/2026):** o dono respondeu "revisado e aprovado". As notas de revisão do fim do artigo foram tiradas, e o cabeçalho passou a dizer que o texto foi aprovado.
  - nota (30/11/2026): era a F10.4; passou para o fim da F11 por decisão do dono, para sair com os números finais
  - revisão (01/12/2026, noite): o artigo inteiro foi relido. Entraram uma frase da F11 na introdução e a lição da latência em "O que eu faria diferente". O aceite ("rascunho revisado") é a revisão do dono e continua em aberto.
  - andamento (01/12/2026, noite): seção nova "Uma última volta: a F11, com conjunto cego", com os números da F11.8 publicados como estão (aceite não cumprido pela latência; `v1.0.1` segue congelada), mais a linha em "Onde não chegou" e o comando de reprodução. Falta a revisão do dono.
  - andamento (30/11/2026): rascunho completo em `docs/artigo-graphrag-local.md`, com a F10.1 a F10.3 e as duas rodadas da bateria de 150 (r1 × r2, o bug do reranker e a variação entre execuções). Falta a F11 e a revisão do dono, que é o aceite
  - depende: F11.8

## Matriz de modelos

| Papel | Modelo padrão | Quantização | Onde roda | Alternativas |
|---|---|---|---|---|
| Parsing de PDF | Docling (Heron + TableFormer) | — | CPU | Granite-Docling-258M |
| Embeddings | Qwen3-Embedding-0.6B | Q8_0 | GPU no lote · CPU na consulta | Qwen3-Embedding-4B · EmbeddingGemma 2 |
| Reranker | Qwen3-Reranker-0.6B | Q8_0 | GPU | bge-reranker-v2-m3 · Qwen3-Reranker-4B |
| Extração | Qwen3.6-35B-A3B | UD-Q4_K_XL | GPU + RAM | Gemma 4 26B-A4B QAT · gpt-oss-20b |
| Agente e redator | Qwen3.6-35B-A3B | UD-Q4_K_XL | GPU + RAM | gpt-oss-20b · Gemma 4 12B |
| Text2Cypher | LLM do agente + *few-shot* | — | — | neo4j Text2Cypher Gemma 3 4B |
| Juiz | Gemma 4 26B-A4B | QAT Q4_0 | GPU | Qwen3.6 com raciocínio |
