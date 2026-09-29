class PclListaSecoes extends HTMLElement {
  connectedCallback() {
    this.innerHTML = html`${Topicos.secoes().map((secao) => this.#secao(secao))}`;
  }

  #secao(secao) {
    return html`
      <section class="mb-5" id="${secao.id}">
        <h2 class="h3 mb-1">${secao.titulo}</h2>
        <p class="text-body-secondary mb-3">${secao.descricao}</p>
        <div class="row g-3">
          ${secao.topicos.map(
            (topico) => html`
              <div class="col-12 col-sm-6 col-lg-4">
                <pcl-card-topico topico="${topico.id}"></pcl-card-topico>
              </div>`
          )}
        </div>
      </section>`;
  }
}

customElements.define("pcl-lista-secoes", PclListaSecoes);
