// <pcuff-busca-topicos><pcuff-lista-secoes></pcuff-lista-secoes></pcuff-busca-topicos>
// Caixa de busca que filtra a lista de tópicos que ela envolve.
class PcuffBuscaTopicos extends HTMLElement {
  #montada = false;

  connectedCallback() {
    if (this.#montada) return;
    this.#montada = true;

    this.insertAdjacentHTML(
      "afterbegin",
      html`
        <div class="input-group input-group-lg mb-4">
          <span class="input-group-text"><pcuff-icone nome="search"></pcuff-icone></span>
          <input class="form-control" type="search" placeholder="Buscar um assunto: dijkstra, segment tree, fft..."
            aria-label="Buscar tópicos" />
        </div>`
    );

    this.querySelector("input").addEventListener("input", (evento) => {
      this.querySelector("pcuff-lista-secoes").filtrar(evento.target.value);
    });
  }
}

customElements.define("pcuff-busca-topicos", PcuffBuscaTopicos);
