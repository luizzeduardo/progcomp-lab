class PcuffMenu extends HTMLElement {
  connectedCallback() {
    const atual = Topicos.atual();

    this.innerHTML = html`
      <nav class="navbar navbar-expand-lg bg-body-tertiary border-bottom" aria-label="Menu principal">
        <div class="container-fluid px-lg-4">
          <a class="navbar-brand fw-bold" href="${Rotas.inicio()}">
            <pcuff-logo variante="simbolo"></pcuff-logo> ${SITE.nome}
          </a>

          <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#menu-principal"
            aria-controls="menu-principal" aria-expanded="false" aria-label="Abrir menu">
            <span class="navbar-toggler-icon"></span>
          </button>

          <div class="collapse navbar-collapse" id="menu-principal">
            <ul class="navbar-nav me-auto">
              <li class="nav-item">
                <a class="nav-link ${Rotas.ehInicio() ? "active" : ""}" href="${Rotas.inicio()}"
                  aria-current="${Rotas.ehInicio() ? "page" : "false"}">Início</a>
              </li>
              ${Topicos.secoes().map((secao) => this.#dropdown(secao, atual))}
            </ul>
            <pcuff-botao-tema></pcuff-botao-tema>
          </div>
        </div>
      </nav>`;
  }

  #dropdown(secao, atual) {
    const ativa = secao.topicos.includes(atual);

    return html`
      <li class="nav-item dropdown">
        <button class="nav-link dropdown-toggle ${ativa ? "active" : ""}" type="button" data-bs-toggle="dropdown"
          aria-expanded="false">${secao.titulo}</button>
        <ul class="dropdown-menu">
          ${secao.topicos.map((topico) => this.#item(topico, atual))}
        </ul>
      </li>`;
  }

  #item(topico, atual) {
    const icone = html`<pcuff-icone nome="${topico.icone}"></pcuff-icone>`;

    if (!Topicos.disponivel(topico)) {
      return html`
        <li>
          <span class="dropdown-item disabled">
            ${icone} ${topico.titulo} <span class="badge text-bg-secondary ms-1">em breve</span>
          </span>
        </li>`;
    }

    const ativo = topico === atual;
    return html`
      <li>
        <a class="dropdown-item ${ativo ? "active" : ""}" href="${Rotas.topico(topico)}"
          aria-current="${ativo ? "page" : "false"}">${icone} ${topico.titulo}</a>
      </li>`;
  }
}

customElements.define("pcuff-menu", PcuffMenu);
