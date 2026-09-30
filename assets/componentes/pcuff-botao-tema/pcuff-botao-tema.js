class PcuffBotaoTema extends HTMLElement {
  constructor() {
    super();
    this.addEventListener("click", () => {
      Tema.alternar();
      this.renderizar();
    });
  }

  connectedCallback() {
    this.renderizar();
  }

  renderizar() {
    const escuro = Tema.atual() === "escuro";
    const acao = escuro ? "Mudar para o tema claro" : "Mudar para o tema escuro"; // o botão só tem o ícone

    this.innerHTML = html`
      <button type="button" class="btn btn-outline-secondary" aria-label="${acao}" title="${acao}">
        <pcuff-icone class="fs-5" nome="${escuro ? "sun" : "moon-stars"}"></pcuff-icone>
      </button>`;
  }
}

customElements.define("pcuff-botao-tema", PcuffBotaoTema);
