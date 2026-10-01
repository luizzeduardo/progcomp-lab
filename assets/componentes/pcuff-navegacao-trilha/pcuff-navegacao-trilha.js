// <pcuff-navegacao-trilha topico="grafos"> - links para a etapa anterior e a próxima da trilha de estudo.
class PcuffNavegacaoTrilha extends HTMLElement {
  connectedCallback() {
    const etapas = SITE.trilha.map(({ topico }) => Topicos.buscar(topico)).filter((t) => t && Topicos.disponivel(t));
    const i = etapas.findIndex((topico) => topico.id === this.getAttribute("topico"));
    if (i < 0) return;

    const anterior = etapas[i - 1];
    const proximo = etapas[i + 1];

    this.innerHTML = html`
      <nav class="row g-3" aria-label="Trilha de estudo">
        <div class="col-md-6">${anterior && this.#link(anterior, "Anterior na trilha", "anterior")}</div>
        <div class="col-md-6">${proximo && this.#link(proximo, "Próximo na trilha", "proximo")}</div>
      </nav>`;
  }

  #link(topico, rotulo, sentido) {
    const seta = html`<pcuff-icone nome="${sentido === "anterior" ? "arrow-left" : "arrow-right"}"></pcuff-icone>`;

    return html`
      <a class="card card-clicavel h-100 text-reset text-decoration-none" href="${Rotas.topico(topico)}">
        <div class="card-body ${sentido === "proximo" ? "text-md-end" : ""}">
          <span class="d-block small text-uppercase fw-semibold text-body-secondary">${rotulo}</span>
          <span class="d-block h5 mb-0 mt-1">
            ${sentido === "anterior" && seta} ${topico.titulo} ${sentido === "proximo" && seta}
          </span>
        </div>
      </a>`;
  }
}

customElements.define("pcuff-navegacao-trilha", PcuffNavegacaoTrilha);
