// <pcuff-status><form>...</form></pcuff-status> - salva assim que a opção muda; sem JavaScript, fica o botão Salvar.
class PcuffStatus extends HTMLElement {
  #montado = false;
  #limpeza = null;

  connectedCallback() {
    if (this.#montado) return;
    this.#montado = true;

    this.querySelector('button[type="submit"]').hidden = true;
    this.querySelector("select").addEventListener("change", () => this.#salvar());
  }

  async #salvar() {
    const form = this.querySelector("form");
    const select = form.querySelector("select");

    try {
      const resposta = await fetch(form.action, {
        method: "POST",
        body: new FormData(form),
        headers: { Accept: "application/json" },
      });
      // Sem JSON, algo mudou no servidor (sessão expirada, por exemplo): recarregar mostra o estado real.
      if (!resposta.headers.get("Content-Type")?.includes("application/json")) {
        location.reload();
        return;
      }
      if (!resposta.ok) throw new Error(`HTTP ${resposta.status}`);

      select.dataset.status = (await resposta.json()).status;
      this.#avisar("Salvo");
    } catch {
      select.value = select.dataset.status;
      this.#avisar("Não foi possível salvar");
    }
  }

  #avisar(texto) {
    const aviso = this.querySelector(".aviso");
    aviso.textContent = texto;
    clearTimeout(this.#limpeza);
    this.#limpeza = setTimeout(() => (aviso.textContent = ""), 2000);
  }
}

customElements.define("pcuff-status", PcuffStatus);
