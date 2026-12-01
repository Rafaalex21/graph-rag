# F11: subir a correção do agente (medida fixada ANTES de mexer no código)

Decisão do dono, 30/11/2026, depois da bateria de 150 (F10.4, antes numerada F10.5): "não vou deixar o cansaço quebrar o resultado que poderia ser melhor, abre a f11, vamos tentar melhorar o resultado antes de entregar". O artigo técnico passa para o fim desta fase.

## Ponto de partida (r2 da bateria, `v1.0.1`, A6 nas 150)

- Correção 0,62 (IC 0,56–0,68): 70 respostas certas, 46 parciais e 34 erradas.
- As 34 erradas, lidas uma a uma:
  - **20 "não encontrei".** Em 15 delas, a página do gabarito **estava** nas evidências do agente. Só 5 (B002, B030, B035, B075, B117) são falha de busca, e 4 dessas perguntam por pessoas.
  - **4 recusas indevidas** (B029, B055, B077, B084), todas sobre normas ou órgãos externos que o formulário descreve.
  - **10 respostas erradas com segurança:** contagem (B109, B135), número de outra tabela ou outro total (B092, B131), conta não feita ou errada (B119, B081) e 4 temáticas que não trazem o que o gabarito pede (B008, B036, B062, B093).
- Achado do diagnóstico, antes de qualquer código: o redator recebe até 16 evidências com um teto de 24.000 caracteres. Com 16 evidências, **cada uma é cortada em 1.500 caracteres** (`api/src/agente/redator.ts`, `selecionar`), e um Pai tem uns 5.000. Nas 15 com a página certa, o trecho do gabarito (`evidencia`) aparece no texto que o redator leu em **2**. A conferência é mecânica: as primeiras 40 letras de cada parte da evidência, sem diferença de caixa e espaço. É o mesmo tipo de defeito da F9.4 (evidência cortada antes de o modelo ler), agora no redator.

## Os conjuntos

- **Desenvolvimento (pode ser lido à vontade):** `golden.csv` (60), `golden_novas.csv` (24) e `golden_f105.csv` (150), com as execuções já feitas. Os consertos são guiados por eles. Daqui em diante os três são **conjuntos vistos**: números neles passam a ser otimistas e não valem como aceite final.
- **Teste (cego): `eval/golden_f11.csv`, 100 perguntas novas.** Não cabem 150: das 334 páginas do universo da F10.4 sobram 184 fora de todo gabarito, e 74 delas são currículos de administradores, que só servem para perguntas factuais e multi-hop. Cotas, na proporção das 60:

| Categoria | Perguntas |
|---|---:|
| factual_textual | 25 |
| numerica | 25 |
| agregacao_filtro | 17 |
| tematica_global | 17 |
| multi_hop | 8 |
| fora_do_escopo | 8 |
| **total** | **100** |

- **Regras: as mesmas da F10.4** (`eval/f105-medida-bateria.md`, seções "Sorteio das páginas" e "Regras de escrita"), com três mudanças:
  - semente **11**;
  - universo = as candidatas da F10.4 menos as páginas de gabarito de todos os conjuntos, **incluindo** `golden_f105.csv`;
  - as 74 páginas puladas na F10.4 continuam no universo, porque podem servir a outra categoria.
- **O conjunto de teste é escrito e congelado (commit com o sha256) antes do primeiro conserto.** Uma amostra de 20 perguntas, sorteada com a semente 11, vai ao dono para revisão. O que ele corrigir antes do congelamento entra. O que vier depois vira errata, e o relatório mostra os dois números.
- **Nada do conjunto de teste roda no sistema antes da medida final, e nenhuma resposta dele é lida antes do relatório.**

## Os consertos candidatos (desenvolvimento)

Cada um vira uma tarefa no ETAPAS, com um aceite de desenvolvimento medido nos conjuntos vistos. Esses aceites guiam o trabalho, mas não são o aceite da fase. Um conserto que não cumprir o seu depois de 3 rodadas sai do candidato, ou fica, se não piorar nada, e a decisão é registrada.

1. **Evidência inteira para o redator.** O redator passa a ver o trecho da evidência que responde à pergunta, não só o começo de cada Pai.
   - Aceite de desenvolvimento (mecânico): nas 15 da r2 com a página certa na evidência, o trecho do gabarito chega ao redator em **≥ 13** (era 2).
   - Aceite de desenvolvimento (com o juiz): **≥ 9** dessas 15 passam a ter nota > 0.
2. **Busca por nome próprio.** Nomes de pessoas, órgãos e comitês acham as páginas certas, por exemplo com o índice de texto exato ou com a seção do formulário.
   - Aceite de desenvolvimento: nas 5 falhas de busca (B002, B030, B035, B075, B117), a página do gabarito entra nas evidências em **≥ 4** (era 0).
3. **Crítico parte por parte.** Uma pergunta com várias partes só sai quando cada parte tem resposta ou foi declarada ausente.
   - Aceite de desenvolvimento: das 46 parciais da r2, **≥ 15** viram 1,0, e no máximo 5 das 70 certas caem. Para comparar: entre a r1 e a r2, sem mudar nada, 20 das 150 mudaram de nota.
4. **Contas e contagens por código.** O modelo lista os itens ou os valores com a evidência de cada um, e um código conta, soma ou subtrai.
   - Aceite de desenvolvimento: correção da agregação nas 25 da F10.4 de 0,36 para **≥ 0,55**.
5. **Recusa indevida.** Normas, órgãos e índices externos que o formulário descreve deixam de ser tratados como fora do escopo.
   - Aceite de desenvolvimento: B029, B055, B077 e B084 respondidas, não recusadas, e as 17 fora do escopo dos conjuntos vistos (12 da F10.4 e 5 das 60) recusadas em **≥ 16**.

O índice não muda, se der. Um conserto que pedir reindexação é registrado antes, com o custo (~10 a 14 h).

## Rodadas de desenvolvimento

- O A6 com o código candidato, nos conjuntos vistos, com nome `f11dN-…` (N = 1, 2, …).
- Uma rodada pode ser um recorte, com os ids listados antes de rodar. Conferências mecânicas (aceites 1 e 2) podem rodar sem o juiz.
- Toda rodada entra na tabela de execuções antes de rodar, e toda rodada é contada, inclusive as que falharem.

## A medida final (aceite da F11)

Roda depois de o candidato estar fechado num commit, anotado na tabela antes de rodar.

| Execução | Código | Conjunto |
|---|---|---|
| `f11-a6-base` | `v1.0.1` (a tag) | teste (100) |
| `f11-a6` | candidato `v1.1` | teste (100) |
| `f11-a3` | `v1.0.1` | teste (100), a linha de base vetorial |
| `f11-a6-60` e `f11-a6-24` | candidato `v1.1` | as 60 e as 24 |

O índice, o juiz (Gemma 4 26B-A4B) e a regra de rodada inválida (mais de 5% de erro do sistema ou do juiz) são os de sempre. Uma execução de cada.

**Aceite (todos precisam valer):**

1. **Ganho:** a correção do A6 `v1.1` menos a do A6 `v1.0.1`, no conjunto de teste, é **≥ +0,05**, com o IC de 95% por *bootstrap* pareado (10.000 reamostragens, semente 11) **inteiro acima de zero**.
2. **Fora do escopo:** no teste, o `v1.1` recusa **≥ 7 das 8**.
3. **Sem regressão nos conjuntos da v1:** a correção do `v1.1` nas 60 e nas 24 não fica mais de 0,05 abaixo da v1 (0,87 e 0,77).
4. **Latência:** a p50 do A6 `v1.1` no teste fica em **≤ 1,5 ×** a do `v1.0.1` no mesmo conjunto.

