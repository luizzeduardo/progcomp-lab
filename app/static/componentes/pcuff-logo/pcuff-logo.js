// <pcuff-logo></pcuff-logo> mostra o símbolo e o nome; <pcuff-logo variante="simbolo"></pcuff-logo>, só o símbolo.
// O tamanho segue o font-size de onde o logo é usado.
class PcuffLogo extends HTMLElement {
  connectedCallback() {
    this.innerHTML = this.getAttribute("variante") === "simbolo" ? PcuffLogo.#simbolo() : PcuffLogo.#completo();
  }

  static #completo() {
    return html`${PcuffLogo.#simbolo()}<span class="nome">PCUFF</span>`;
  }

  // Círculo com "{>" dentro. As coordenadas vêm do desenho original do logo (imagem de 640 x 640 px).
  // Decorativo: o nome do site sempre aparece em texto ao lado.
  static #simbolo() {
    return html`
      <svg viewBox="60 206 216 216" aria-hidden="true">
        <circle class="circulo" cx="168" cy="314" r="105" />
        <path class="simbolo" d="M157 251.5 C140 251.5 133.5 256 133.5 268 V296 C133.5 306 128 314 118.5 314
          C128 314 133.5 322 133.5 332 V360 C133.5 372 140 376.5 157 376.5" />
        <polyline class="simbolo" points="187.8,269.8 226.5,314 187.8,358.2" />
      </svg>`;
  }
}

customElements.define("pcuff-logo", PcuffLogo);
