// <pcuff-icone nome="sun"></pcuff-icone> - nomes disponíveis em dados/icones.js.
class PcuffIcone extends HTMLElement {
  connectedCallback() {
    const nome = this.getAttribute("nome");
    const desenho = ICONES[nome];

    if (!desenho) {
      console.warn(`pcuff-icone: ícone "${nome}" não existe em dados/icones.js.`);
      return;
    }

    this.innerHTML = html`
      <svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">${htmlConfiavel(desenho)}</svg>`;
  }
}

customElements.define("pcuff-icone", PcuffIcone);