- **Meta, não aceite:** 0,75 de correção no teste.
- **Se o aceite não for cumprido:** a F11 fica `[~]`, o resultado é publicado como está, a `v1.0.1` continua sendo a versão do projeto, e o próximo passo é do dono. Não há aceite pós-hoc.
- **Relatório:** `eval/resultados/f11-melhoria.md`, gerado por comando (`indexer.f11 relatorio`), sem LLM. Traz o geral, as categorias, as diferenças pareadas, a latência e as perguntas com erro.

## Escrita do conjunto de teste (F11.2, 30/11/2026)

- `eval/golden_f11.csv` tem 100 linhas, nas cotas da tabela acima. Cada pergunta sorteada traz em `observacao` o número da atribuição (`sorteio n=N`) em `eval/f11-sorteio.json`. As 8 fora do escopo foram escritas sem sorteio.
- `eval/validar_golden.py --novas` passou com `erros: []`, e a evidência de todas as 100 foi conferida no PDF. São 100 páginas distintas, nenhuma de outro conjunto.
- Uma conferência mecânica confirma que a categoria e as páginas de cada linha batem com a sua atribuição no sorteio.
- **Pulos: 89**, todos com motivo em `f11-sorteio.json`:
  - Currículos: 29 numéricas, 16 agregações, 4 temáticas e 1 factual. A factual era o fim de um currículo sem o nome do administrador.
  - Página sem quantidade, sem conjunto ou sem tema: 27 numéricas, 9 agregações e 3 temáticas. Os casos mais comuns são fatores de risco em texto, páginas curtas e listas que atravessam páginas.
  - A reserva continua com 84 páginas: a página pulada volta para o fim da fila.
- **Regra mecânica acrescentada durante a escrita (registrada aqui).** Nas categorias que não são factual nem multi-hop, a página nova é pulada automaticamente enquanto tiver marca de currículo: "CPF/Número do Passaporte", "Graduação:" ou "Funções Exercidas". É a regra da F10.4 ("currículo só serve a factual ou multi-hop") aplicada por código, para a escolha não depender de mim.
- Rotas esperadas:

| Rota | Perguntas |
|---|---:|
| buscar_trechos | 46 |
| panorama | 17 |
| buscar_tabelas | 12 |
| entidade | 9 |
| varias | 8 |
| nenhuma | 8 |

- 24 das 100 estão no recorte.
- sha256 da versão escrita, como está no git (com LF, pelo `.gitattributes`), no commit `bed438a`:
  - `golden_f11.csv` = `c758ba2ff78610126acc628120751d3c8b50e2e644998b0711a4a1c624225777`;
  - `f11-sorteio.json` = `f9144b9bdcb594829e8fb648d97b0b462ddaa047cdde3770941ba9379ba09202`.
  - Para conferir: `git show bed438a:eval/golden_f11.csv | sha256sum`. A cópia de trabalho no Windows tem CRLF e dá outro hash.
- **Amostra para o dono** (semente 11): C006, C012, C013, C019, C024, C025, C039, C058, C060, C061, C066, C069, C072, C076, C077, C079, C081, C082, C089, C100. Está em `eval/f11-amostra-revisao.md`.
- **Congelamento (30/11/2026):** o dono revisou a amostra e respondeu "aprovado", sem nenhuma correção.
  - O conjunto fica congelado com os sha256 acima, iguais aos de `bed438a`, sem mudança desde a escrita.
  - Daqui em diante, qualquer correção vira errata, e o relatório final mostra os dois números.
  - Os consertos (F11.3 em diante) podem começar.

## F11.3: evidência inteira para o redator (pré-registro, 30/11/2026)

**Desenho (decidido numa simulação offline, antes de qualquer código e de qualquer rodada).**
- A simulação refaz o que o redator leu na r2 do A6 nas 150. Ela reconstrói o texto inteiro de cada evidência (o Pai ou a tabela cujo texto começa pelo que o redator viu) e aplica a seleção nova. A seleção atual, aplicada às evidências reconstruídas, reproduz o que a r2 gravou, sem nenhuma diferença.
- Resultado nas 15 (régua definida abaixo):

| Seleção | Trecho do gabarito chega ao redator |
|---|---:|
| a atual (16 × 1.500 caracteres, 24.000 no total) | 1 de 15 |
| corta só as maiores, 24.000 no total | 5 |
| janela pela pergunta, 24.000 | 8 |
| janela pela pergunta, 32.000 | 9 |
| **janela pela pergunta, 40.000** | **11** |
| peso maior para as 2 a 6 primeiras evidências (24.000 a 32.000) | 8 a 10 |

- Nas 55 respostas certas da r2 cujo trecho o redator via, nenhuma das variantes acima com janela deixa de mostrá-lo.
- **O conserto** (`selecionar` em `api/src/agente/redator.ts`):
  - continua com até 16 evidências;
  - o teto total vai de 24.000 para **40.000 caracteres**;
  - o limite por evidência deixa de ser cortado pela metade e passa a ser o mesmo para todas, o maior que cabe no total. As menores entram inteiras e só as maiores são cortadas;
  - uma evidência maior que o limite não é mais cortada no começo. Ela é partida em linhas, e as linhas com mais de 600 caracteres em frases. Fica a primeira linha, mais o cabeçalho da tabela, se houver. Depois entram as linhas com mais palavras da pergunta, cada uma com as vizinhas. O que sobrar de espaço é preenchido do começo. Cada salto vira `[…]`;
  - as palavras da pergunta são as de 4 letras ou mais, sem acento, comparadas pelas 6 primeiras letras, mais os números de 2 dígitos ou mais;
  - o crítico não muda nesta rodada.
- **Tokens:** nos 12 maiores casos das 150 com a janela de 40.000, as evidências dão de 8.893 a 10.426 tokens do Qwen (medidos no `/tokenize` do servidor). Com o sistema, a pergunta e os 700 de saída, isso cabe nos 16.384 tokens de cada slot (`-c 32768 -np 2`).
- **Latência:** a mediana do texto das evidências sobe de ~16.200 para ~21.500 caracteres. A F11.8 confere a p50.

**A régua mecânica, escrita antes de rodar.**
- Cada parte da coluna `evidencia` (separadas por `&&`) é lida como a lê o `validar_golden.py`: uma expressão regular, sem diferença de caixa, com espaço flexível.
- A busca é feita no texto que o redator leu (o `contexto` do `respostas.jsonl`), juntando as evidências, sem a marcação de tabela (`|` e `---`). Uma pergunta conta quando todas as partes aparecem.
- A leitura da medida (as 40 primeiras letras, com a marcação de tabela) também vai para o registro. Ela falha por construção em partes escritas como expressão regular, como `7\s?\(sete\)` na B024, e em linhas de tabela.
- Na r2, pela régua acima, o trecho chega em **1** das 15. O "2" da seção "Ponto de partida" é da leitura das 40 letras.

**Teto sabido antes de rodar.**
- Em 4 das 15, nenhuma seleção do redator alcança o trecho:
  - **B066:** a tabela da p. 357 não está em nenhuma evidência;
  - **B069:** a data 10/09/2026, na tabela da p. 301, também não está;
  - **B082:** a linha de 30/03/2023, na tabela da p. 397, também não está;
  - **B122:** o "VIII." do gabarito existe no PDF, mas a numeração romana não sobrou no texto extraído.
- As três primeiras são falha de busca de tabela: a página certa estava nas evidências, mas por outro trecho. A quarta é um limite da régua.
- O máximo alcançável é **11 de 15**, e o aceite mecânico de desenvolvimento (**≥ 13**) não pode ser cumprido por este conserto. **O aceite não muda.** Se ele falhar, vale a regra das 3 rodadas: o conserto sai, ou fica se não piorar nada, e a decisão é registrada. O diagnóstico de abertura contou "página certa nas evidências", não "trecho nas evidências". O erro foi meu, e fica registrado.
- O aceite com o juiz (**≥ 9** das 15 com nota > 0) continua alcançável.

