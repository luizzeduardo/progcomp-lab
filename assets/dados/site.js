// Cada tópico tem uma página em pages/<id>.html. Sem página ainda? Use status: "em-breve".
// Nomes de técnicas em inglês; palavrasChave guarda os nomes em português, que a busca também reconhece.
const SITE = {
  nome: "Guia PCUFF",
  slogan: "Guia de Estudos da Equipe de Programação Competitiva da UFF",

  secoes: [
    {
      id: "algoritmos",
      titulo: "Algoritmos",
      descricao: "As técnicas que mais aparecem em maratonas de programação.",
      topicos: [
        {
          id: "busca-binaria",
          titulo: "Binary Search",
          resumo: "Buscas em O(log n) em vetores ordenados e na resposta.",
          icone: "arrows-collapse",
          palavrasChave: ["busca binária", "lower_bound", "upper_bound", "busca na resposta", "bissecção"],
        },
        {
          id: "dois-ponteiros",
          titulo: "Two Pointers e Sliding Window",
          resumo: "Duas posições percorrendo o vetor: O(n) no lugar de O(n²).",
          icone: "arrow-left-right",
          palavrasChave: ["dois ponteiros", "janela deslizante", "mínimo da janela", "deque"],
        },
        {
          id: "algoritmos-gulosos",
          titulo: "Greedy",
          resumo: "Escolhas locais que dão a resposta ótima, e como provar que funcionam.",
          icone: "coin",
          palavrasChave: ["guloso", "algoritmos gulosos", "exchange argument", "activity selection", "scheduling", "mediana"],
        },
        {
          id: "grafos",
          titulo: "Grafos",
          resumo: "BFS, DFS, Dijkstra e Floyd-Warshall.",
          icone: "diagram-3",
          palavrasChave: ["busca em largura", "busca em profundidade", "bipartido", "caminho mínimo", "componentes conexas"],
        },
        {
          id: "programacao-dinamica",
          titulo: "Dynamic Programming",
          resumo: "Memoization, Knapsack, LIS, Kadane e outros clássicos.",
          icone: "grid-3x3-gap",
          palavrasChave: ["programação dinâmica", "dp", "pd", "memoização", "mochila", "soma máxima", "subarray", "lcs", "moedas", "fibonacci", "caminhos em grade"],
        },
        {
          id: "strings",
          titulo: "Strings",
          resumo: "Trie, KMP e Aho-Corasick.",
          icone: "fonts",
          palavrasChave: ["função prefixo", "prefix function", "busca de padrão", "pattern matching", "texto"],
        },
      ],
    },
    {
      id: "matematica",
      titulo: "Matemática",
      descricao: "Números, primos, polinômios e geometria.",
      topicos: [
        {
          id: "teoria-dos-numeros",
          titulo: "Teoria dos Números",
          resumo: "Binary Exponentiation, Sieve of Eratosthenes, Extended Euclid e Chinese Remainder Theorem.",
          icone: "calculator",
          palavrasChave: ["aritmética modular", "exponenciação rápida", "crivo", "eratóstenes", "primos", "mdc", "mmc", "gcd", "euclides", "inverso modular", "diofantina", "diophantine", "teorema chinês do resto", "tcr", "crt"],
        },
        {
          id: "primalidade-e-fatoracao",
          titulo: "Primalidade e Fatoração",
          resumo: "Fermat's Little Theorem, Miller-Rabin, Floyd's Cycle-Finding e Pollard's Rho.",
          icone: "key",
          palavrasChave: ["pequeno teorema de fermat", "teste de fermat", "carmichael", "miller-rabin", "pollard rho", "floyd", "lebre e tartaruga", "detecção de ciclo", "fatorar", "primo"],
        },
        {
          id: "fft",
          titulo: "FFT",
          resumo: "Multiplicação de polinômios em O(n log n).",
          icone: "soundwave",
          palavrasChave: ["fast fourier transform", "transformada de fourier", "polinômio", "convolução", "convolution", "ntt"],
        },
        {
          id: "geometria",
          titulo: "Geometria",
          resumo: "Cross Product, polígonos, Pick's Theorem, Convex Hull e Closest Pair.",
          icone: "pentagon",
          palavrasChave: ["produto vetorial", "produto escalar", "dot product", "orientação", "distância", "interseção de segmentos", "cadarço", "shoelace", "área de polígono", "ponto no polígono", "point in polygon", "ray casting", "pontos inteiros", "fecho convexo", "par mais próximo", "linha de varredura", "sweep line", "distância de Manhattan"],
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
          resumo: "Stack, Queue, Priority Queue, Set, Map e Prefix Sums.",
          icone: "stack",
          palavrasChave: ["pilha", "fila", "deque", "fila de prioridade", "heap", "multiset", "pilha monotônica", "monotonic stack", "somas de prefixo"],
        },
        {
          id: "arvore-de-fenwick",
          titulo: "Fenwick Tree",
          resumo: "Alterar valores e somar intervalos em O(log n).",
          icone: "bar-chart-steps",
          palavrasChave: ["árvore de fenwick", "bit", "binary indexed tree", "soma de intervalo", "inversões"],
        },
        {
          id: "arvore-de-segmentos",
          titulo: "Segment Tree",
          resumo: "Consultas e alterações em intervalos, para soma, mínimo e mais.",
          icone: "diagram-2",
          palavrasChave: ["árvore de segmentos", "seg tree", "segtree", "rmq", "mínimo de intervalo", "lazy propagation"],
        },
        {
          id: "sparse-table",
          titulo: "Sparse Table",
          resumo: "Mínimo de um intervalo em O(1), sem alterações.",
          icone: "table",
          palavrasChave: ["rmq", "range minimum query", "mínimo de intervalo"],
        },
        {
          id: "union-find",
          titulo: "Union-Find",
          resumo: "Unir grupos e saber quem está junto, quase em O(1).",
          icone: "union",
          palavrasChave: ["dsu", "disjoint set union", "kruskal", "árvore geradora mínima"],
        },
      ],
    },
  ],

  // Ordem sugerida de estudo: cada etapa usa ideias das anteriores.
  trilha: [
    { topico: "estruturas-basicas", motivo: "As ferramentas do dia a dia: stack, queue, set e map." },
    { topico: "busca-binaria", motivo: "Dividir pela metade: em vetores ordenados e na resposta." },
    { topico: "dois-ponteiros", motivo: "Trocar laços O(n²) por uma passada só." },
    { topico: "algoritmos-gulosos", motivo: "A escolha óbvia, e como provar que ela está certa." },
    { topico: "grafos", motivo: "BFS e DFS aparecem em quase toda prova." },
    { topico: "programacao-dinamica", motivo: "A técnica mais cobrada nos problemas médios." },
    { topico: "teoria-dos-numeros", motivo: "Contas com módulo, inverso e Chinese Remainder Theorem." },
    { topico: "primalidade-e-fatoracao", motivo: "Primos e fatores de números de até 10¹⁸." },
    { topico: "union-find", motivo: "Grupos que se juntam, e a base do algoritmo de Kruskal." },
    { topico: "arvore-de-fenwick", motivo: "Somas de intervalo com valores que mudam." },
    { topico: "arvore-de-segmentos", motivo: "Consultas de intervalo com alterações, para qualquer operação." },
    { topico: "sparse-table", motivo: "Mínimo de intervalo em O(1)." },
    { topico: "geometria", motivo: "Cross Product, polígonos, Convex Hull e sweep line." },
    { topico: "fft", motivo: "Multiplicar polinômios rápido, e o que dá para contar com isso." },
    { topico: "strings", motivo: "Pattern matching, da trie ao Aho-Corasick." },
  ],
};
