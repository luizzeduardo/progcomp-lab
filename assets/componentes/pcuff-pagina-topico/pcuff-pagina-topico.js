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

    const artigo = this.querySelector("article");
    artigo.append(...conteudo);

    // A última seção e a navegação da trilha ficam juntas num bloco com altura mínima.
    const fim = document.createElement("div");
    fim.className = "fim-do-topico";
    fim.append(...artigo.querySelectorAll(":scope > section:last-of-type"));
    fim.insertAdjacentHTML("beforeend", html`<pcuff-navegacao-trilha topico="${topico.id}"></pcuff-navegacao-trilha>`);
    artigo.append(fim);

    // O sumário entra por último porque é gerado a partir do conteúdo já posicionado.
    this.querySelector("aside").innerHTML = html`<pcuff-sumario alvo="#conteudo"></pcuff-sumario>`;
  }
}

customElements.define("pcuff-pagina-topico", PcuffPaginaTopico);
