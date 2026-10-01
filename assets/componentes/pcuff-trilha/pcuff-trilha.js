// Etapas numeradas da trilha de estudo (SITE.trilha), cada uma levando à página do tópico.
// No celular, duas colunas só com número e título; o motivo aparece a partir de 576px.
class PcuffTrilha extends HTMLElement {
  connectedCallback() {
    this.innerHTML = html`
      <ol class="row g-3 list-unstyled mb-0">
        ${SITE.trilha.map((etapa, i) => this.#etapa(etapa, i + 1))}
      </ol>`;
  }

  #etapa({ topico: id, motivo }, numero) {
    const topico = Topicos.buscar(id);
    if (!topico) {
      console.warn(`pcuff-trilha: o tópico "${id}" da trilha não existe em dados/site.js.`);
      return "";
    }

    return html`
      <li class="col-6 col-lg-3">
        <a class="card card-clicavel h-100 text-reset text-decoration-none" href="${Rotas.topico(topico)}">
          <div class="card-body">
            <span class="numero" aria-hidden="true">${numero}</span>
            <h3 class="h6 mb-1">${topico.titulo}</h3>
            <p class="small text-body-secondary mb-0 d-none d-sm-block">${motivo}</p>
          </div>
        </a>
      </li>`;
  }
}

customElements.define("pcuff-trilha", PcuffTrilha);