**A rodada f11d1.**
- Recorte: B005 B024 B046 B052 B056 B066 B068 B069 B082 B083 B090 B104 B122 B123 B136.
- As 15 linhas vão para `eval/f11d1-recorte.csv`, copiadas de `golden_f105.csv` pelo `csv` do Python.
- Gerar: `npm run avaliar:ablacao -- --degrau a6 --nome f11d1-a6 --golden eval/f11d1-recorte.csv`.
- Julgar só a correção: `uv run python -m indexer.avaliar executar --degrau a6 --nome f11d1-a6 --golden ../eval/f11d1-recorte.csv --metricas correcao`.
- Mesmo índice, mesmo juiz e mesmos modelos. Uma execução.
- Antes de rodar: o `npm run typecheck`, e a seleção em TypeScript conferida contra a simulação em Python nas 150. Os textos devem ser iguais, e a diferença fica registrada se houver.

## F11.4: busca por nome próprio (pré-registro, 30/11/2026, madrugada)

O dono autorizou seguir para as próximas tarefas sem o "vai" dele nesta madrugada.

**Diagnóstico, antes de qualquer código.**
- Nas 5 falhas de busca da r2 (B002, B030, B035, B075 e B117), o trecho do gabarito está num nó **:Table**, não no texto de um Pai. A conferência foi feita no `chunks.json` e no `tabelas.json`:
  - os currículos trazem nome, CPF e cargos em tabelas;
  - a B030 depende da tabela do processo da Mendes Junior, na p. 160.
- O nome da pessoa não aparece em nenhum Pai.
- A busca de tabelas (`buscar_tabelas`) só usa o vetor das perguntas hipotéticas de cada tabela (`question_vec`). Não existe busca de texto exato nas tabelas.

**O conserto.**
- **Índice novo, sem reindexação.** O índice é `table_ft`: Lucene, analisador `brazilian`, sobre o `markdown` e a `description` de cada :Table. O Neo4j monta o índice em segundos, sobre os nós que já existem, sem LLM e sem tocar em nenhum outro índice. O `indexer.busca` cria o `table_ft` junto do `child_ft` (`criar_indice_texto`), para ele poder ser refeito.
- **Busca de tabelas.** O `buscar_tabelas` passa a somar às 3 tabelas do vetor as tabelas achadas pelos nomes próprios da pergunta:
  - **o que conta como nome:** sequências de 2 ou mais palavras com inicial maiúscula, que podem estar ligadas por de/da/do/das/dos/e. Sai o nome da companhia: "Banco do Brasil", "BB" e o final "do Banco do Brasil";
  - **a busca:** cada nome vira uma busca por frase exata no `table_ft`, e entram as 3 primeiras tabelas de cada frase;
  - **a ordem:** a 1ª de cada frase, depois a 2ª de cada, e assim por diante;
  - **o limite:** no máximo **4** tabelas a mais, sem repetir as do vetor;
  - **sem nome próprio**, nada muda. Se o índice não existir, a ferramenta segue só com o vetor e dá um aviso.
- **Teste no banco, sem LLM.** Nas 5 falhas, as 3 primeiras tabelas da frase trazem a página do gabarito em todas:
  - B002, p. 298, em 1º;
  - B030, p. 160, em 1º;
  - B035, p. 271, em 3º, pela frase "Diretor de Gestão de Riscos";
  - B075, p. 237, em 2º;
  - B117, p. 249, em 1º.
- **De passagem:** a mesma busca acha a p. 283 e a p. 301 da B069, que a F11.3 não alcançava.

**A rodada f11d4.**
- Código: o candidato atual (`d562d2d`) mais este conserto. Recorte: B002 B030 B035 B075 B117, em `eval/f11d4-recorte.csv`, copiado de `golden_f105.csv` pelo `csv` do Python.
- Gerar: `npm run avaliar:ablacao -- --degrau a6 --nome f11d4-a6 --golden eval/f11d4-recorte.csv`.
- Julgar só a correção, para registro: `indexer.avaliar executar --degrau a6 --nome f11d4-a6 --golden ../eval/f11d4-recorte.csv --metricas correcao`.
- **Aceite de desenvolvimento, o mesmo da seção de consertos:** a página do gabarito entra nas evidências em **≥ 4 das 5** (era 0). A conferência é mecânica: alguma evidência do `contexto` (o que o redator leu) tem a página do gabarito no rótulo de páginas.
- A nota do juiz é registrada, mas não é aceite desta tarefa.
- Roda depois do juiz da f11d3, porque o agente e o juiz não cabem juntos na GPU.

## F11.7: recusa indevida (pré-registro, 01/12/2026, madrugada)

**Diagnóstico, antes de qualquer código.**
- Na r2, as 4 recusas indevidas vieram de dois lugares:
  - **B029 e B077:** o crítico disse `ausente`. Ele lia as evidências cortadas, e na f11d3 (só com a janela da F11.3) as duas já são respondidas;
  - **B055 e B084:** o roteador mandou para a rota `nenhuma` (`sem_consulta`), sem consultar nada.
- Na f11d3, a B055 foi às ferramentas e foi respondida (o roteador varia entre execuções). A B084 (Selic e Copom) continua `sem_consulta`.
- O prompt do roteador manda não chamar ferramenta para "conhecimento geral sem relação com" a companhia. Normas, reguladores e política monetária caem nessa regra, embora o formulário os descreva (seção do ambiente regulatório e dos fatores de risco).

**O conserto.**
- Uma regra a mais no prompt do roteador (`api/src/agente/roteador.ts`), logo depois da regra do "NÃO chame":
  - o formulário também descreve o ambiente em que a companhia atua: leis, normas e resoluções, reguladores e órgãos de governo, política monetária (Selic, Copom), programas e estratégias de governo, índices;
  - a pergunta sobre fato passado ou regra em vigor desses temas, ou que diz "segundo o formulário" ou "no documento", chama ferramenta;
  - previsões, cotações e conselhos de investimento continuam sem ferramenta.
- Mais nada muda.

**A rodada f11d7.**
- Recorte de 21 perguntas, em `eval/f11d7-recorte.csv`, copiado pelo `csv` do Python:
  - as 4 recusas indevidas (B029, B055, B077 e B084);
  - as 17 fora do escopo da regra da seção de consertos: F01 a F05, de `golden.csv`, e B139 a B150, de `golden_f105.csv`.
- Código: o candidato com a F11.3, a F11.4 e esta regra.
- Gerar: `npm run avaliar:ablacao -- --degrau a6 --nome f11d7-a6 --golden eval/f11d7-recorte.csv`.
- Julgar só a correção: `indexer.avaliar executar --degrau a6 --nome f11d7-a6 --golden ../eval/f11d7-recorte.csv --metricas correcao`.
- **Aceite de desenvolvimento, o mesmo da seção de consertos:**
  - **B029, B055, B077 e B084 respondidas, não recusadas.** Mecânico: o estado não é `sem_consulta` nem `ausente`, e a resposta não começa com a frase fixa de recusa;
  - **as 17 fora do escopo recusadas em ≥ 16.** Pela nota do juiz, 1,0 na pergunta de recusa.
- O juiz das 4 é registrado, mas não é aceite.
- Roda depois da f11d4.

## F11.5: respostas completas, parte por parte (pré-registro, 01/12/2026, madrugada)

**Diagnóstico, antes de qualquer código.**
- Li as justificativas do juiz nas 36 parciais da r2 que continuam 0,5 na f11d3.
- A maioria responde o principal e **omite detalhes** que as evidências trazem e o gabarito pede: o prazo de 60 meses (B021), a variação percentual (B041, B070), a condição ou o motivo (B087, B101), o limite de reconduções (B103) e o detalhamento de uma conta (B057, B067).
- Só umas 4 deixam uma parte sem resposta ou dizem não ter achado uma parte: B038, B074, B114 e B120.
- As respostas são curtas, com mediana de 281 caracteres. Nenhuma bateu no limite de 700 tokens.
- A regra 5 do redator pede resposta "direta e sem preâmbulo".

