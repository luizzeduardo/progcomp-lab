// <pcl-icone nome="sun"></pcl-icone> - nomes disponíveis em dados/icones.js.
class PclIcone extends HTMLElement {
  connectedCallback() {
    const nome = this.getAttribute("nome");
    const desenho = ICONES[nome];

    if (!desenho) {
      console.warn(`pcl-icone: ícone "${nome}" não existe em dados/icones.js.`);
      return;
    }

    this.innerHTML = html`
      <svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">${htmlConfiavel(desenho)}</svg>`;
  }
}

customElements.define("pcl-icone", PclIcone);
