// Balões de maratona em 3D desenhados com caracteres, no estilo do donut.c: cada célula da grade lança um raio,
// e a luz no ponto em que ele bate no balão vira um caractere de .,-~:;=!*#$@ (do mais escuro ao mais claro).
// Unidades: x em colunas; y também em "colunas" (linha * aspecto), crescendo para baixo, como na tela.
class CenaDeBaloes {
  static RAMPA = ".,-~:;=!*#$@";
  static CORES = 14;
  static FIO = CenaDeBaloes.CORES; // as fitas usam o número logo depois das cores dos balões
  static LUZ = CenaDeBaloes.#normalizar([-0.55, 0.7, 0.6]); // de cima, da esquerda e da frente
  static MEIO = CenaDeBaloes.#normalizar([-0.55, 0.7, 1.6]); // entre a luz e o olho, para o reflexo (Blinn-Phong)

  #colunas;
  #linhas;
  #aspecto;
  #baloes = [];
  #tempo = 0;

  constructor(colunas, linhas, aspecto) {
    this.#colunas = colunas;
    this.#linhas = linhas;
    this.#aspecto = aspecto;
    const quantidade = Math.max(17, Math.round((colunas * linhas) / 800)); // no celular, a conta daria poucos
    for (let i = 0; i < quantidade; i++) this.#baloes.push(this.#novoBalao(true));
  }

