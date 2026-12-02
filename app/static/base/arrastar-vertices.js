// Deixa arrastar com o mouse ou o dedo os vértices de um <pcuff-grafo> ou os pontos de um <pcuff-voronoi>.
// O componente redesenha o resto em moverVertice(nome, x, y).
class ArrastarVertices {
  #componente;
  #svg;
  #raio;
  #arrastado = null; // { nome, ponteiro }

  constructor(componente, raio) {
    this.#componente = componente;
    this.#svg = componente.querySelector("svg");
    this.#raio = raio;
  }

  ativar() {
    this.#svg.classList.add("arrastavel");
    this.#svg.addEventListener("pointerdown", (evento) => this.#pegar(evento));
    this.#svg.addEventListener("pointermove", (evento) => this.#mover(evento));
    this.#svg.addEventListener("lostpointercapture", () => this.#soltar());
  }

  #pegar(evento) {
    const vertice = evento.target.closest("[data-vertice]");
    if (!vertice || this.#arrastado || evento.button !== 0) return;
    evento.preventDefault(); // não seleciona o texto do rótulo
    this.#svg.setPointerCapture(evento.pointerId);
    this.#arrastado = { nome: vertice.dataset.vertice, ponteiro: evento.pointerId };
    this.#svg.classList.add("arrastando");
  }

  #mover(evento) {
    if (evento.pointerId !== this.#arrastado?.ponteiro) return;
    const { x, y } = this.#pontoNoDesenho(evento);
    this.#componente.moverVertice(this.#arrastado.nome, x, y);
  }

  #soltar() {
    this.#arrastado = null;
    this.#svg.classList.remove("arrastando");
  }

  // Posição do ponteiro nas coordenadas do desenho (viewBox), sem deixar o vértice sair da figura.
  #pontoNoDesenho(evento) {
    const p = new DOMPoint(evento.clientX, evento.clientY).matrixTransform(this.#svg.getScreenCTM().inverse());
    const { x, y, width, height } = this.#svg.viewBox.baseVal;
    const limitar = (valor, minimo, maximo) => Math.min(Math.max(valor, minimo), maximo);
    return {
      x: limitar(p.x, x + this.#raio, x + width - this.#raio),
      y: limitar(p.y, y + this.#raio, y + height - this.#raio),
    };
  }
}