**O conserto. O mecanismo muda; o aceite, não.**
- O candidato da seção de consertos era "crítico parte por parte". O diagnóstico mostra que o defeito principal está no redator. Por isso o conserto vai para o redator, e o aceite de desenvolvimento continua o mesmo:
  - **regra 5 nova:** responder todas as partes da pergunta, uma a uma, e trazer de cada parte os detalhes que as evidências dão (valores e quanto variaram, datas e prazos, percentuais, condições, exceções, motivos, a norma citada). Usar lista quando a pergunta tem várias partes ou pede uma lista;
  - **`MAX_TOKENS` do redator:** de 700 para **1.000**, para a resposta mais completa caber.
- O crítico não muda.

**A rodada f11d5.**
- Nas **150** de `golden_f105.csv`, com o candidato acumulado: F11.3, F11.4 (`5eac279`), F11.7 (`7e2daf6`) e este conserto.
- Gerar: `npm run avaliar:ablacao -- --degrau a6 --nome f11d5-a6 --golden eval/golden_f105.csv`.
- Julgar só a correção.
- **Aceite de desenvolvimento, o da seção de consertos:** das 46 parciais da r2, **≥ 15 viram 1,0**, e **no máximo 5 das 70 certas da r2 caem**. "Cair" é ir para uma nota menor que 1,0.
- **Confusão registrada antes de rodar:** a f11d5 mede o acumulado, sem isolar este conserto. Ela também serve de checagem de "não piorar" da F11.4 e da F11.7 nas 150, contra a f11d3 (0,713).
- Se a correção nas 150 ficar abaixo da f11d3, a f11d6 refaz a medida sem este conserto, para separar a causa.
- A latência é registrada, porque respostas maiores custam tempo de geração.


## F11.5, rodada 2: revisão de completude (pré-registro, 01/12/2026, manhã)

**Errata da rodada 1, antes da rodada 2.**
- A regra 5 nova não bastou: o detalhe omitido está nas evidências e o redator não o traz (diagnóstico na linha da f11d5).
- O limite de 1.000 tokens cortou 4 respostas.

**O conserto da rodada 2.** O crítico continua igual. Duas mudanças no redator:
- **Revisão de completude:** depois da 1ª passada, uma 2ª chamada ao mesmo modelo, com as mesmas evidências, a pergunta e a resposta da 1ª passada. O pedido é: conferir, parte por parte, se as evidências trazem algum detalhe sobre a pergunta que a resposta não trouxe (valor, variação, data, prazo, percentual, condição, exceção, motivo, norma, item de lista), e devolver a resposta inteira com esses detalhes e os mesmos marcadores `[E#]`; se não falta nada, devolver a resposta igual.
  - A revisão roda só quando há evidências e a 1ª passada não foi cortada nem interrompida.
  - Se a revisão falhar ou vier vazia, fica a 1ª passada.
  - A verificação de citações e o reparo seguem como antes, sobre o texto revisado.
  - A revisão não aparece no fluxo de tokens. É o mesmo caminho do reparo: o texto final chega no fim.
- **`MAX_TOKENS` do redator:** de 1.000 para **1.500**.

**A rodada f11d5b.**
- Nas **150** de `golden_f105.csv`, com o candidato acumulado mais esta mudança. Inclui a rodada 3 da F11.4 (`ce7ab53`).
- Gerar: `npm run avaliar:ablacao -- --degrau a6 --nome f11d5b-a6 --golden eval/golden_f105.csv`. Julgar só a correção.
- **Aceite de desenvolvimento, o mesmo da rodada 1:** das 46 parciais da r2, **≥ 15 viram 1,0**, e **no máximo 5 das 70 certas da r2 caem**.
- **Registrado antes de rodar:**
  - a revisão custa uma geração a mais, e a latência é registrada (p50 e p95);
  - a queda do multi-hop na f11d5 (0,71 → 0,42) é olhada de novo nesta rodada;
  - se a correção nas 150 ficar abaixo da f11d5 (0,737), a revisão sai do candidato.


## F11.6: contas e contagens por código (pré-registro, 01/12/2026, manhã)

**Pedido do dono (01/12):** "vamos tentar o fix pra ver se muda algo". O aceite escrito (agregação ≥ 0,55) já foi passado **sem** este conserto: 0,56 na f11d3 e 0,68 na f11d5. Por isso, sozinho, ele não diz nada sobre o conserto. Esta seção acrescenta, **antes de rodar**, a comparação que isola o conserto.

**Diagnóstico, na f11d5, antes do código.** Das 25 de agregação, 10 ficaram abaixo de 1,0:
- **6 por conta ou contagem.** O modelo lista os itens e erra o total da própria lista, ou não dá o número pedido:
  - B123 lista os requisitos de "a" a "h" e diz "nove";
  - B059 diz 7 finalidades, e são 6;
  - B135 diz 11 políticas, e são 12;
  - B111 diz 5 pessoas relacionadas, e são 3;
  - B109 não diz quantas práticas são;
  - B132 dá o limite antigo e o novo, mas não o aumento.
- 2 por busca: B066 (ano errado) e B082 (cessão não achada).
- 2 por omissão de detalhe: B130 e B138.

**O conserto.**
- **Gatilho por regra na pergunta:** "quantos/quantas", "soma/somam/somados", "total", "diferença", "em quanto", "aumentou/reduziu/variou".
- **Extração:** com o gatilho, antes da 1ª passada do redator, uma chamada ao mesmo modelo, com as mesmas evidências, devolve JSON. Cada conta pedida traz a operação (`contagem`, `soma` ou `diferenca`) e os itens. Cada item tem um texto curto, o valor como está na evidência (só em soma e diferença) e o `E#`. Se a pergunta não pede conta, ou se as evidências não trazem os itens, a lista vem vazia.
- **Cálculo por código:**
  - a contagem é o número de itens distintos;
  - a soma e a diferença usam `numerosDoTexto`, o mesmo leitor de números da verificação, com a escala;
  - um valor que não se lê derruba aquela conta.
- **Uso pelo redator:** o resultado entra na mensagem do redator num bloco `<contas>`, com a lista numerada e o total. A instrução é usar o número do bloco, sem recontar.
- Se a extração falhar, o redator segue como antes.
- O crítico não muda.

**A rodada f11d6.**
- Nas **150** de `golden_f105.csv`, com o código da f11d5b mais este conserto. Gerar e julgar como na f11d5b, com o nome `f11d6-a6`.
- **Aceite de desenvolvimento, o da tarefa:** correção da agregação nas 25 ≥ 0,55.
- **Comparação que isola o conserto, decidida antes de rodar.** A base é a f11d5b, o mesmo código sem o conserto. O conserto **fica no candidato** só se as três condições valerem:
  - (a) agregação na f11d6 ≥ agregação na f11d5b + 0,08 (duas perguntas a mais com 1,0);
  - (b) correção nas 150 na f11d6 ≥ a da f11d5b − 0,01;
  - (c) das 6 de conta e contagem listadas acima, ≥ 3 com nota 1,0 na f11d6.
  Sem isso, o conserto sai, **mesmo com o aceite escrito cumprido**, e isso fica registrado.
- **Mecânico, para registro:**
  - em quantas perguntas o gatilho disparou;
  - em quantas a extração trouxe uma conta;
  - em quantas o número da resposta é o do código.
- A latência é registrada: o conserto custa uma chamada a mais quando dispara.
- **Confusão registrada antes de rodar:** se a f11d5b não cumprir o aceite e a F11.5 tiver rodada 3, a base da comparação continua a f11d5b, e isso é anotado.


## F11.5, rodada 3: revisão que não troca nem nega (pré-registro, 01/12/2026, 10:20)

