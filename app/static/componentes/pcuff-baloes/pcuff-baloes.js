// <pcuff-baloes voltar-para="/"> - balões de maratona subindo, desenhados em ASCII com luz e sombra
// (ver cena-baloes.js). Qualquer tecla ou toque sai: volta à página anterior do site ou vai para voltar-para.
// Com movimento reduzido no sistema, mostra um quadro parado.
class PcuffBaloes extends HTMLElement {
  static MODIFICADORAS = ["Shift", "Control", "Alt", "Meta", "CapsLock"];
  static DESCRICAO = "Balões coloridos subindo, desenhados com caracteres. Aperte qualquer tecla para sair.";

  #tela = null;
  #cena = null;
  #tamanho = "";
  #anterior = 0;
  #pedido = 0;
  #observador = null;
  #aoTeclar = (evento) => this.#teclou(evento);

  connectedCallback() {
    this.innerHTML = html`<pre class="tela" role="img" aria-label="${PcuffBaloes.DESCRICAO}"></pre>`;
    this.#tela = this.querySelector(".tela");
    this.#observador = new ResizeObserver(() => this.#montar());
    this.#observador.observe(this);
    document.addEventListener("keydown", this.#aoTeclar);
    this.addEventListener("click", () => this.#sair());
  }

  disconnectedCallback() {
    cancelAnimationFrame(this.#pedido);
    this.#observador?.disconnect();
    document.removeEventListener("keydown", this.#aoTeclar);
  }

  // Atalhos do navegador (Ctrl+R, F5, F12...) e teclas modificadoras sozinhas não contam.
  #teclou(evento) {
    const atalho = evento.ctrlKey || evento.metaKey || evento.altKey || /^F\d+$/.test(evento.key);
    if (atalho || PcuffBaloes.MODIFICADORAS.includes(evento.key)) return;
    evento.preventDefault();
    this.#sair();
  }

  #sair() {
    if (document.referrer.startsWith(location.origin) && history.length > 1) history.back();
    else location.assign(this.getAttribute("voltar-para") ?? "/");
  }

  // Refaz a cena quando o tamanho muda: a grade tem quantas colunas e linhas couberem.
  #montar() {
    const { largura, altura } = this.#caractere();
    const colunas = Math.max(40, Math.floor(this.#tela.clientWidth / largura));
    const linhas = Math.max(24, Math.floor(this.#tela.clientHeight / altura));
    if (`${colunas}x${linhas}` === this.#tamanho) return;
    this.#tamanho = `${colunas}x${linhas}`;

    cancelAnimationFrame(this.#pedido);
    this.#cena = new CenaDeBaloes(colunas, linhas, altura / largura);
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
      this.#desenhar();
      return;
    }
    this.#anterior = performance.now();
    this.#pedido = requestAnimationFrame((agora) => this.#animar(agora));
  }

  // 30 quadros por segundo bastam para o ASCII e gastam metade da CPU de 60.
  #animar(agora) {
    if (agora - this.#anterior >= 1000 / 30) {
      this.#cena.avancar(Math.min(0.1, (agora - this.#anterior) / 1000));
      this.#anterior = agora;
      this.#desenhar();
    }
    this.#pedido = requestAnimationFrame((proximo) => this.#animar(proximo));
  }

  // Cada sequência de caracteres da mesma cor vira um <span> com a classe da cor.
  #desenhar() {
    const { colunas, linhas, caracteres, cores } = this.#cena.quadro();
    const texto = [];
    for (let j = 0; j < linhas; j++) {
      const trechos = [];
      for (let i = j * colunas, fimDaLinha = (j + 1) * colunas; i < fimDaLinha; ) {
        let fim = i;
        while (fim < fimDaLinha && cores[fim] === cores[i]) fim++;
        const pedaco = caracteres.slice(i, fim).join("");
        trechos.push(cores[i] < 0 ? pedaco : html`<span class="${PcuffBaloes.#classe(cores[i])}">${pedaco}</span>`);
        i = fim;
      }
      texto.push(html`${trechos}`);
    }
    this.#tela.innerHTML = texto.join("\n");
  }

  static #classe(cor) {
    return cor === CenaDeBaloes.FIO ? "fio" : `cor-${cor}`;
  }

  // Largura de um caractere e altura de uma linha, em pixels, na fonte da tela.
  #caractere() {
    const medida = document.createElement("span");
    medida.textContent = "M".repeat(50);
    this.#tela.append(medida);
    const largura = medida.getBoundingClientRect().width / 50;
    medida.remove();
    return { largura, altura: parseFloat(getComputedStyle(this.#tela).lineHeight) };
  }
}

customElements.define("pcuff-baloes", PcuffBaloes);
