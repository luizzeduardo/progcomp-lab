const Rotas = {
  inicio: () => `${RAIZ}index.html`,

  topico: (topico) => `${RAIZ}pages/${topico.id}.html`,

  secao: (secao) => `${RAIZ}index.html#${secao.id}`,

  ehInicio: () => /\/(index\.html)?$/.test(location.pathname),

  idTopicoAtual: () => location.pathname.match(/\/pages\/([^/]+)\.html$/)?.[1] ?? null,
};
