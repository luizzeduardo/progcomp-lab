// <pcuff-sumario alvo="#conteudo"> - um link para cada <section id> do alvo, com o texto do <h2> dela.
class PcuffSumario extends HTMLElement {
  connectedCallback() {
    const secoes = [...document.querySelectorAll(`${this.getAttribute("alvo")} section[id]`)];
    if (secoes.length === 0) return;

    this.innerHTML = html`
      <nav aria-label="Nesta página">
        <button class="btn btn-outline-secondary btn-sm w-100 d-lg-none" type="button" data-bs-toggle="collapse"
          data-bs-target="#sumario-lista" aria-expanded="false" aria-controls="sumario-lista">Nesta página</button>

        <div class="collapse d-lg-block" id="sumario-lista">
          <p class="titulo d-none d-lg-block">Nesta página</p>
          <ul class="list-unstyled mb-0 mt-3 mt-lg-0">
            ${secoes.map((secao) => this.#item(secao))}
          </ul>
        </div>
      </nav>`;

    // ScrollSpy do Bootstrap: marca com .active o link da seção que está no topo da tela
    const raiz = getComputedStyle(document.documentElement);
    const alturaMenu = parseFloat(raiz.getPropertyValue("--altura-menu")) * parseFloat(raiz.fontSize); // rem -> px
    bootstrap.ScrollSpy.getOrCreateInstance(document.body, {
      target: this.querySelector("nav"),
      rootMargin: `-${alturaMenu}px 0px -65%`,
      threshold: [0, 0.1, 0.5, 1],
    });
  }

  #item(secao) {
    return html`<li><a href="#${secao.id}">${secao.querySelector("h2").textContent}</a></li>`;
  }
}

customElements.define("pcuff-sumario", PcuffSumario);
