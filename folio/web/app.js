const el = (id) => document.getElementById(id);
let selected = null,
  busy = false;
async function api(path, method = "GET", body, headers = {}) {
  const r = await fetch("/api/" + path, {
    method,
    body,
    headers: { "X-Folio": "1", ...headers },
  });
  const data = await r.json();
  if (!r.ok)
    throw Error(
      typeof data.detail === "string"
        ? data.detail
        : "Nie udało się przetworzyć danych.",
    );
  return data;
}
async function task(fn) {
  if (busy) return;
  busy = true;
  el("results").replaceChildren();
  el("msg").textContent = "Przetwarzanie…";
  document.body
    .querySelectorAll("button,select,textarea")
    .forEach((b) => (b.disabled = true));
  try {
    await fn();
  } catch (err) {
    el("msg").textContent = err.message;
  } finally {
    busy = false;
    document.body
      .querySelectorAll("button,select,textarea")
      .forEach((b) => (b.disabled = false));
  }
}
function node(tag, text) {
  const n = document.createElement(tag);
  n.textContent = text;
  return n;
}
async function refresh() {
  const docs = await api("docs");
  el("count").textContent = docs.length;
  el("docs").replaceChildren();
  if (!docs.some((d) => d.id === selected)) selected = null;
  for (const d of [{ name: "Wszystkie dokumenty", id: null }, ...docs]) {
    const row = node("div", "");
    row.className = "doc";
    const btn = node("button", d.name);
    if (d.id === selected) btn.className = "active";
    btn.onclick = () =>
      task(async () => {
        selected = d.id;
        await refresh();
        el("msg").textContent = "Zakres · " + d.name;
      });
    row.append(btn);
    if (d.id) {
      btn.append(node("small", "Fragmenty · " + d.n));
      const remove = node("button", "×");
      remove.setAttribute("aria-label", "Usuń " + d.name);
      remove.onclick = () => {
        if (confirm("Usunąć z biblioteki — " + d.name + "?"))
          task(async () => {
            await api("docs/" + d.id, "DELETE");
            await refresh();
            el("msg").textContent = "Usunięto z biblioteki.";
          });
      };
      row.append(remove);
    }
    el("docs").append(row);
  }
}
el("pick").onclick = () => el("file").click();
el("file").onchange = (event) => {
  const f = event.target.files[0];
  event.target.value = "";
  if (f)
    task(async () => {
      if (f.size > 2000000) throw Error("Limit pliku to 2 MB.");
      const added = await api("upload", "POST", f, {
        "X-Name": encodeURIComponent(f.name),
      });
      selected = null;
      await refresh();
      el("msg").textContent = added
        ? "Dodano dokument."
        : "Ten plik już jest w bibliotece.";
    });
};
el("demo").onclick = () =>
  task(async () => {
    await api("demo", "POST");
    selected = null;
    await refresh();
    el("msg").textContent = "Wybierz przykładowe pytanie lub wpisz własne.";
  });
el("mode").onchange = () => {
  const ai = el("mode").value === "ai";
  el("send").textContent = ai ? "Zapytaj ↗" : "Szukaj ↗";
  el("msg").textContent = ai
    ? "Pytanie i tekst z wybranego zakresu trafią do lokalnej Ollamy."
    : "Dopasowanie słów bez modelu.";
  el("results").replaceChildren();
};
function card(title, text, draft = false) {
  const n = node("div", "");
  n.className = draft ? "source draft" : "source";
  n.append(node("b", title), document.createTextNode(text));
  el("results").append(n);
}
el("send").onclick = () =>
  task(async () => {
    const question = el("q").value.trim();
    if (!question) throw Error("Wpisz pytanie.");
    const ai = el("mode").value === "ai";
    const r = await api(
      "ask",
      "POST",
      JSON.stringify({ question, doc: selected, ai }),
      { "Content-Type": "application/json" },
    );
    el("msg").textContent =
      r.note || "Znalezione fragmenty · " + r.sources.length;
    if (r.answer)
      card("Odpowiedź AI · sprawdź zgodność ze źródłami", r.answer, true);
    r.sources.forEach((s, i) =>
      card("[" + (i + 1) + "] " + s.name + " · " + s.ref, s.body),
    );
  });
const questions = [
  "Co zrobić, jeśli brakuje potwierdzenia FX?",
  "Jakie odchylenie wymaga weryfikacji NAV?",
  "Co zrobić w przypadku nierozpoznanej wpłaty?",
];
document.querySelectorAll("#examples button").forEach(
  (b, i) =>
    (b.onclick = () => {
      el("q").value = questions[i];
      el("send").click();
    }),
);
refresh().catch((e) => (el("msg").textContent = e.message));
