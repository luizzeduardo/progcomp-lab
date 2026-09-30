// <pcuff-card-topico topico="grafos"></pcuff-card-topico>
class PcuffCardTopico extends HTMLElement {
  connectedCallback() {
    const topico = Topicos.buscar(this.getAttribute("topico"));

    if (!topico) {
      console.warn(`pcuff-card-topico: tópico "${this.getAttribute("topico")}" não existe em dados/site.js.`);
      return;
    }

    const disponivel = Topicos.disponivel(topico);

    this.innerHTML = html`
      <div class="card h-100 ${disponivel ? "card-clicavel" : "em-breve"}">
        <div class="card-body">
          <pcuff-icone class="icone" nome="${topico.icone}"></pcuff-icone>
          <h4 class="h5 card-title">${disponivel ? this.#link(topico) : this.#emBreve(topico)}</h4>
          <p class="card-text text-body-secondary mb-0">${topico.resumo}</p>
        </div>
      </div>`;
  }

  // stretched-link faz o card inteiro ser clicável.
  #link(topico) {
    return html`
      <a class="stretched-link text-reset text-decoration-none" href="${Rotas.topico(topico)}">${topico.titulo}</a>`;
  }

  #emBreve(topico) {
    return html`${topico.titulo} <span class="badge text-bg-secondary align-middle">em breve</span>`;
  }
}

customElements.define("pcuff-card-topico", PcuffCardTopico);
