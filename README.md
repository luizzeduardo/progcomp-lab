# Guia PCUFF

Guia de Estudos da Equipe de Programação Competitiva da UFF: 17 tópicos de algoritmos, matemática e estruturas de dados, com explicações, código em C++ testado e problemas para praticar.

## Como abrir

Abra o `index.html` no navegador. Não precisa de servidor nem de instalação.

Feito só com HTML, CSS, JavaScript e Bootstrap 5.3 (incluído em `vendor/`).

## Conteúdo

- **Algoritmos:** Binary Search, Two Pointers e Sliding Window, Greedy, Grafos, Dynamic Programming, Strings.
- **Matemática:** Teoria dos Números, Primalidade e Fatoração, FFT, Geometria.
- **Estruturas de Dados:** Estruturas básicas, Fenwick Tree, Segment Tree, Sparse Table, Sqrt Decomposition, Union-Find, Heavy-Light Decomposition e Persistent Segment Tree (em breve).

## Funcionalidades

- Menu com um drop-down para cada área.
- Busca de tópicos que ignora acentos e aceita nomes em português ou inglês.
- Trilha de estudo com uma ordem sugerida para os 17 tópicos.
- Tema claro e escuro, que segue o sistema e fica salvo.
- Em cada tópico: sumário das seções e código com botão Copiar, em vários, figuras em SVG (dá para arrastar os vértices, e a BFS é animada).
- Layout responsivo, do celular ao computador.

## Estrutura

```
index.html          página inicial
pages/              uma página por tópico
assets/
  carregador.js     carrega os scripts de todas as páginas, na ordem certa
  estilos.css       junta o Bootstrap e o CSS de cada componente
  base/             cores da marca, estilos gerais e o template html`` (escapa o texto)
  dados/            tópicos, trilha de estudo e ícones
  servicos/         rotas, busca, âncoras e tema claro/escuro
  componentes/      Web Components (<pcuff-menu>, <pcuff-codigo>...), cada um com seu .js e .css
vendor/bootstrap/
```

Os scripts não usam `import` nem `fetch` porque o navegador bloqueia os dois em páginas abertas direto do disco (`file://`).

## Como adicionar um tópico

1. Cadastre o tópico em `assets/dados/site.js`.
2. Crie `pages/<id>.html` copiando outra página e trocando o conteúdo.

Menu, card, busca, cabeçalho e sumário aparecem sozinhos. Enquanto a página não existe, `status: "em-breve"` mostra o tópico desabilitado, com o selo "em breve" (como o Persistent Segment Tree).

## Créditos

Conteúdo baseado no [cp-algorithms](https://cp-algorithms.com) (CC BY-SA 4.0) e no [USACO Guide](https://usaco.guide). Ícones do [Bootstrap Icons](https://icons.getbootstrap.com) (MIT).
