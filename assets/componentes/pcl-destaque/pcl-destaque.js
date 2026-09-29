// Topo da página inicial: apresentação do site ao lado do logo.
class PclDestaque extends HTMLElement {
  connectedCallback() {
    this.innerHTML = html`
      <div class="container py-5">
        <div class="row align-items-center g-5 py-lg-4">
          <div class="col-lg-6">
            <h1 class="display-4 fw-bold">${SITE.nome}</h1>
            <p class="lead">${SITE.slogan}</p>
            <p class="text-body-secondary">${SITE.descricao}</p>
            <div class="d-flex flex-wrap gap-2 mt-4">
              <a class="btn btn-primary btn-lg" href="#trilha">
                Começar a trilha <pcl-icone nome="arrow-right"></pcl-icone>
              </a>
              <a class="btn btn-outline-secondary btn-lg" href="#topicos">Ver todos os tópicos</a>
            </div>
          </div>
          <div class="col-lg-6 text-center">
            <pcl-logo></pcl-logo>
          </div>
        </div>
      </div>`;
  }
}

customElements.define("pcl-destaque", PclDestaque);
