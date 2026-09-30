class PcuffListaSecoes extends HTMLElement {
  connectedCallback() {
    this.filtrar("");
  }

  // Mostra só os tópicos que combinam com o termo; seções sem nenhum tópico somem.
  filtrar(termo) {
    const secoes = Topicos.secoes()
      .map((secao) => ({ secao, topicos: secao.topicos.filter((topico) => Topicos.combina(topico, termo)) }))
      .filter(({ topicos }) => topicos.length > 0);

    this.innerHTML =
      secoes.length > 0
        ? html`${secoes.map(({ secao, topicos }) => this.#secao(secao, topicos))}`
        : html`<p class="text-body-secondary">Nenhum tópico encontrado para "${termo.trim()}".</p>`;
  }

  #secao(secao, topicos) {
    return html`
      <section class="mb-5" id="${secao.id}">
        <h3 class="h4 mb-1">${secao.titulo}</h3>
        <p class="text-body-secondary mb-3">${secao.descricao}</p>
        <div class="row g-3">
          ${topicos.map(
            (topico) => html`
              <div class="col-12 col-sm-6 col-lg-3">
                <pcuff-card-topico topico="${topico.id}"></pcuff-card-topico>
              </div>`
          )}
        </div>
      </section>`;
  }
}

customElements.define("pcuff-lista-secoes", PcuffListaSecoes);
