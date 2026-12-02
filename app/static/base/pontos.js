// "A:60,50 B:190,40" -> Map { "A" => { x: 60, y: 50 }, "B" => { x: 190, y: 40 } }. Usado pelas figuras.
const lerPontos = (texto) =>
  new Map(
    (texto ?? "")
      .trim()
      .split(/\s+/)
      .filter(Boolean)
      .map((item) => {
        const [nome, posicao] = item.split(":");
        const [x, y] = posicao.split(",").map(Number);
        return [nome, { x, y }];
      })
  );
