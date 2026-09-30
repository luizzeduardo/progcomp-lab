// Envolve o conteúdo de uma página de tópico com cabeçalho, grid e sumário.
// O tópico vem do nome do arquivo: pages/grafos.html -> "grafos".
class PcuffPaginaTopico extends HTMLElement {
  #montada = false;

  connectedCallback() {
    if (this.#montada) return;
    this.#montada = true;

    const topico = Topicos.atual();
    if (!topico) {
      console.warn(`pcuff-pagina-topico: nenhum tópico de dados/site.js corresponde a ${location.pathname}.`);
      return;
    }

    document.title = `${topico.titulo} · ${SITE.nome}`;

    const conteudo = [...this.childNodes];

    this.innerHTML = html`
      <pcuff-cabecalho-topico topico="${topico.id}"></pcuff-cabecalho-topico>
      <div class="container py-4">
        <div class="row g-4">
          <aside class="col-lg-3 order-lg-2"></aside>
          <article id="conteudo" class="col-lg-9 order-lg-1"></article>
        </div>
      </div>`;

    this.querySelector("article").append(...conteudo);

    // O sumário entra por último porque é gerado a partir do conteúdo já posicionado.
    this.querySelector("aside").innerHTML = html`<pcuff-sumario alvo="#conteudo"></pcuff-sumario>`;
  }
}

customElements.define("pcuff-pagina-topico", PcuffPaginaTopico);
