// Único script das páginas. Sem import/export porque o navegador bloqueia módulos em file://.
const RAIZ = new URL("..", document.currentScript.src).href;

(() => {
  const BIBLIOTECAS = ["vendor/bootstrap/js/bootstrap.bundle.min.js"];
  const BASE = ["assets/base/html.js"];
  const DADOS = ["assets/dados/site.js", "assets/dados/icones.js"];
  const SERVICOS = ["assets/servicos/rotas.js", "assets/servicos/topicos.js", "assets/servicos/ancora.js"];
  const AUXILIARES = [
    "assets/componentes/pcuff-grafo/animacao-bfs.js",
    "assets/componentes/pcuff-grafo/arrastar-vertices.js",
  ];

  const COMPONENTES = [
    "pcuff-icone",
    "pcuff-logo",
    "pcuff-botao-tema",
    "pcuff-menu",
    "pcuff-destaque",
    "pcuff-trilha",
    "pcuff-busca-topicos",
    "pcuff-lista-secoes",
    "pcuff-card-topico",
    "pcuff-pagina-topico",
    "pcuff-cabecalho-topico",
    "pcuff-sumario",
    "pcuff-navegacao-trilha",
    "pcuff-codigo",
    "pcuff-grafo",
    "pcuff-referencias",
  ];

  const carregar = (caminho) => {
    const script = document.createElement("script");
    script.src = RAIZ + caminho;
    script.async = false; // executa na ordem da lista
    script.onerror = () => console.error(`carregador.js: falha ao carregar ${caminho}`);
    document.body.append(script);
  };

  [
    ...BIBLIOTECAS,
    ...BASE,
    ...DADOS,
    ...SERVICOS,
    ...AUXILIARES,
    ...COMPONENTES.map((nome) => `assets/componentes/${nome}/${nome}.js`),
  ].forEach(carregar);
})();
