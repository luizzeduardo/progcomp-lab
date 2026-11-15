// <pcuff-busca-topicos> envolve a lista de tópicos feita no servidor e filtra os cards pelo atributo data-busca.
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
    this.insertAdjacentHTML("beforeend", html`<p class="nenhum text-body-secondary" hidden></p>`);

    this.querySelector("input").addEventListener("input", (evento) => this.#filtrar(evento.target.value));
  }

  // Mostra só os cards que combinam com o termo; seções sem nenhum card somem.
  #filtrar(termo) {
    const alvo = PcuffBuscaTopicos.#normalizar(termo.trim());
    for (const card of this.querySelectorAll("[data-busca]")) {
      card.hidden = !PcuffBuscaTopicos.#normalizar(card.dataset.busca).includes(alvo);
    }
    for (const secao of this.querySelectorAll("section")) {
      secao.hidden = !secao.querySelector("[data-busca]:not([hidden])");
    }

    const nenhum = this.querySelector(".nenhum");
    nenhum.hidden = Boolean(this.querySelector("[data-busca]:not([hidden])"));
    nenhum.textContent = `Nenhum tópico encontrado para "${termo.trim()}".`;
  }

  // Sem diferenciar maiúsculas nem acentos.
  static #normalizar(texto) {
    return texto.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  }
}

customElements.define("pcuff-busca-topicos", PcuffBuscaTopicos);
