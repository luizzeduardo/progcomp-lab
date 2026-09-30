// Anima uma busca em largura num <pcuff-grafo>: pinta uma onda de vértices por passo,
// espera dois passos com tudo pintado e recomeça. Com "reduzir movimento", pinta tudo de uma vez.
class AnimacaoBfs {
  static PASSO_MS = 800;

  #grafo;
  #ondas;
  #relogio = null;

  constructor(grafo, origem, arestas) {
    this.#grafo = grafo;
    this.#ondas = AnimacaoBfs.#ondasBfs(origem, arestas);
  }

  iniciar() {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
      this.#ondas.forEach((onda) => this.#pintar(onda));
      return;
    }

    let passo = 0;
    this.#relogio = setInterval(() => {
      if (passo < this.#ondas.length) {
        this.#pintar(this.#ondas[passo]);
      } else if (passo === this.#ondas.length + 2) {
        this.#limpar();
        passo = -1;
      }
      passo++;
    }, AnimacaoBfs.PASSO_MS);
  }

  parar() {
    clearInterval(this.#relogio);
  }

  #pintar(onda) {
    for (const { vertice, pai } of onda) {
      this.#grafo.elementosDoVertice(vertice).forEach((el) => el.classList.add("visitado"));
      if (pai !== null) this.#grafo.aresta(pai, vertice)?.classList.add("destaque");
    }
  }

  #limpar() {
    this.#grafo.querySelectorAll(".visitado, .destaque").forEach((el) => el.classList.remove("visitado", "destaque"));
  }

  // [[{ vertice: origem, pai: null }], [vizinhos da origem...], ...]: uma lista por distância.
  static #ondasBfs(origem, arestas) {
    const vizinhos = new Map();
    for (const { de, para } of arestas) {
      if (!vizinhos.has(de)) vizinhos.set(de, []);
      if (!vizinhos.has(para)) vizinhos.set(para, []);
      vizinhos.get(de).push(para);
      vizinhos.get(para).push(de);
    }

    const visitados = new Set([origem]);
    const ondas = [[{ vertice: origem, pai: null }]];
    for (;;) {
      const proxima = [];
      for (const { vertice } of ondas.at(-1)) {
        for (const vizinho of vizinhos.get(vertice) ?? []) {
          if (visitados.has(vizinho)) continue;
          visitados.add(vizinho);
          proxima.push({ vertice: vizinho, pai: vertice });
        }
      }
      if (proxima.length === 0) return ondas;
      ondas.push(proxima);
    }
  }
}