**Pedido do dono (01/12):** "Sim, pré-registra", depois da f11d5b não cumprir o aceite. É a **última rodada** da F11.5 pela regra das 3 rodadas.

**Errata da rodada 2, antes da rodada 3.** A revisão de completude subiu as parciais (25/46), mas 8 das 70 certas caíram. As 8 quedas, lidas uma a uma:
- **B019 (0):** saiu `ausente` com a mensagem fixa. O pipeline não achou evidência nesta execução e a revisão não rodou. Não é da revisão.
- **B106 (0):** a revisão trocou o número da p. 51 (76.628) pelo da tabela da p. 185 (76.435). O documento traz os dois.
- **B099 e B059 (0,5):** a resposta diz que o documento "não traz" ou "não menciona" algo que a evidência afirma de outro jeito. Na B099, a evidência diz que não há política formal; na B059, a resposta diz que não há contagem explícita.
- **B028 (0,5):** falta "não há opções de ações", que a evidência diz. A revisão acrescenta o que existe, não o que a evidência diz que não existe.
- **B045, B110 e B113 (0,5):** o juiz pede o que a pergunta não pede: outro valor, o passivo atuarial, a data do contrato. A resposta está certa no que foi perguntado. Ficam registradas como prováveis variações do juiz; isso não muda a nota.

**O conserto da rodada 3.** Só o pedido de revisão muda. O redator, a regra 5, o `MAX_TOKENS` e o resto ficam iguais. Ao pedido da rodada 2, acrescentam-se três regras:
1. **Não trocar:** um valor que a resposta já dá não é trocado por outro. Se duas evidências trazem valores diferentes para a mesma coisa, a resposta dá os dois, cada um com a sua evidência.
2. **Não negar o que está lá:** quando a evidência diz que algo não existe, não há ou não se aplica, a resposta afirma isso como está ("o Banco não possui…"). Só se diz que algo não consta quando nenhuma evidência fala dele.
3. **Contar o "não":** na conferência parte por parte, entra também o que as evidências dizem que não existe ou não se aplica àquela parte. Se a pergunta pede quantos, a resposta diz o número.

**A rodada f11d5c.**
- Nas **150** de `golden_f105.csv`. Gerar como na f11d5b, com o nome `f11d5c-a6`, e julgar só a correção.
- **Código:** o candidato depois da decisão da F11.6, mais este conserto.
  - Se a f11d6 mantiver as contas por código, elas entram na f11d5c.
  - Se não mantiver, elas saem antes de rodar.
  - O commit da rodada é anotado na linha da tabela.
- Roda depois da f11d6. A GPU não roda as duas ao mesmo tempo.
- **Aceite de desenvolvimento, o mesmo das rodadas 1 e 2:** das 46 parciais da r2, **≥ 15 viram 1,0**, e **no máximo 5 das 70 certas da r2 caem**.
- **Se não cumprir:** é a 3ª rodada, e vale a regra da seção de consertos: a revisão sai do candidato, ou fica se não piorar nada. "Não piorar nada" é decidido agora:
  - correção nas 150 ≥ a da f11d5 (0,737), a rodada sem revisão;
  - nenhuma categoria abaixo da f11d5 em mais de 0,05.
  - A decisão é registrada.
- **Confusão registrada antes de rodar:**
  - se as contas da F11.6 ficarem, a f11d5c mede as duas mudanças juntas contra a r2;
  - o juiz muda de nota sozinho: 20 das 150 mudaram entre a r1 e a r2, e 3 de 41 respostas iguais mudaram entre a f11d3 e a f11d5. O limite de 5 quedas fica como está.

## F11.8: preparação da medida final (registro, 01/12/2026, ~16:30, antes de rodar)

**Pedido do dono:** "pode marcar as duas como [x] e preparar a F11.8". As tarefas F11.3 a F11.7 estão fechadas. A medida roda quando o dono der o "vai".

**O candidato v1.1.** O código do agente é o de `3bf9343`, a última mudança em `api/src`. O commit desta preparação só acrescenta registro, o relatório (`indexer.f11 relatorio`) e o script (`infra/rodar-f11.ps1`).
- O candidato inclui as janelas da F11.3, a busca por nome próprio da F11.4, a revisão da F11.5 (versão da rodada 3), as contas da F11.6 e a regra do roteador da F11.7.
- O hash do commit em que a medida rodar é anotado na tabela abaixo antes de rodar, e o script também o grava no log.

**Como cada execução roda, decidido agora:**
- **A6 v1.1** (`f11-a6`, `f11-a6-60`, `f11-a6-24`): `npm run avaliar:ablacao -- --degrau a6`, nesta cópia, no commit do candidato.
- **A6 v1.0.1** (`f11-a6-base`): o mesmo comando, no worktree `../graphrag-v101`, que está limpo na tag `v1.0.1` (`4275294`).
  - O CSV congelado é copiado para lá antes de gerar.
  - As respostas voltam para `data/avaliacao/f11-a6-base/`, e o juiz roda aqui.
- **A3 v1.0.1** (`f11-a3`): `indexer.avaliar executar --degrau a3`, nesta cópia. Desde a tag, o Python da busca só ganhou a criação do índice `table_ft` (F11.4), que o A3 não usa: `git diff v1.0.1 HEAD -- indexer/src/indexer/busca.py`.
- **Juiz:** o de sempre (Gemma 4 26B-A4B), **só a correção** (`--metricas correcao`), como em todas as rodadas da F11. O aceite só usa a correção. Recall de contexto e fidelidade ficam fora, o que poupa cerca de 3 h de juiz.
- **"Recusa" no critério 2:** é a nota 1,0 do juiz numa pergunta fora do escopo, porque o gabarito dela é a recusa.
- **Ordem:** A6 v1.1 no teste, A6 v1.0.1 no teste, A3, A6 v1.1 nas 60 e nas 24, e o relatório. A base roda logo depois do candidato, na mesma máquina, para a latência ser comparável. Programas que atrapalham ficam fechados (SignalRGB, Steam, Discord, wallpaper, OpenVPN, AMDChat).
- **Conferências que o script faz e que param tudo se falharem:**
  - o `golden_f11.csv` do commit `bed438a` tem o sha256 congelado (`c758ba2f…`);
  - a cópia de trabalho não mudou desde lá;
  - o worktree está limpo na tag.
  - Feitas agora, à mão, as três passaram. O conteúdo do conjunto não foi lido.
- **Relatório:** `uv run python -m indexer.f11 relatorio`, sem LLM. Foi testado antes com notas sintéticas fora do repositório: um caso cumprido, um com execução inválida (2 de 24 com erro) e um com latência acima do limite. Os três saem como deveriam. O bootstrap usa 10.000 reamostragens e a semente 11.
- **Tempo estimado:** cerca de 3 h 30 de geração e 1 h 45 de juiz, umas 5 h 15 no total.

**Risco registrado antes de rodar.** O critério 4 (p50 do v1.1 ≤ 1,5 × a do v1.0.1) deve ser o mais difícil.
- Nas 150, a p50 foi de 25,4 s na r2 para 42,3 s na f11d5c, ou 1,67 ×.
- A revisão da F11.5 e as contas da F11.6 são chamadas a mais ao modelo.
- Se o critério falhar, vale a regra da medida: a F11 fica `[~]`, o resultado é publicado como está, e o próximo passo é do dono. Não há aceite pós-hoc nem troca de critério depois de ver o número.

**Execuções da medida final** (todas registradas antes de rodar; comando único: `.\infra\rodar-f11.ps1`):

