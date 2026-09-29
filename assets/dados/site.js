// Cada tópico tem uma página em pages/<id>.html. Sem página ainda? Use status: "em-breve".
const SITE = {
  nome: "ProgComp Lab",
  slogan: "Algoritmos de programação competitiva, explicados passo a passo.",
  descricao:
    "Das estruturas básicas ao Aho-Corasick: explicações em português, código C++ testado e problemas para praticar em cada tópico.",

  secoes: [
    {
      id: "algoritmos",
      titulo: "Algoritmos",
      descricao: "As técnicas que mais aparecem em maratonas de programação.",
      topicos: [
        {
          id: "grafos",
          titulo: "Grafos",
          resumo: "Representação, BFS, DFS e caminhos mínimos.",
          icone: "diagram-3",
        },
        {
          id: "programacao-dinamica",
          titulo: "Programação Dinâmica",
          resumo: "Subproblemas, memoização e problemas clássicos.",
          icone: "grid-3x3-gap",
        },
        {
          id: "teoria-dos-numeros",
          titulo: "Teoria dos Números",
          resumo: "Aritmética modular, MDC, inverso e o Teorema Chinês do Resto.",
          icone: "calculator",
        },
        {
          id: "strings",
          titulo: "Strings",
          resumo: "Trie, KMP e o algoritmo de Aho-Corasick.",
          icone: "fonts",
        },
      ],
    },
    {
      id: "estruturas",
      titulo: "Estruturas de Dados",
      descricao: "Como organizar os dados para responder consultas rápido.",
      topicos: [
        {
          id: "estruturas-basicas",
          titulo: "Estruturas básicas",
          resumo: "Pilhas, filas, heaps, set e map e somas de prefixo.",
          icone: "stack",
        },
        {
          id: "arvore-de-fenwick",
          titulo: "Árvore de Fenwick",
          resumo: "Alterar valores e somar intervalos em O(log n).",
          icone: "bar-chart-steps",
        },
        {
          id: "union-find",
          titulo: "Union-Find",
          resumo: "Unir grupos e saber quem está junto, quase em O(1).",
          icone: "union",
        },
        {
          id: "sparse-table",
          titulo: "Sparse Table",
          resumo: "Mínimo de um intervalo em O(1), sem alterações.",
          icone: "table",
        },
      ],
    },
  ],
};
