// <pcuff-atividade> - balão com os avanços do dia sob o ponteiro ou escolhido pelas setas; abre rolado até hoje.
class PcuffAtividade extends HTMLElement {
  #dias = [];
  #atual = -1;

  connectedCallback() {
    if (this.#dias.length) return;
    this.#dias = [...this.querySelectorAll(".dias .dia")];

    const rolagem = this.querySelector(".rolagem");
    rolagem.scrollLeft = rolagem.scrollWidth;

    const grade = this.querySelector(".dias");
    grade.addEventListener("pointermove", (evento) => this.#mostrar(this.#indiceEm(evento, grade)));
    grade.addEventListener("pointerleave", () => this.#esconder());
    rolagem.addEventListener("focus", () => this.#mostrar(this.#atual >= 0 ? this.#atual : this.#ultimo(), true));
    rolagem.addEventListener("blur", () => this.#esconder());
    rolagem.addEventListener("keydown", (evento) => this.#teclado(evento));
  }

  // Cada dia ocupa também o espaço até o vizinho, então o ponteiro nunca cai "entre" dois quadrados.
  #indiceEm(evento, grade) {
    const caixa = grade.getBoundingClientRect();
    const passo = this.#dias[1].getBoundingClientRect().top - this.#dias[0].getBoundingClientRect().top;
    const coluna = Math.floor((evento.clientX - caixa.left) / passo);
    const linha = Math.min(6, Math.floor((evento.clientY - caixa.top) / passo));
    return coluna * 7 + linha;
  }

  #teclado(evento) {
    const passos = { ArrowUp: -1, ArrowDown: 1, ArrowLeft: -7, ArrowRight: 7 };
    let destino;
    if (evento.key in passos) destino = this.#atual + passos[evento.key];
    else if (evento.key === "Home") destino = 0;
    else if (evento.key === "End") destino = this.#ultimo();
    else return;

    evento.preventDefault();
    if (this.#temDados(destino)) this.#mostrar(destino, true);
  }

  #mostrar(indice, peloTeclado = false) {
    if (!this.#temDados(indice)) {
      this.#esconder();
      return;
    }
    this.#dias[this.#atual]?.classList.remove("atual");
    this.#atual = indice;

    const dia = this.#dias[indice];
    dia.classList.add("atual");
    if (peloTeclado) dia.scrollIntoView({ block: "nearest", inline: "nearest" });

    const problemas = Number(dia.dataset.problemas);
    const topicos = Number(dia.dataset.topicos);
    const linhaProblemas = `${problemas} ${problemas === 1 ? "problema resolvido" : "problemas resolvidos"}`;
    const linhaTopicos = `${topicos} ${topicos === 1 ? "tópico marcado" : "tópicos marcados"} como praticando / concluído`;
    const dica = this.querySelector(".dica");
    dica.querySelector("strong").textContent = dia.dataset.data;
    dica.querySelector(".problemas").textContent = linhaProblemas;
    dica.querySelector(".topicos").textContent = linhaTopicos;
    dica.hidden = false;
    if (peloTeclado) {
      this.querySelector(".anuncio").textContent = `${dia.dataset.data}: ${linhaProblemas}, ${linhaTopicos}`;
    }

    // Centraliza o balão em cima do dia, sem deixar que ele saia pelas laterais do gráfico.
    const caixa = this.getBoundingClientRect();
    const alvo = dia.getBoundingClientRect();
    const metade = dica.offsetWidth / 2;
    const centro = alvo.left + alvo.width / 2 - caixa.left;
    dica.style.left = `${Math.min(Math.max(centro, metade), caixa.width - metade)}px`;
    dica.style.top = `${alvo.top - caixa.top}px`;
  }

  #esconder() {
    this.#dias[this.#atual]?.classList.remove("atual");
    this.querySelector(".dica").hidden = true;
  }

  #temDados(indice) {
    return this.#dias[indice]?.dataset.data !== undefined;
  }

  #ultimo() {
    return this.#dias.findLastIndex((dia) => dia.dataset.data !== undefined);
  }
}

customElements.define("pcuff-atividade", PcuffAtividade);
