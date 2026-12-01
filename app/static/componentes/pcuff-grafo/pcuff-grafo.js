// <pcuff-grafo vertices="1:40,100 2:130,40" arestas="1-2" legenda="..."></pcuff-grafo>
// Cada vértice é "nome:x,y"; cada aresta é "origem-destino".
// Com bfs="1", anima uma busca em largura a partir do vértice 1 (ver animacao-bfs.js).
// Com destaque="1-2 2-4", essas arestas aparecem destacadas.
// Os vértices podem ser arrastados (ver base/arrastar-vertices.js), menos com o atributo fixo.
class PcuffGrafo extends HTMLElement {
  static RAIO = 18;
  static MARGEM = PcuffGrafo.RAIO + 4;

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
      this.aresta(de, para)?.classList.add("destaque");
    }

    this.#animacao?.parar();
    if (this.hasAttribute("bfs")) {
      this.#animacao = new AnimacaoBfs(this, this.getAttribute("bfs"), arestas);
      this.#animacao.iniciar();
    }

    if (!this.hasAttribute("fixo")) new ArrastarVertices(this, PcuffGrafo.RAIO).ativar();
  }

  disconnectedCallback() {
    this.#animacao?.parar();
  }

  // Elementos do desenho, usados para destacar, pela animação e pelo arraste.
  elementosDoVertice(nome) {
    return this.querySelectorAll(`[data-vertice="${CSS.escape(nome)}"]`);
  }

  aresta(a, b) {
    const [x, y] = [CSS.escape(a), CSS.escape(b)];
    return this.querySelector(`[data-de="${x}"][data-para="${y}"], [data-de="${y}"][data-para="${x}"]`);
  }

  // Leva o vértice para (x, y), junto com o rótulo e as pontas das arestas ligadas a ele.
  moverVertice(nome, x, y) {
    const v = CSS.escape(nome);
    const posicoes = [
      [`circle[data-vertice="${v}"]`, "cx", "cy"],
      [`text[data-vertice="${v}"]`, "x", "y"],
      [`line[data-de="${v}"]`, "x1", "y1"],
      [`line[data-para="${v}"]`, "x2", "y2"],
    ];
    for (const [seletor, atributoX, atributoY] of posicoes) {
      for (const elemento of this.querySelectorAll(seletor)) {
        elemento.setAttribute(atributoX, x);
        elemento.setAttribute(atributoY, y);
      }
    }
  }

  #linha(de, para, vertices) {
    const a = vertices.get(de);
    const b = vertices.get(para);
    return html`
      <line class="aresta" data-de="${de}" data-para="${para}" x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" />`;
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