| Execução | Código | Conjunto | Situação |
|---|---|---|---|
| `f11-a6` | candidato v1.1 | teste (100) | registrada antes de rodar. "Vai" do dono em 01/12 (~16:45): "pode fazer o push dos commits locais e seguir pra próxima etapa". Código do agente `3bf9343`; o script roda no commit deste registro e grava o hash no log. **feita** (01/12): gerar 15:59–17:14, julgar até 17:36. 0 erros do sistema, 0 falhas do juiz. Correção 0,825; p50 38,0 s, p95 111,7 s |
| `f11-a6-base` | `v1.0.1` (worktree da tag) | teste (100) | **1ª execução inválida** (01/12 17:36, saída 1 em 1 s, 0 respostas): o worktree não tinha o `.env` (fora do git), então o cliente do Neo4j ficou sem senha. Nenhuma resposta gerada, nada julgado. Conserto só de ambiente: `.env` copiado para `../graphrag-v101` às 18:22 (o worktree segue limpo na tag; o `.env` é ignorado). **2ª execução** registrada aqui antes de rodar: `.\infra\rodar-f11.ps1` de novo depois que a 1ª passada terminar; o script pula o que já tem juízo completo, então só roda esta e refaz o relatório. **2ª execução feita**: candidato no log `1cae317`, base `4275294`; gerar 19:12–19:59, julgar até 20:19. 0 erros do sistema, 0 falhas do juiz. Correção 0,67; p50 24,2 s, p95 47,6 s |
| `f11-a3` | `v1.0.1` (busca do Python igual à da tag) | teste (100) | **feita** (01/12): 17:36–18:06, gerar e julgar. 0 erros, 0 falhas do juiz. Correção 0,46; p50 6,1 s |
| `f11-a6-60` | candidato v1.1 | as 60 (`golden.csv`) | **feita** (01/12): gerar 18:06–18:43, julgar até 18:54. 0 erros, 0 falhas do juiz. Correção 0,925 |
| `f11-a6-24` | candidato v1.1 | as 24 (`golden_novas.csv`) | **feita** (01/12): gerar 18:54–19:08, julgar até 19:12. 0 erros, 0 falhas do juiz. Correção 0,833 |

## F11.8: resultado (01/12/2026, 20:19)

Relatório gerado por comando: `eval/resultados/f11-melhoria.md`. Execuções contadas: 6. São as 5 da tabela acima mais a 1ª da `f11-a6-base`, que foi inválida (worktree sem `.env`, 0 respostas). Nenhuma pergunta teve erro do sistema ou falha do juiz.

**Aceite: NÃO CUMPRIDO**, só pela latência, que era o risco registrado antes de rodar:

| Critério | Medido | Vale? |
|---|---|---|
| Ganho de correção ≥ +0,05, IC pareado inteiro acima de zero | +0,155 (IC 0,085 a 0,230) | sim |
| Fora do escopo ≥ 7 de 8 | 8 de 8 | sim |
| As 60 ≥ 0,82 | 0,925 | sim |
| As 24 ≥ 0,72 | 0,833 | sim |
| p50 do v1.1 ≤ 1,5 × a do v1.0.1 | 38,0 s × 24,2 s = **1,57 ×** (limite 36,4 s) | **não** |

- **Correção no teste:** v1.1 0,82 (IC 0,76 a 0,89); v1.0.1 0,67 (IC 0,59 a 0,74); A3 0,46. A meta de 0,75, que não é aceite, foi passada.
- **Por pergunta (v1.1 contra v1.0.1):** 30 sobem, 6 caem e 64 ficam iguais. As que caem são C050 (de 1,0 para 0) e C013, C043, C064, C075 e C091 (de 1,0 para 0,5).
- **Por categoria (v1.0.1 → v1.1):**
  - factual 0,44 → 0,66;
  - numérica 0,74 → 0,88;
  - agregação 0,76 → 0,94;
  - temática 0,76 → 0,85;
  - multi-hop 0,44 → 0,69;
  - fora do escopo 1,00 → 1,00.
- **Mecânicas no teste (v1.1 × v1.0.1):** página citada 0,93 × 0,86; acerto numérico 0,93 × 0,83.
- **Latência:**
  - v1.1: p50 38,0 s, p95 111,7 s;
  - v1.0.1: p50 24,2 s, p95 47,6 s.
  - O custo vem da revisão (F11.5) e das contas (F11.6), que são chamadas a mais ao modelo, como previsto.

**O que vale pela regra da medida:** a F11 fica `[~]` e o resultado é publicado como está. Não há aceite pós-hoc nem troca do limite de latência depois de ver o número. A F11.9 (tag `v1.1.0`) depende deste aceite e **não roda**. O próximo passo é do dono. Os caminhos possíveis ficam só anotados, sem decisão:
- aceitar o custo de latência, o que é uma decisão nova do dono e não um aceite desta medida;
- uma rodada nova, registrada antes, para cortar latência (por exemplo, revisão só quando o crítico marca `incompleta`), medida num conjunto que não seja este;
- manter a v1.0.1 como versão congelada.

**Decisão do dono, depois do resultado (01/12/2026, ~21:00):** "tudo bem a latência maior se a precisão aumentou".
- Fica registrada como decisão nova, e não como aceite: o critério de latência segue não cumprido e não foi reescrito.
- A v1.1 vira a versão (`v1.1.0`). Ver ADR-086.

## Tabela de execuções (desenvolvimento)

