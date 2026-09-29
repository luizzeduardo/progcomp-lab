class PclRodape extends HTMLElement {
  connectedCallback() {
    this.innerHTML = html`
      <footer class="border-top py-4 mt-5 bg-body-tertiary">
        <div class="container-fluid px-lg-4 small text-body-secondary">${SITE.nome} - ${SITE.slogan}</div>
      </footer>`;
  }
}

customElements.define("pcl-rodape", PclRodape);
