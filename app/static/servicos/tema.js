// Carregado no <head>, para o tema ser aplicado antes de a página aparecer.
const Tema = {
  CHAVE: "tema",

  atual: () => (document.documentElement.dataset.bsTheme === "dark" ? "escuro" : "claro"),

  alternar() {
    const novo = Tema.atual() === "escuro" ? "claro" : "escuro";
    Tema.aplicar(novo);
    Tema.salvar(novo);
  },

  aplicar(tema) {
    document.documentElement.dataset.bsTheme = tema === "escuro" ? "dark" : "light";
  },

  salvar(tema) {
    try {
      localStorage.setItem(Tema.CHAVE, tema);
    } catch {
      // Navegador bloqueando armazenamento: o tema vale só até recarregar.
    }
  },

  preferido() {
    try {
      const salvo = localStorage.getItem(Tema.CHAVE);
      if (salvo === "claro" || salvo === "escuro") return salvo;
    } catch {
      // Sem armazenamento: segue a preferência do sistema.
    }
    return matchMedia("(prefers-color-scheme: dark)").matches ? "escuro" : "claro";
  },
};

Tema.aplicar(Tema.preferido());
