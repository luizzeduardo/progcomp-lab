// <pcuff-busca-topicos> envolve a lista de tópicos feita no servidor e filtra os cards pelo atributo data-busca.
// Os subtópicos de cada card (data-busca-subtopico) só aparecem quando combinam com a busca.
class PcuffBuscaTopicos extends HTMLElement {
  // Easter egg: estas palavras na busca levam à tela dos balões, que não tem link em lugar nenhum.
  static PALAVRAS_SECRETAS = ["accepted", "balao", "baloes"];
  static TELA_SECRETA = "/baloes";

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

    this.querySelector("input").addEventListener("input", (evento) => this.#buscar(evento.target.value));
  }

  #buscar(termo) {
    if (PcuffBuscaTopicos.PALAVRAS_SECRETAS.includes(PcuffBuscaTopicos.#normalizar(termo.trim()))) {
      this.querySelector("input").value = ""; // ao voltar dos balões, a busca e os cards estão como antes
      this.#filtrar("");
      location.assign(PcuffBuscaTopicos.TELA_SECRETA);
      return;
    }
    this.#filtrar(termo);
  }

  // Mostra só os cards que combinam com o termo ou que têm um subtópico que combina; seções sem card somem.
  #filtrar(termo) {
    const alvo = PcuffBuscaTopicos.#normalizar(termo.trim());
    const combina = (texto) => PcuffBuscaTopicos.#normalizar(texto).includes(alvo);
    for (const card of this.querySelectorAll("[data-busca]")) {
      let algumSubtopico = false;
      for (const subtopico of card.querySelectorAll("[data-busca-subtopico]")) {
        subtopico.hidden = !alvo || !combina(subtopico.dataset.buscaSubtopico);
        algumSubtopico ||= !subtopico.hidden;
      }
      card.querySelector(".subtopicos")?.toggleAttribute("hidden", !algumSubtopico);
      card.hidden = !combina(card.dataset.busca) && !algumSubtopico;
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
