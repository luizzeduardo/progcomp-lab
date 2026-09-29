// <pcl-logo></pcl-logo> desenha o logo completo; <pcl-logo variante="simbolo"></pcl-logo>, só o círculo.
// As coordenadas vêm do desenho original do logo (imagem de 640 x 640 px).
class PclLogo extends HTMLElement {
  connectedCallback() {
    this.innerHTML = this.getAttribute("variante") === "simbolo" ? PclLogo.#simbolo() : PclLogo.#completo();
  }

  // Decorativo: quem usa o símbolo sozinho já mostra o nome do site ao lado.
  static #simbolo() {
    return html`<svg viewBox="60 206 216 216" aria-hidden="true">${PclLogo.#circulo()}</svg>`;
  }

  static #completo() {
    return html`
      <svg viewBox="60 206 526 216" role="img" aria-label="PCUFF">
        ${PclLogo.#circulo()}
        <text class="nome" x="299" y="369" textLength="283" lengthAdjust="spacingAndGlyphs">PCUFF</text>
      </svg>`;
  }

  // Círculo com o símbolo "{>" dentro.
  static #circulo() {
    return html`
      <circle class="circulo" cx="168" cy="314" r="105" />
      <path class="simbolo" d="M157 251.5 C140 251.5 133.5 256 133.5 268 V296 C133.5 306 128 314 118.5 314
        C128 314 133.5 322 133.5 332 V360 C133.5 372 140 376.5 157 376.5" />
      <polyline class="simbolo" points="187.8,269.8 226.5,314 187.8,358.2" />`;
  }
}

customElements.define("pcl-logo", PclLogo);
