// <pcuff-grafo vertices="1:40,100 2:130,40" arestas="1-2" legenda="..."></pcuff-grafo>
// Cada vértice é "nome:x,y"; cada aresta é "origem-destino".
// Com bfs="1", anima uma busca em largura a partir do vértice 1, pintando os vértices em ondas.
// Com destaque="1-2 2-4", essas arestas aparecem destacadas.
class PcuffGrafo extends HTMLElement {
  static RAIO = 18;
  static MARGEM = PcuffGrafo.RAIO + 4;
  static PASSO_MS = 800;

  #animacao = null;

  connectedCallback() {
    const vertices = this.#lerVertices();
    if (vertices.size === 0) {
      console.warn("pcuff-grafo: o atributo vertices está vazio.");
      return;
    }
    const arestas = this.#lerArestas(vertices);
    const legenda = this.getAttribute("legenda") ?? "";
    const area = PcuffGrafo.#area([...vertices.values()]);

    this.innerHTML = html`
      <figure class="text-center my-4">
        <svg viewBox="${area.x} ${area.y} ${area.largura} ${area.altura}" width="${area.largura}"
          height="${area.altura}" role="img" aria-label="${legenda || "Grafo"}">
          ${arestas.map(({ de, para }) => this.#linha(de, para, vertices))}
          ${[...vertices].map(([nome, { x, y }]) => html`
            <circle class="vertice" data-vertice="${nome}" cx="${x}" cy="${y}" r="${PcuffGrafo.RAIO}" />
            <text class="rotulo" data-vertice="${nome}" x="${x}" y="${y}">${nome}</text>`)}
        </svg>
        ${legenda && html`<figcaption class="figure-caption mt-2">${legenda}</figcaption>`}
      </figure>`;

    for (const item of this.#itens("destaque")) {
      const [de, para] = item.split("-");
      this.#aresta(de, para)?.classList.add("destaque");
    }
    if (this.hasAttribute("bfs")) this.#animarBfs(this.getAttribute("bfs"), arestas);
  }

  disconnectedCallback() {
    clearInterval(this.#animacao);
  }

  #linha(de, para, vertices) {
    const a = vertices.get(de);
    const b = vertices.get(para);
    return html`
      <line class="aresta" data-de="${de}" data-para="${para}" x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" />`;
  }

  // Pinta uma onda por passo, espera dois passos com tudo pintado e recomeça.
  #animarBfs(origem, arestas) {
    const ondas = PcuffGrafo.#ondasBfs(origem, arestas);

    if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
      ondas.forEach((onda) => this.#pintar(onda));
      return;
    }

    let passo = 0;
    clearInterval(this.#animacao);
    this.#animacao = setInterval(() => {
      if (passo < ondas.length) {
        this.#pintar(ondas[passo]);
      } else if (passo === ondas.length + 2) {
        this.#limpar();
        passo = -1;
      }
      passo++;
    }, PcuffGrafo.PASSO_MS);
  }

  #pintar(onda) {
    for (const { vertice, pai } of onda) {
      this.querySelectorAll(`[data-vertice="${CSS.escape(vertice)}"]`).forEach((el) => el.classList.add("visitado"));
      if (pai !== null) this.#aresta(pai, vertice)?.classList.add("destaque");
    }
  }

  #limpar() {
    this.querySelectorAll(".visitado, .destaque").forEach((el) => el.classList.remove("visitado", "destaque"));
  }

  #aresta(a, b) {
    const [x, y] = [CSS.escape(a), CSS.escape(b)];
    return this.querySelector(`[data-de="${x}"][data-para="${y}"], [data-de="${y}"][data-para="${x}"]`);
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

  #lerVertices() {
    const vertices = new Map();
    for (const item of this.#itens("vertices")) {
      const [nome, posicao] = item.split(":");
      const [x, y] = posicao.split(",").map(Number);
      vertices.set(nome, { x, y });
    }
    return vertices;
  }

  #lerArestas(vertices) {
    const arestas = [];
    for (const item of this.#itens("arestas")) {
      const [de, para] = item.split("-");
      if (vertices.has(de) && vertices.has(para)) arestas.push({ de, para });
      else console.warn(`pcuff-grafo: a aresta "${item}" usa um vértice que não existe.`);
    }
    return arestas;
  }

  #itens(atributo) {
    return (this.getAttribute(atributo) ?? "").trim().split(/\s+/).filter(Boolean);
  }

  static #area(pontos) {
    const xs = pontos.map((p) => p.x);
    const ys = pontos.map((p) => p.y);
    const x = Math.min(...xs) - PcuffGrafo.MARGEM;
    const y = Math.min(...ys) - PcuffGrafo.MARGEM;
    return {
      x,
      y,
      largura: Math.max(...xs) + PcuffGrafo.MARGEM - x,
      altura: Math.max(...ys) + PcuffGrafo.MARGEM - y,
    };
  }
}

customElements.define("pcuff-grafo", PcuffGrafo);
