// Topo da página inicial: apresentação do site ao lado do logo.
class PcuffDestaque extends HTMLElement {
  connectedCallback() {
    this.innerHTML = html`
      <div class="container py-5">
        <div class="row align-items-center g-4 g-lg-5 py-lg-4">
          <div class="col-lg-6">
            <h1 class="display-4 fw-bold">${SITE.nome}</h1>
            <p class="lead">${SITE.slogan}</p>
            <div class="d-flex flex-wrap gap-2 mt-4">
              <a class="btn btn-primary btn-lg" href="#topicos">
                Ver todos os tópicos <pcuff-icone nome="arrow-right"></pcuff-icone>
              </a>
              <a class="btn btn-outline-secondary btn-lg" href="#trilha">Começar a trilha</a>
            </div>
          </div>
          <div class="col-lg-6 text-center">
            <pcuff-logo></pcuff-logo>
          </div>
        </div>
      </div>`;
  }
}

customElements.define("pcuff-destaque", PcuffDestaque);
