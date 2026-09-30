// <pcl-busca-topicos><pcl-lista-secoes></pcl-lista-secoes></pcl-busca-topicos>
// Caixa de busca que filtra a lista de tópicos que ela envolve.
class PclBuscaTopicos extends HTMLElement {
  #montada = false;

  connectedCallback() {
    if (this.#montada) return;
    this.#montada = true;

    this.insertAdjacentHTML(
      "afterbegin",
      html`
        <div class="input-group input-group-lg mb-4">
          <span class="input-group-text"><pcl-icone nome="search"></pcl-icone></span>
          <input class="form-control" type="search" placeholder="Buscar um assunto: dijkstra, segment tree, fft..."
            aria-label="Buscar tópicos" />
        </div>`
    );

    this.querySelector("input").addEventListener("input", (evento) => {
      this.querySelector("pcl-lista-secoes").filtrar(evento.target.value);
    });
  }
}

customElements.define("pcl-busca-topicos", PclBuscaTopicos);
