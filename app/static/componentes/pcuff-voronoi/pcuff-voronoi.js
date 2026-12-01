// <pcuff-voronoi pontos="A:60,60 B:170,40" largura="320" altura="220" legenda="..."></pcuff-voronoi>
// Desenha o diagrama de Voronoi dos pontos no retângulo largura x altura. Os pontos podem ser arrastados.
class PcuffVoronoi extends HTMLElement {
  static RAIO = 14;

  #pontos = new Map(); // nome -> { x, y }
  #largura = 0;
  #altura = 0;

  connectedCallback() {
    this.#pontos = this.#lerPontos();
    if (this.#pontos.size === 0) {
      console.warn("pcuff-voronoi: o atributo pontos está vazio.");
      return;
    }
    this.#largura = Number(this.getAttribute("largura") ?? 320);
    this.#altura = Number(this.getAttribute("altura") ?? 220);
    const legenda = this.getAttribute("legenda") ?? "";

    // A margem de 1 deixa a borda do retângulo aparecer inteira.
    this.innerHTML = html`
      <figure class="text-center my-4">
        <svg viewBox="-1 -1 ${this.#largura + 2} ${this.#altura + 2}" width="${this.#largura + 2}"
          height="${this.#altura + 2}" role="img" aria-label="${legenda || "Diagrama de Voronoi"}">
          ${[...this.#pontos.keys()].map((nome) => html`<polygon class="celula" data-celula="${nome}" />`)}
          ${[...this.#pontos].map(([nome, { x, y }]) => html`
            <circle class="vertice" data-vertice="${nome}" cx="${x}" cy="${y}" r="${PcuffVoronoi.RAIO}" />
            <text class="rotulo" data-vertice="${nome}" x="${x}" y="${y}">${nome}</text>`)}
        </svg>
        ${legenda && html`<figcaption class="figure-caption mt-2">${legenda}</figcaption>`}
      </figure>`;

    this.#desenharCelulas();
    new ArrastarVertices(this, PcuffVoronoi.RAIO).ativar();
    this.querySelector("svg").addEventListener("lostpointercapture", () => this.#destacar(null));
  }

  // Chamado pelo ArrastarVertices: move o ponto e refaz as células.
  moverVertice(nome, x, y) {
    this.#pontos.set(nome, { x, y });
    for (const elemento of this.querySelectorAll(`[data-vertice="${CSS.escape(nome)}"]`)) {
      elemento.setAttribute(elemento.tagName === "circle" ? "cx" : "x", x);
      elemento.setAttribute(elemento.tagName === "circle" ? "cy" : "y", y);
    }
    this.#desenharCelulas();
    this.#destacar(nome);
  }

  #desenharCelulas() {
    const pontos = [...this.#pontos.values()];
    [...this.#pontos.keys()].forEach((nome, i) => {
      const celula = PcuffVoronoi.celula(pontos, i, this.#largura, this.#altura);
      this.#poligono(nome).setAttribute("points", celula.map(({ x, y }) => `${x},${y}`).join(" "));
    });
  }

  #destacar(nome) {
    for (const poligono of this.querySelectorAll(".celula")) {
      poligono.classList.toggle("ativa", poligono.dataset.celula === nome);
    }
  }

  #poligono(nome) {
    return this.querySelector(`[data-celula="${CSS.escape(nome)}"]`);
  }

  // O mesmo algoritmo do C++ da página: começa no retângulo e corta pela mediatriz de cada outro ponto.
  static celula(pontos, i, largura, altura) {
    let celula = [{ x: 0, y: 0 }, { x: largura, y: 0 }, { x: largura, y: altura }, { x: 0, y: altura }];
    pontos.forEach((outro, j) => {
      if (j === i) return;
      const meio = { x: (pontos[i].x + outro.x) / 2, y: (pontos[i].y + outro.y) / 2 };
      const d = { x: outro.x - pontos[i].x, y: outro.y - pontos[i].y };
      celula = PcuffVoronoi.#cortar(celula, meio, d);
    });
    return celula;
  }

  static #cortar(poligono, meio, d) {
    const lado = ({ x, y }) => (x - meio.x) * d.x + (y - meio.y) * d.y;
    const resultado = [];
    poligono.forEach((a, k) => {
      const b = poligono[(k + 1) % poligono.length];
      const [fa, fb] = [lado(a), lado(b)];
      if (fa <= 0) resultado.push(a);
      if ((fa < 0 && fb > 0) || (fa > 0 && fb < 0)) {
        const t = fa / (fa - fb);
        resultado.push({ x: a.x + t * (b.x - a.x), y: a.y + t * (b.y - a.y) });
      }
    });
    return resultado;
  }

  #lerPontos() {
    const pontos = new Map();
    const itens = (this.getAttribute("pontos") ?? "").trim().split(/\s+/).filter(Boolean);
    for (const item of itens) {
      const [nome, posicao] = item.split(":");
      const [x, y] = posicao.split(",").map(Number);
      pontos.set(nome, { x, y });
    }
    return pontos;
  }
}

customElements.define("pcuff-voronoi", PcuffVoronoi);
