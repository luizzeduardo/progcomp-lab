// Rola de novo até a âncora da URL (/topicos/grafos#praticar) depois que códigos e grafos mudam a altura da página.
const Ancora = {
  alvo: () => (location.hash ? document.getElementById(decodeURIComponent(location.hash.slice(1))) : null),

  rolarAteAlvo() {
    // Ao recarregar ou voltar, a posição fica por conta do navegador.
    if (performance.getEntriesByType("navigation")[0]?.type !== "navigate") return;
    requestAnimationFrame(() => requestAnimationFrame(() => Ancora.alvo()?.scrollIntoView({ behavior: "instant" })));
  },
};

addEventListener("load", Ancora.rolarAteAlvo);
