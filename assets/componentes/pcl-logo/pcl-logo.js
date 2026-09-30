// <pcl-logo></pcl-logo> - o símbolo do PCUFF: círculo com "{>" dentro.
// As coordenadas vêm do desenho original do logo (imagem de 640 x 640 px).
// Decorativo: onde ele aparece, o nome do site já está escrito ao lado.
class PclLogo extends HTMLElement {
  connectedCallback() {
    this.innerHTML = html`
      <svg viewBox="60 206 216 216" aria-hidden="true">
        <circle class="circulo" cx="168" cy="314" r="105" />
        <path class="simbolo" d="M157 251.5 C140 251.5 133.5 256 133.5 268 V296 C133.5 306 128 314 118.5 314
          C128 314 133.5 322 133.5 332 V360 C133.5 372 140 376.5 157 376.5" />
        <polyline class="simbolo" points="187.8,269.8 226.5,314 187.8,358.2" />
      </svg>`;
  }
}

customElements.define("pcl-logo", PclLogo);
