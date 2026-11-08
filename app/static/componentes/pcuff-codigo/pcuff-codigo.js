// <pcuff-codigo linguagem="C++"><script type="text/plain"> código aqui, sem escapar < e & </script></pcuff-codigo>
class PcuffCodigo extends HTMLElement {
  #codigo = null;

  constructor() {
    super();
    this.addEventListener("click", (evento) => {
      const botao = evento.target.closest(".copiar");
      if (botao) this.#copiar(botao);
    });
  }

  connectedCallback() {
    // O código-fonte é lido uma vez só: depois de renderizar, o <script> original não existe mais.
    this.#codigo ??= PcuffCodigo.#removerRecuo(this.querySelector('script[type="text/plain"]').textContent);

    this.innerHTML = html`
      <div class="barra">
        <span>${this.getAttribute("linguagem")}</span>
        <button type="button" class="btn btn-sm btn-link copiar">Copiar</button>
      </div>
      <pre><code>${this.#codigo}</code></pre>`;
  }

  async #copiar(botao) {
    try {
      await navigator.clipboard.writeText(this.#codigo);
      botao.textContent = "Copiado!";
    } catch {
      botao.textContent = "Não foi possível copiar";
    }
    setTimeout(() => (botao.textContent = "Copiar"), 2000);
  }

  static #removerRecuo(texto) {
    const linhas = texto.replace(/^\s*\n/, "").trimEnd().split("\n");
    const recuo = Math.min(...linhas.filter((linha) => linha.trim()).map((linha) => linha.search(/\S/)));
    return linhas.map((linha) => linha.slice(recuo)).join("\n");
  }
}

customElements.define("pcuff-codigo", PcuffCodigo);
