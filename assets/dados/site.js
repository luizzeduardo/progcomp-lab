// Cada tópico tem uma página em pages/<id>.html. Sem página ainda? Use status: "em-breve".
// palavrasChave: termos extras que a busca da página inicial reconhece.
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
          palavrasChave: ["busca em largura", "busca em profundidade", "dijkstra", "floyd-warshall", "bipartido", "caminho mínimo", "componentes conexas"],
        },
        {
          id: "programacao-dinamica",
          titulo: "Programação Dinâmica",
          resumo: "Subproblemas, memoização e problemas clássicos.",
          icone: "grid-3x3-gap",
          palavrasChave: ["dp", "pd", "mochila", "knapsack", "lis", "lcs", "moedas", "fibonacci", "caminhos em grade"],
        },
        {
          id: "teoria-dos-numeros",
          titulo: "Teoria dos Números",
          resumo: "Aritmética modular, MDC, inverso e o Teorema Chinês do Resto.",
          icone: "calculator",
          palavrasChave: ["mmc", "euclides", "exponenciação rápida", "crivo", "primos", "tcr", "crt"],
        },
        {
          id: "strings",
          titulo: "Strings",
          resumo: "Trie, KMP e o algoritmo de Aho-Corasick.",
          icone: "fonts",
          palavrasChave: ["função prefixo", "busca de padrão", "texto"],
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
          palavrasChave: ["stack", "queue", "deque", "priority_queue", "multiset", "pilha monotônica"],
        },
        {
          id: "arvore-de-fenwick",
          titulo: "Árvore de Fenwick",
          resumo: "Alterar valores e somar intervalos em O(log n).",
          icone: "bar-chart-steps",
          palavrasChave: ["bit", "binary indexed tree", "soma de intervalo", "inversões"],
        },
        {
          id: "union-find",
          titulo: "Union-Find",
          resumo: "Unir grupos e saber quem está junto, quase em O(1).",
          icone: "union",
          palavrasChave: ["dsu", "disjoint set union", "kruskal", "árvore geradora mínima"],
        },
        {
          id: "sparse-table",
          titulo: "Sparse Table",
          resumo: "Mínimo de um intervalo em O(1), sem alterações.",
          icone: "table",
          palavrasChave: ["rmq", "range minimum query", "mínimo de intervalo"],
        },
      ],
    },
  ],

  // Ordem sugerida de estudo: cada etapa usa ideias das anteriores.
  trilha: [
    { topico: "estruturas-basicas", motivo: "As ferramentas do dia a dia: pilha, fila, set e map." },
    { topico: "grafos", motivo: "BFS e DFS aparecem em quase toda prova." },
    { topico: "programacao-dinamica", motivo: "A técnica mais cobrada nos problemas médios." },
    { topico: "teoria-dos-numeros", motivo: "Contas com módulo, inverso e Teorema Chinês do Resto." },
    { topico: "union-find", motivo: "Grupos que se juntam, e a base do algoritmo de Kruskal." },
    { topico: "arvore-de-fenwick", motivo: "Somas de intervalo com valores que mudam." },
    { topico: "sparse-table", motivo: "Mínimo de intervalo em O(1)." },
    { topico: "strings", motivo: "Busca de padrões, da trie ao Aho-Corasick." },
  ],
};