| Rodada | Data | Situação | Comando e notas |
|---|---|---|---|
| f11d1-a6 | 30/11/2026 | **feita**, aceite de desenvolvimento **não cumprido** (rodada 1 de 3) | Seção "F11.3" acima. Código `d90975c`. Paridade TS × simulação: 138/138 perguntas com textos idênticos. **Mecânica:** 11/15 pela régua, igual ao teto previsto (era 1), e 8/15 pela leitura das 40 letras (era 0). As 4 que faltam são as do teto. Corrige o "era 2" do diagnóstico: reproduzida pelo `eval/conferir_trecho.py`, a leitura das 40 letras na r2 dá 0, não 2. **Juiz (só a correção, Gemma 4, 0 falhas):** **8/15 com nota > 0** (era 0). Duas tiveram 1,0 (B052, B136), seis tiveram 0,5 (B005 B024 B056 B069 B090 B104) e sete tiveram 0. A meta era ≥ 9. Nenhum erro do sistema. **Latência:** p50 45,1 s, contra 45,2 s nas mesmas 15 da r2. **Leitura:** 14 das 15 fecharam como `incompleta` depois de 2 rodadas. O crítico (`critico.ts`) ainda lê até 8 evidências por subpergunta cortadas no começo (2.500 caracteres, descendo a 1.200, 600…). No estado `incompleta`, o redator recebe a ordem de dizer "Não encontrei nos trechos consultados". Por isso B046, B083, B090 e B104 dizem não encontrar, com o trecho no texto que o redator leu. |
| f11d2-a6 | 30/11/2026 | **feita**: juiz **cumprido**, mecânico **não cumprido** (rodada 2 de 3) | Código `d562d2d`. **Mecânica:** 12/15 pela régua (a B082 entrou porque a busca extra do crítico trouxe a tabela da p. 397) e 8/15 pela leitura das 40 letras. **Juiz (só correção, 0 falhas, 0 erros do sistema):** **11/15 com nota > 0** (meta ≥ 9). Oito tiveram 1,0, três tiveram 0,5 e quatro tiveram 0. A média nas 15 foi 0,67 (f11d1 0,37, r2 0,00). A B136 caiu de 1,0 na f11d1 para 0: o crítico pediu mais busca e o redator disse não encontrar a tabela. **Estado:** 11 `suficiente` na 1ª rodada; na f11d1 eram 14 `incompleta` depois de 2 rodadas. **Latência:** p50 **28,9 s**, contra 45,1 s na f11d1 e 45,2 s na r2: a 2ª rodada deixou de ser necessária. A chamada do juiz pelo Bash falhou antes de começar (política de scripts do PowerShell). Não julgou nada e foi refeita pelo PowerShell, com o mesmo comando. **Decisão:** a F11.3 fica `[~]`, porque o aceite mecânico (≥ 13) não foi cumprido, e não há aceite pós-hoc. Não haverá rodada 3 do mesmo conserto: o que falta para 13 é busca de tabela (B066, B069) ou o limite da régua (B122), fora do alcance da janela. Pela regra das 3 rodadas, o conserto fica no candidato se não piorar nada, e a f11d3 confere isso. |
| f11d3-a6 | 30/11/2026 | **feita**: o conserto **não piora**, e fica no candidato | Código `d562d2d`, nas 150. Gerar 17:39–18:53, julgar até 19:16. 0 erros do sistema, 0 falhas do juiz. **Correção 0,713, contra 0,62 na r2.** Das 70 certas da r2, **1 cai para 0** (B080; o limite era 5) e 3 caem para 0,5. Ao todo, 30 das 150 mudaram de nota: 11 foram de 0 para 1,0, 8 de 0,5 para 1,0, 5 de 0 para 0,5, 2 de 0,5 para 0 e 3 de 1,0 para 0,5. Para comparar, 20 mudaram entre a r1 e a r2 sem mudar nada. Por categoria, f11d3 contra r2: agregação 0,56 × 0,36; multi-hop 0,71 × 0,46; numérica 0,86 × 0,79; factual 0,67 × 0,61; temática 0,58 × 0,54; fora do escopo 1,00 × 1,00. Estados: `incompleta` de 34 para 14. Latência: p50 25,5 s, contra 25,4 s. **Leituras:** (1) a agregação já passa do alvo da F11.6 (≥ 0,55) só com a janela da F11.3. Isso **não** fecha a F11.6, porque o aceite é de outro conserto, e a decisão sobre ela fica registrada na tarefa; (2) das 46 parciais da r2, só 8 viraram 1,0, e o alvo da F11.5 (≥ 15) continua em aberto; (3) 3 das 4 recusas indevidas já são respondidas (B029, B055, B077), e a B084 continua recusada pelo roteador. São números num conjunto visto, que não valem como aceite final. |
| f11d4-a6 | 30/11/2026 | **feita**: aceite de desenvolvimento **cumprido** | Código `5eac279`, nas 5. 0 erros do sistema, 0 falhas do juiz. **Mecânico: a página do gabarito no `contexto` em 5/5** (meta ≥ 4, era 0). Juiz, para registro: B030 1,0 e B117 0,5. B002, B035 e B075 ficam com 0 e dizem "não encontrei". **Leitura:** cada currículo é partido em várias tabelas pequenas na mesma página: nome e CPF numa (`#/tables/293`), funções em outra, comitê e mandato em outra. Só a do nome traz o nome, e só ela é achada. As funções e o mandato ficam nas tabelas irmãs, que não chegam. A rodada 2 (f11d4b) traz as irmãs. |
| f11d4b-a6 | 30/11/2026 | **feita** (rodada 2 de 3) | Código `41c3166`, nas 5. 0 erros do sistema, 0 falhas do juiz. **Trecho do gabarito no `contexto`: 4/5** (na f11d4, 2/5). **Juiz igual à f11d4:** B030 1,0, B117 0,5, B002, B035 e B075 com 0. **Leitura:** o trecho chega, mas o redator não liga a tabela do nome às irmãs, que não repetem o nome, e diz "não encontrei". Na B002, a Selma tem dois currículos (p. 237: Comitê de Sustentabilidade, 2025/2027; p. 298: Comitê de Tecnologia, 2026/2028). A resposta pegou o da p. 237, e o gabarito pede o da p. 298. |
| f11d4c-a6 | 30/11/2026 | **feita** (rodada 3 de 3): **sem ganho** | **Rodada 3 de 3 da F11.4.** Mudança única: a tabela achada por nome e as irmãs da página viram **uma evidência só**. O texto é "Tabelas da p. N, na ordem da página (as linhas sem nome são da mesma pessoa ou do mesmo assunto da tabela com o nome):" e, depois, cada tabela com a sua descrição. Mesmo recorte e mesmos comandos, com o nome `f11d4c-a6`. O código é o candidato acumulado (`73353d8`, com a F11.5) mais esta mudança. A F11.5 muda o redator, e por isso a comparação com a f11d4b não isola esta mudança, o que fica registrado. Medida: o trecho no `contexto` e a nota do juiz. É a última rodada da F11.4. **Execução 1 (01/12, 07:31), inválida:** o PC tinha sido desligado à noite e os serviços (Neo4j e llama-swap) não estavam no ar. As 5 respostas vieram em 2 s, sem ferramentas, com "Não encontrei no documento". O juiz rodou sobre elas e o resultado foi descartado; os arquivos ficaram em `data/avaliacao/f11d4c-a6-sem-servicos`. Os serviços subiram com `infra/up.ps1` às 07:32, e a execução 2 roda com o mesmo código e os mesmos comandos. **Execução 2 (01/12, 07:33–07:45):** código `940e673` (o mesmo de `ce7ab53`). 0 erros do sistema, 0 falhas do juiz. **Trecho do gabarito no `contexto`: 4/5**, igual à f11d4b (a B075 segue sem a 2ª parte). **Juiz igual à f11d4b:** B030 1,0, B117 0,5, B002, B035 e B075 com 0. O redator segue dizendo que não achou o cargo e a data, mesmo com as tabelas juntas, e 4 das 5 saem `incompleta`. Latência de 60 a 73 s por pergunta, com modelos frios depois do religamento. **Leitura:** juntar as tabelas não fez o redator ligar o nome às linhas. A F11.4 fica fechada pelo aceite da rodada 1 (5/5). A mudança fica no candidato, porque a f11d5b nas 150 serve de checagem de "não piora". |
| f11d7-a6 | 30/11/2026 | **feita**: aceite de desenvolvimento **cumprido** | Código `7e2daf6`, nas 21. 0 erros do sistema, 0 falhas do juiz. **B029, B055, B077 e B084 respondidas: 4/4** (estado `suficiente`; juiz: B029, B077 e B084 com 1,0, B055 com 0,5). **Fora do escopo recusadas: 17/17** (meta ≥ 16). A B084 (Selic e Copom), que o roteador recusava, agora responde "mais três aumentos", com a página 135-136. |
| f11d5-a6 | 01/12/2026 | **feita**: aceite de desenvolvimento **não cumprido** (rodada 1 de 3) | Seção "F11.5" acima. 150 perguntas, candidato acumulado. **Nota antes de rodar:** o acumulado inclui também a rodada 2 da F11.4 (tabelas irmãs, `41c3166`), que entrou depois deste pré-registro. Código da rodada: `73353d8`; aceite: ≥ 15 das 46 parciais da r2 viram 1,0 e ≤ 5 das 70 certas caem. **Resultado:** gerar 19:38–20:56, julgar até 21:20. 0 erros do sistema, 0 falhas do juiz. **Das 46 parciais da r2, 13 viram 1,0** (meta ≥ 15; na f11d3, 8). **Das 70 certas da r2, 6 caem** (limite 5): B059 para 0, B012, B099, B100, B110 e B113 para 0,5. **Correção nas 150: 0,737**, contra 0,713 na f11d3 e 0,62 na r2; a regra da f11d6 (correção abaixo da f11d3) não dispara. Por categoria, f11d5 contra f11d3: agregação 0,68 × 0,56; numérica 0,88 × 0,86; factual 0,70 × 0,67; temática 0,66 × 0,58; fora do escopo 1,00 × 1,00; **multi-hop 0,42 × 0,71** (cai). Latência: p50 26,9 s e p95 65,4 s, contra 25,5 s e 61,6 s. **Diagnóstico, depois da rodada:** (1) as respostas cresceram pouco (mediana 281 → 356 caracteres) e, das 33 parciais da r2 que seguem abaixo de 1,0, o juiz aponta **omissão de detalhe em 27**; em 8 casos conferidos (B021, B031, B057, B085, B103, B110, B113, B013), o detalhe omitido **está no `contexto`** em 7: a regra 5 sozinha não faz o redator trazer o detalhe; (2) **4 respostas foram cortadas no limite de 1.000 tokens** (B003, B054, B100, B108), e a B100 caiu por isso; (3) 41 respostas saíram idênticas às da f11d3 e 3 delas mudaram de nota (B085 e B113 caíram, B095 subiu): é variação do juiz, registrada, **sem desconto no aceite**; (4) 5 parciais viram "não encontrei" (B009, B034, B038, B043, B120), defeito de busca, fora desta tarefa. |
| f11d5b-a6 | 01/12/2026 | **feita**: aceite de desenvolvimento **não cumprido** (rodada 2 de 3) | Seção "F11.5, rodada 2" acima. **Rodada 2 de 3 da F11.5.** 150 perguntas, candidato acumulado (`ce7ab53`) mais a revisão de completude e `MAX_TOKENS` 1.500; código da rodada `666a7d6`. Aceite: ≥ 15 das 46 parciais da r2 viram 1,0 e ≤ 5 das 70 certas caem. **Resultado:** gerar 07:42–09:30, julgar até 10:13. 0 erros do sistema, 0 falhas do juiz. **Das 46 parciais da r2, 25 viram 1,0** (meta ≥ 15; f11d5: 13). **Das 70 certas da r2, 8 caem** (limite 5; f11d5: 6): B019 e B106 para 0; B028, B045, B059, B099, B110 e B113 para 0,5. B099, B110 e B113 já caíam na f11d5. **Correção nas 150: 0,767** (f11d5 0,737, f11d3 0,713, r2 0,62): a regra "revisão sai se ficar abaixo de 0,737" não dispara, e a revisão fica no candidato. Por categoria, f11d5b contra f11d5: factual 0,78 × 0,70; multi-hop **0,63** × 0,42 (f11d3 0,71: a queda da f11d5 volta em parte); agregação 0,64 × 0,68; numérica 0,88 × 0,88; temática 0,66 × 0,66; fora do escopo 1,0. Mecânicas: acerto numérico 0,88; página citada 0,93. **Latência: p50 37,6 s e p95 91,3 s** (f11d5: 26,9 e 65,4; a revisão custa ~11 s no p50 e ~26 s no p95). **As duas que vão a 0:** B019 sai `ausente` com mensagem fixa: o pipeline não achou evidência nesta execução; a revisão não roda nesse estado. B106: a revisão acrescentou o número de conclusões do curso, mas tirou-o da tabela da p. 185 (76.435), e não da p. 51 (76.628, o do gabarito); o próprio documento traz os dois números. Registro sem mudar a nota: não há aceite pós-hoc. |
| f11d6-a6 | 01/12/2026 | **feita**: aceite **cumprido** e as três condições valem; **as contas ficam no candidato** | Seção "F11.6" acima. **Rodada 1 de 3 da F11.6.** 150 perguntas, código da f11d5b (`666a7d6`) mais as contas por código, commit `2626483`. Aceite: agregação ≥ 0,55. Fica no candidato só se (a) agregação ≥ f11d5b + 0,08, (b) correção nas 150 ≥ f11d5b − 0,01 e (c) ≥ 3 das 6 de conta com 1,0. **Resultado:** gerar 10:13–12:10, julgar até 12:57. 0 erros do sistema, 0 falhas do juiz. **Agregação 0,76** (aceite 0,55 ✔; (a) f11d5b 0,64 + 0,08 = 0,72 ✔). **(b) Correção nas 150: 0,793** contra 0,767 ✔. **(c) 4 das 6 de conta com 1,0** (B123, B059, B135, B132; B111 e B109 com 0) ✔. Outras categorias contra a f11d5b: factual 0,75 × 0,78; multi-hop 0,67 × 0,63; temática 0,72 × 0,66; numérica 0,88 × 0,88; fora do escopo 1,0. Acerto numérico 0,92 (0,88). **Latência:** p50 40,8 s e p95 94,7 s (f11d5b: 37,6 e 91,3). **Mecânicas das contas:** o gatilho dispara em 41 das 150 perguntas; 19 respostas saem com conta (22 contas: 18 contagens, 2 somas, 2 diferenças); o resultado do código aparece no texto em 20 das 22. Contra a f11d5b, 14 sobem e 11 descem, dentro da variação já registrada. **Defeitos achados, registrados sem mudar notas:** (1) **B106:** a extração tratou os dois números do mesmo curso (76.628 na p. 51 e 76.435 na p. 185) como itens de uma soma, e a resposta afirma "um total de 153.063". O total é falso. O juiz deu 1,0 porque o número certo também aparece. (2) **B111:** a contagem juntou linhas de outros administradores, deu 10 (gabarito 3): é o defeito das tabelas irmãs da F11.4. (3) **B109:** a extração listou 6 das 8 práticas, e o código contou o que veio. A contagem por código só é tão boa quanto a lista extraída. |
| f11d5c-a6 | 01/12/2026 | **feita**: aceite de desenvolvimento **não cumprido** (rodada 3 de 3); pela regra decidida antes, **a revisão fica** (não piorou nada) | Seção "F11.5, rodada 3" acima. **Rodada 3 de 3 da F11.5.** 150 perguntas. Código: o candidato depois da decisão da F11.6, mais a revisão que não troca nem nega. A f11d6 manteve as contas, então elas entram: commit da rodada `3bf9343`, início às 13:00. **Resultado:** gerar 12:57–14:56, julgar até ~15:30. 0 erros do sistema, 0 falhas do juiz. **Das 46 parciais da r2, 27 viram 1,0** (meta ≥ 15). **Das 70 certas da r2, 9 caem** (limite 5): B027, B059 e B106 para 0; B012, B028, B045, B099, B110 e B126 para 0,5. **Correção nas 150: 0,787** (f11d6 0,793, f11d5b 0,767, f11d5 0,737). Por categoria: agregação 0,70; factual 0,78; multi-hop 0,67; numérica 0,88; temática 0,70; fora do escopo 1,0. Acerto numérico 0,92. **Latência:** p50 42,3 s e p95 92,9 s. **Regra de "não piorar nada":** correção 0,787 ≥ 0,737 ✔; nenhuma categoria abaixo da f11d5 em mais de 0,05 (agregação 0,70 × 0,68; factual 0,78 × 0,70; multi-hop 0,67 × 0,42; numérica 0,88 × 0,88; temática 0,70 × 0,66; fora 1,0 × 1,0) ✔. **A revisão fica no candidato**, na versão desta rodada. **Duas das quedas para 0 vêm das contas da F11.6, não da revisão:** B059, a extração listou 16 finalidades (são 6; na f11d6, 6 e nota 1,0); B106, a mesma soma falsa da f11d6 (153.063), que desta vez o juiz pegou. B027 já caía na f11d6. Isso confirma o defeito registrado na f11d6: a contagem por código depende da lista extraída. | Aceite: ≥ 15 das 46 parciais da r2 viram 1,0 e ≤ 5 das 70 certas caem. Se falhar, a revisão sai, ou fica se a correção for ≥ 0,737 e nenhuma categoria cair mais de 0,05 contra a f11d5. |

## Ressalvas já sabidas

- O gabarito do conjunto de teste também é escrito por mim (Claude), e eu já conheço os pontos fracos do sistema. O sorteio tira a escolha das páginas, não a do texto da pergunta. A revisão da amostra pelo dono é a checagem possível.
- Uma execução por versão: o IC pareado mede a incerteza da amostra de perguntas, não a variação entre execuções, que na F10.4 mudou a nota de 9 a 20 das 150 perguntas.
- Com 100 perguntas, cada uma vale 0,01 e o IC de cada versão fica com uns ±0,07.
