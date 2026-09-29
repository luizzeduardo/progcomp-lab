const Topicos = {
  secoes: () => SITE.secoes,

  todos: () => SITE.secoes.flatMap((secao) => secao.topicos),

  buscar: (id) => Topicos.todos().find((topico) => topico.id === id) ?? null,

  atual: () => Topicos.buscar(Rotas.idTopicoAtual()),

  secaoDe: (topico) => SITE.secoes.find((secao) => secao.topicos.includes(topico)) ?? null,

  disponivel: (topico) => topico.status !== "em-breve",
};
