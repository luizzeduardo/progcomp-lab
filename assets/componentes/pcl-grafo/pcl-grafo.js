// <pcl-grafo vertices="1:40,100 2:130,40" arestas="1-2" legenda="..."></pcl-grafo>
// Cada vértice é "nome:x,y"; cada aresta é "origem-destino".
class PclGrafo extends HTMLElement {
  static RAIO = 18;
  static MARGEM = PclGrafo.RAIO + 4;

  connectedCallback() {
    const vertices = this.#lerVertices();
    if (vertices.size === 0) {
      console.warn("pcl-grafo: o atributo vertices está vazio.");
      return;
    }
    const arestas = this.#lerArestas(vertices);
    const legenda = this.getAttribute("legenda") ?? "";
    const area = PclGrafo.#area([...vertices.values()]);

    this.innerHTML = html`
      <figure class="text-center my-4">
        <svg viewBox="${area.x} ${area.y} ${area.largura} ${area.altura}" width="${area.largura}"
          height="${area.altura}" role="img" aria-label="${legenda || "Grafo"}">
          ${arestas.map(([a, b]) => html`
            <line class="aresta" x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" />`)}
          ${[...vertices].map(([nome, { x, y }]) => html`
            <circle class="vertice" cx="${x}" cy="${y}" r="${PclGrafo.RAIO}" />
            <text class="rotulo" x="${x}" y="${y}">${nome}</text>`)}
        </svg>
        ${legenda && html`<figcaption class="figure-caption mt-2">${legenda}</figcaption>`}
      </figure>`;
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
      const [a, b] = item.split("-").map((nome) => vertices.get(nome));
      if (a && b) arestas.push([a, b]);
      else console.warn(`pcl-grafo: a aresta "${item}" usa um vértice que não existe.`);
    }
    return arestas;
  }

  #itens(atributo) {
    return (this.getAttribute(atributo) ?? "").trim().split(/\s+/).filter(Boolean);
  }

  static #area(pontos) {
    const xs = pontos.map((p) => p.x);
    const ys = pontos.map((p) => p.y);
    const x = Math.min(...xs) - PclGrafo.MARGEM;
    const y = Math.min(...ys) - PclGrafo.MARGEM;
    return {
      x,
      y,
      largura: Math.max(...xs) + PclGrafo.MARGEM - x,
      altura: Math.max(...ys) + PclGrafo.MARGEM - y,
    };
  }
}

customElements.define("pcl-grafo", PclGrafo);
