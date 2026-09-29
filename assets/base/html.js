// Uso: html`<h3>${titulo}</h3>` - valores interpolados são escapados automaticamente.
class HtmlSeguro {
  constructor(texto) {
    this.texto = texto;
  }

  toString() {
    return this.texto;
  }

  static converter(valor) {
    if (valor instanceof HtmlSeguro) return valor.texto;
    if (Array.isArray(valor)) return valor.map(HtmlSeguro.converter).join("");
    if (valor === null || valor === undefined || valor === false) return "";
    return HtmlSeguro.escapar(String(valor));
  }

  static escapar(texto) {
    const entidades = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
    return texto.replace(/[&<>"']/g, (caractere) => entidades[caractere]);
  }
}

const html = (partes, ...valores) =>
  new HtmlSeguro(partes.reduce((resultado, parte, i) => resultado + HtmlSeguro.converter(valores[i - 1]) + parte));

// Só para conteúdo do próprio projeto (ex.: SVG dos ícones), nunca para texto vindo de fora.
const htmlConfiavel = (texto) => new HtmlSeguro(texto);
