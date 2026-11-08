// <pcuff-referencias> envolve as listas de referências da página e acrescenta a frase de abertura
// e, quando algum link é do cp-algorithms, o aviso da licença dele.
class PcuffReferencias extends HTMLElement {
  #montada = false;

  connectedCallback() {
    if (this.#montada) return;
    this.#montada = true;

    const material =
      this.querySelectorAll("li").length === 1
        ? "no material abaixo (em inglês), que vale"
        : "nos materiais abaixo (em inglês), que valem";
    this.insertAdjacentHTML(
      "afterbegin",
      html`<p>Esta página foi escrita com base ${material} a leitura para se aprofundar.</p>`
    );

    if (this.querySelector('a[href*="cp-algorithms.com"]')) {
      this.insertAdjacentHTML("beforeend", PcuffReferencias.#licenca());
    }
  }

  static #licenca() {
    return html`
      <p class="small text-body-secondary">
        O conteúdo do cp-algorithms é distribuído sob a licença
        <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener">CC BY-SA 4.0</a>.
      </p>`;
  }
}

customElements.define("pcuff-referencias", PcuffReferencias);
