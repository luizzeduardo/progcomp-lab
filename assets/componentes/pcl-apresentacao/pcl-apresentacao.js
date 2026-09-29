class PclApresentacao extends HTMLElement {
  connectedCallback() {
    this.innerHTML = html`
      <h1 class="display-5 fw-bold">${SITE.nome}</h1>
      <p class="lead text-body-secondary mb-5">${SITE.slogan}</p>`;
  }
}

customElements.define("pcl-apresentacao", PclApresentacao);
