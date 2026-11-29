// Calendário de várias datas da "Nova guia": guarda os dias marcados no campo escondido "sessoes" (aaaa-mm-dd, por vírgulas).
(() => {
  const caixa = document.querySelector("[data-calendario]");
  if (!caixa) return;
  const campo = document.querySelector("[data-sessoes]");
  const resumo = document.querySelector("[data-resumo]");
  const grade = caixa.querySelector(".cal-grade");
  const titulo = caixa.querySelector(".cal-titulo");
  const hoje = caixa.dataset.hoje;
  const marcadas = new Set(campo.value.split(",").map((d) => d.trim()).filter(Boolean));
  const iso = (a, m, d) => `${a}-${String(m + 1).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
  const curta = (d) => d.slice(8, 10) + "/" + d.slice(5, 7);

  // Abre no mês da última sessão marcada, ou no mês atual.
  const base = marcadas.size ? [...marcadas].sort().at(-1) : hoje;
  let ano = Number(base.slice(0, 4));
  let mes = Number(base.slice(5, 7)) - 1;

  function atualizarResumo() {
    const lista = [...marcadas].sort();
    campo.value = lista.join(",");
    resumo.textContent = lista.length
      ? `${lista.length} ${lista.length === 1 ? "sessão" : "sessões"}: ${lista.map(curta).join(", ")}`
      : "Nenhuma sessão marcada.";
  }

  function desenhar() {
    const nomeMes = new Date(ano, mes, 1).toLocaleDateString("pt-BR", { month: "long", year: "numeric" });
    titulo.textContent = nomeMes.charAt(0).toUpperCase() + nomeMes.slice(1);
    grade.replaceChildren();
    for (const s of ["D", "S", "T", "Q", "Q", "S", "S"]) {
      const c = document.createElement("span");
      c.className = "cal-semana"; c.textContent = s; c.setAttribute("aria-hidden", "true");
      grade.append(c);
    }
    const primeiro = new Date(ano, mes, 1).getDay();
    for (let i = 0; i < primeiro; i++) grade.append(document.createElement("span"));
    const dias = new Date(ano, mes + 1, 0).getDate();
    for (let d = 1; d <= dias; d++) {
      const data = iso(ano, mes, d);
      const b = document.createElement("button");
      b.type = "button"; b.className = "cal-dia"; b.textContent = d;
      b.setAttribute("aria-pressed", marcadas.has(data) ? "true" : "false");
      b.setAttribute("aria-label", new Date(ano, mes, d).toLocaleDateString("pt-BR", { weekday: "long", day: "numeric", month: "long" }));
      if (data === hoje) b.classList.add("cal-hoje");
      if (data > hoje) { b.disabled = true; b.title = "Data no futuro"; }
      b.addEventListener("click", () => {
        if (marcadas.has(data)) marcadas.delete(data); else marcadas.add(data);
        b.setAttribute("aria-pressed", marcadas.has(data) ? "true" : "false");
        atualizarResumo();
      });
      grade.append(b);
    }
  }

  caixa.querySelectorAll("[data-mes]").forEach((b) => b.addEventListener("click", () => {
    mes += Number(b.dataset.mes);
    if (mes < 0) { mes = 11; ano -= 1; }
    if (mes > 11) { mes = 0; ano += 1; }
    desenhar();
  }));

  document.querySelectorAll("form[data-confirmar]").forEach((f) => f.addEventListener("submit", (ev) => {
    if (!confirm(f.dataset.confirmar)) ev.preventDefault();
  }));

  desenhar();
  atualizarResumo();
})();

// Enquanto o robô trabalha, mostra a fase e recarrega a lista quando ele acabar.
(() => {
  const barra = document.querySelector("[data-robo]");
  if (!barra || barra.dataset.aCorrer !== "sim") return;
  const fase = barra.querySelector("[data-fase]");
  let anterior = "";
  setInterval(async () => {
    try {
      const e = await (await fetch("/estado")).json();
      if (fase) fase.textContent = e.fase;
      if (e.feitas !== anterior && anterior !== "") location.reload();
      anterior = e.feitas;
      if (!e.a_correr) location.reload();
    } catch (_) { /* servidor a reiniciar: tenta de novo */ }
  }, 2000);
})();
