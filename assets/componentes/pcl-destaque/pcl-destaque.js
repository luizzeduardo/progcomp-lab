// Topo da página inicial: apresentação do site e um grafo com a BFS animada.
class PclDestaque extends HTMLElement {
  static GRAFO = {
    vertices: "1:40,130 2:130,50 3:130,210 4:230,30 5:230,130 6:230,230 7:330,70 8:330,190 9:420,130",
    arestas: "1-2 1-3 2-4 2-5 3-5 3-6 4-7 5-7 5-8 6-8 7-9 8-9",
  };

  connectedCallback() {
    this.innerHTML = html`
      <div class="container py-5">
        <div class="row align-items-center g-5 py-lg-4">
          <div class="col-lg-6">
            <h1 class="display-4 fw-bold">${SITE.nome}</h1>
            <p class="lead">${SITE.slogan}</p>
            <p class="text-body-secondary">${SITE.descricao}</p>
            <div class="d-flex flex-wrap gap-2 mt-4">
              <a class="btn btn-primary btn-lg" href="#trilha">
                Começar a trilha <pcl-icone nome="arrow-right"></pcl-icone>
              </a>
              <a class="btn btn-outline-secondary btn-lg" href="#topicos">Ver todos os tópicos</a>
            </div>
          </div>
          <div class="col-lg-6">
            <pcl-grafo vertices="${PclDestaque.GRAFO.vertices}" arestas="${PclDestaque.GRAFO.arestas}" bfs="1"
              legenda="Busca em largura a partir do vértice 1: a cada passo, a próxima onda de vértices."></pcl-grafo>
          </div>
        </div>
      </div>`;
  }
}

customElements.define("pcl-destaque", PclDestaque);
