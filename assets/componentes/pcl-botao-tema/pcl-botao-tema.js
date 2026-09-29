class PclBotaoTema extends HTMLElement {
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

    this.innerHTML = html`
      <button type="button" class="btn btn-outline-secondary btn-sm">
        <pcl-icone nome="${escuro ? "sun" : "moon-stars"}"></pcl-icone>
        ${escuro ? "Tema claro" : "Tema escuro"}
      </button>`;
  }
}

customElements.define("pcl-botao-tema", PclBotaoTema);
