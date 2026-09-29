// <pcl-cabecalho-topico topico="grafos"></pcl-cabecalho-topico>
class PclCabecalhoTopico extends HTMLElement {
  connectedCallback() {
    const topico = Topicos.buscar(this.getAttribute("topico"));
    const secao = Topicos.secaoDe(topico);

    this.innerHTML = html`
      <header class="border-bottom">
        <div class="container py-4 py-lg-5">
          <nav aria-label="Caminho">
            <ol class="breadcrumb mb-3">
              <li class="breadcrumb-item"><a href="${Rotas.inicio()}">Início</a></li>
              <li class="breadcrumb-item"><a href="${Rotas.secao(secao)}">${secao.titulo}</a></li>
              <li class="breadcrumb-item active" aria-current="page">${topico.titulo}</li>
            </ol>
          </nav>
          <h1 class="display-5 fw-bold mb-2">
            <pcl-icone class="icone" nome="${topico.icone}"></pcl-icone>
            ${topico.titulo}
          </h1>
          <p class="lead text-body-secondary mb-0">${topico.resumo}</p>
        </div>
      </header>`;
  }
}

customElements.define("pcl-cabecalho-topico", PclCabecalhoTopico);