  avancar(segundos) {
    this.#tempo += segundos;
    this.#baloes.forEach((balao, i) => {
      balao.y -= balao.velocidade * segundos;
      if (balao.y + balao.raio * 4 < 0) this.#baloes[i] = this.#novoBalao(false);
    });
  }

  quadro() {
    const total = this.#colunas * this.#linhas;
    const caracteres = new Array(total).fill(" ");
    const cores = new Int8Array(total).fill(-1);
    // Do mais longe para o mais perto: quem está na frente pinta por cima.
    const ordem = [...this.#baloes].sort((a, b) => b.profundidade - a.profundidade);
    for (const balao of ordem) this.#desenhar(balao, caracteres, cores);
    return { colunas: this.#colunas, linhas: this.#linhas, caracteres, cores };
  }

  // Começa abaixo da tela, com uma folga sorteada para os balões não subirem em bando.
  #novoBalao(noInicio) {
    const raioBase = Math.max(this.#colunas / 12, 11); // numa tela estreita, como a do celular, não fica minúsculo
    const maisLonge = Math.min(3, raioBase / 3); // o mais longe ainda tem 3 colunas de raio
    // Quase metade fica bem longe: pequenos, apagados e lentos.
    const profundidade = Math.random() < 0.45 ? 1.6 + Math.random() * (maisLonge - 1.6) : 0.6 + Math.random();
    const escala = 1 / profundidade;
    const raio = raioBase * escala * (0.85 + Math.random() * 0.3);
    const abaixo = this.#altura() + raio * 1.3;
    return {
      x: Math.random() * this.#colunas,
      y: noInicio ? Math.random() * abaixo : abaixo + Math.random() * this.#altura() * 0.4,
      profundidade,
      raio,
      velocidade: (this.#altura() / 7) * escala * (0.8 + Math.random() * 0.4), // cruza a tela em uns 7 s
      cor: Math.floor(Math.random() * CenaDeBaloes.CORES),
      fase: Math.random() * Math.PI * 2,
    };
  }

  #desenhar(balao, caracteres, cores) {
    const balanco = this.#tempo * 0.6 + balao.fase;
    const cx = balao.x + Math.sin(balanco) * balao.raio * 0.35;
    const angulo = Math.sin(balanco - 0.6) * 0.12; // o balão inclina um pouco depois de balançar
    const [sen, cos] = [Math.sin(angulo), Math.cos(angulo)];
    const altura = balao.raio * 1.2;
    const brilho = Math.max(0.5, 1.05 - 0.25 * (balao.profundidade - 0.6)); // os de longe ficam mais apagados

    const [topo, base] = [(balao.y - altura * 1.3) / this.#aspecto, (balao.y + altura * 1.3) / this.#aspecto];
    const [j0, j1] = this.#faixa(topo, base, this.#linhas);
    const [i0, i1] = this.#faixa(cx - balao.raio * 1.4, cx + balao.raio * 1.4, this.#colunas);
    for (let j = j0; j <= j1; j++) {
      const acima = balao.y - (j + 0.5) * this.#aspecto;
      for (let i = i0; i <= i1; i++) {
        const luz = this.#luzNoPonto(i + 0.5 - cx, acima, sen, cos, balao.raio, altura);
        if (luz === null) continue;
        const nivel = Math.floor(Math.min(0.999, luz * brilho) * CenaDeBaloes.RAMPA.length);
        caracteres[j * this.#colunas + i] = CenaDeBaloes.RAMPA[Math.max(0, nivel)];
        cores[j * this.#colunas + i] = balao.cor;
      }
    }

    // O nó fica na ponta de baixo do balão, girada junto com ele.
    const noX = cx + sen * altura;
    const noY = balao.y + cos * altura;
    this.#pintar(noX, noY / this.#aspecto, "v", balao.cor, caracteres, cores);
    this.#desenharFita(balao, noX, noY, caracteres, cores);
  }

  // Luz (0 a ~1.3) no ponto da superfície que a célula enxerga, ou null se o raio não bate no balão.
  #luzNoPonto(dx, acima, sen, cos, raio, altura) {
    const x = dx * cos + acima * sen; // na posição do balão sem a inclinação
    const y = -dx * sen + acima * cos;
    const u = y / altura;
    if (u <= -1 || u >= 1) return null;
    const largura = raio * (1 + 0.14 * u); // mais largo em cima, como um balão de verdade
    const z2 = largura * largura * (1 - u * u) - x * x;
    if (z2 <= 0) return null;
    const z = Math.sqrt(z2);

    const [l2, a2] = [largura * largura, altura * altura];
    const [n0, n1, nz] = CenaDeBaloes.#normalizar([x / l2, y / a2, z / l2]);
    const nx = n0 * cos - n1 * sen; // a normal volta para a inclinação do balão
    const ny = n0 * sen + n1 * cos;
    const [l, m] = [CenaDeBaloes.LUZ, CenaDeBaloes.MEIO];
    const difusa = Math.max(0, nx * l[0] + ny * l[1] + nz * l[2]);
    const reflexo = Math.max(0, nx * m[0] + ny * m[1] + nz * m[2]) ** 48;
    const borda = (1 - nz) ** 3; // o látex da borda brilha um pouco contra o fundo
    return 0.06 + 0.7 * difusa + 0.22 * borda + 1.1 * reflexo;
  }

  // A fita desce do nó, balançando mais quanto mais longe dele.
  #desenharFita(balao, noX, noY, caracteres, cores) {
    const comprimento = balao.raio * 3.2;
    let anterior = noX;
    for (let passo = this.#aspecto; passo <= comprimento; passo += this.#aspecto) {
      const s = passo / comprimento;
      const x = noX + Math.sin(this.#tempo * 1.7 + balao.fase * 2 - s * 5) * balao.raio * 0.2 * s;
      const desvio = x - anterior;
      const traco = Math.abs(desvio) < 0.35 ? "|" : desvio > 0 ? "\\" : "/";
      this.#pintar(x, (noY + passo) / this.#aspecto, traco, CenaDeBaloes.FIO, caracteres, cores);
      anterior = x;
    }
  }

  #pintar(x, linha, caractere, cor, caracteres, cores) {
    const [i, j] = [Math.floor(x), Math.floor(linha)];
    if (i < 0 || i >= this.#colunas || j < 0 || j >= this.#linhas) return;
    caracteres[j * this.#colunas + i] = caractere;
    cores[j * this.#colunas + i] = cor;
  }

  #faixa(inicio, fim, limite) {
    return [Math.max(0, Math.floor(inicio)), Math.min(limite - 1, Math.ceil(fim))];
  }

  #altura() {
    return this.#linhas * this.#aspecto;
  }

  static #normalizar([x, y, z]) {
    const tamanho = Math.hypot(x, y, z);
    return [x / tamanho, y / tamanho, z / tamanho];
  }
}
