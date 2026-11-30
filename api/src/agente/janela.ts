/**
 * A janela de cada evidência (F11.3, eval/f11-medida-melhoria.md): o trecho que responde à pergunta, não o começo.
 *
 * Antes, o redator e o crítico cortavam cada evidência no começo (o redator em 16 × 1.500 caracteres) e o trecho que
 * respondia, no meio de um Pai de ~5.000, não chegava ao modelo. Agora: um limite igual para todas, o maior que cabe no
 * total (as pequenas entram inteiras), e a evidência maior que ele mostra a 1ª linha, o cabeçalho da tabela e as linhas
 * com mais palavras da pergunta (com as vizinhas); o resto do espaço vem do começo, e cada salto vira `[…]`.
 */

/** Compacta espaços mas **mantém as quebras de linha** (uma tabela em Markdown tem uma linha por linha da tabela; achatada, as células se misturam). */
export const compactaLinhas = (t: string) => t.replace(/[ \t\f\v]+/g, " ").replace(/ ?\r?\n ?/g, "\n").replace(/\n{2,}/g, "\n").trim();

const PALAVRAS_VAZIAS = new Set(
  "a o e de da do das dos em no na nos nas um uma por para com sem que qual quais quanto quantos quantas como ao aos à às se seu sua seus suas é foi ser são entre sobre pelo pela pelos pelas banco brasil bb formulário".split(" "),
);
const MAX_LINHA = 600;
const SALTO = "[…]";

const semAcento = (t: string) => t.toLowerCase().normalize("NFD").replace(/\p{Mn}/gu, "");

/** As palavras da pergunta que contam: 4 letras ou mais (pelas 6 primeiras, sem acento) e números de 2 dígitos ou mais. */
export function termosDaPergunta(pergunta: string): Set<string> {
  const ws = semAcento(pergunta).match(/[a-z0-9]+/g) ?? [];
  const termos = new Set<string>();
  for (const w of ws) {
    if (w.length >= 4 && !PALAVRAS_VAZIAS.has(w)) termos.add(w.slice(0, 6));
    if (/^[0-9]+$/.test(w) && w.length >= 2) termos.add(w);
  }
  return termos;
}

function pontuar(linha: string, termos: Set<string>): number {
  const ws = new Set<string>();
  for (const w of semAcento(linha).match(/[a-z0-9]+/g) ?? []) if (w.length >= 4) ws.add(w.slice(0, 6));
  for (const d of linha.match(/\d{2,}/g) ?? []) ws.add(d);
  let n = 0;
  for (const w of ws) if (termos.has(w)) n += 1;
  return n;
}

/** Cabe o texto em `limite` caracteres sem cortar no começo: 1ª linha, cabeçalho da tabela, linhas com mais termos (e as vizinhas), o resto do começo. */
export function janela(texto: string, limite: number, termos: Set<string>): string {
  const c = compactaLinhas(texto);
  if (c.length <= limite) return c;
  const pedacos: string[] = [];
  for (const l of c.split("\n")) {
    if (l.length > MAX_LINHA) pedacos.push(...l.split(/(?<=[.;:])\s+/).filter((s) => s !== ""));
    else pedacos.push(l);
  }
  const n = pedacos.length;
  const escolhidos = new Set<number>([0]);
  let tamanho = pedacos[0]!.length + 1;
  const pega = (j: number): void => {
    escolhidos.add(j);
    tamanho += pedacos[j]!.length + 1;
  };
  const cab = pedacos.findIndex((p) => p.startsWith("|"));
  if (cab >= 0 && pedacos[cab]!.length + (cab + 1 < n ? pedacos[cab + 1]!.length : 0) + pedacos[0]!.length + 4 <= limite) {
    if (!escolhidos.has(cab)) pega(cab);
    if (cab + 1 < n && !escolhidos.has(cab + 1)) pega(cab + 1);
  }
  const cabe = (j: number) => j >= 0 && j < n && !escolhidos.has(j) && tamanho + pedacos[j]!.length + 2 <= limite;
  const notas = pedacos.map((p) => pontuar(p, termos));
  const ordem = [...notas.keys()].sort((a, b) => notas[b]! - notas[a]! || a - b);
  for (const i of ordem) {
    if (notas[i] === 0) break;
    for (const j of [i, i + 1, i - 1]) if (cabe(j)) pega(j);
  }
  for (let j = 0; j < n; j++) if (cabe(j)) pega(j);
  const saida: string[] = [];
  let anterior = -1;
  for (const i of [...escolhidos].sort((a, b) => a - b)) {
    if (i !== anterior + 1) saida.push(SALTO);
    saida.push(pedacos[i]!);
    anterior = i;
  }
  if (anterior !== n - 1) saida.push(SALTO);
  return saida.join("\n").slice(0, limite + 10);
}

/** O maior limite L tal que a soma de min(tamanho, L) cabe no total: as evidências pequenas entram inteiras, só as grandes são cortadas. */
export function limiteIgual(tamanhos: readonly number[], total: number): number {
  const ls = [...tamanhos].sort((a, b) => a - b);
  let resto = total;
  for (let i = 0; i < ls.length; i++) {
    if (ls[i]! * (ls.length - i) <= resto) resto -= ls[i]!;
    else return Math.floor(resto / (ls.length - i));
  }
  return ls.length > 0 ? ls[ls.length - 1]! : 0;
}
