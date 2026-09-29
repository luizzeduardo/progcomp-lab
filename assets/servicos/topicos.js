const Topicos = {
  secoes: () => SITE.secoes,

  todos: () => SITE.secoes.flatMap((secao) => secao.topicos),

  buscar: (id) => Topicos.todos().find((topico) => topico.id === id) ?? null,

  atual: () => Topicos.buscar(Rotas.idTopicoAtual()),

  secaoDe: (topico) => SITE.secoes.find((secao) => secao.topicos.includes(topico)) ?? null,

  disponivel: (topico) => topico.status !== "em-breve",

  // Busca sem diferenciar maiúsculas nem acentos, no título, no resumo e nas palavras-chave.
  combina(topico, termo) {
    const normalizar = (texto) => texto.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
    const alvo = [topico.titulo, topico.resumo, ...(topico.palavrasChave ?? [])].join(" ");
    return normalizar(alvo).includes(normalizar(termo.trim()));
  },
};
