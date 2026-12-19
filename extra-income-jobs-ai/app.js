"use strict";

const { jobs: editorial, checkedAt } = window.opportunitySnapshot;
const collected = window.collectedOpportunities || { jobs: [], sources: [] };
function sourceKey(source) {
  const url = new URL(source);
  return url.hostname.toLowerCase() + url.pathname.replace(/\/$/, "").toLowerCase();
}
const integrated = new Map(collected.jobs.map(job => [sourceKey(job.source), job]));
const editorialProfiles = {
  "workana-76996d1a59": ["software", "up_to_20", 20],
  "clera-37202112": ["software", "uncertain", null],
  "welo-9b0d2970": ["translation", "up_to_20", 20],
  "welo-5bb4bf94": ["translation", "up_to_20", 20],
  "upwork-2132795693": ["translation", "per_project", null],
  "opentrain-cmwc5d": ["software", "uncertain", null],
  "anyone-f3867e43": ["software", "uncertain", null],
  "anyone-e80c2c62": ["software", "per_project", null]
};
const workloadLabels = {
  up_to_20: "Até 20 h/semana verificadas na fonte",
  above_20: "Acima de 20 h/semana",
  full_time: "Tempo integral",
  per_project: "Por projeto · sem teto semanal informado",
  uncertain: "Teto semanal a confirmar"
};
for (const job of editorial) {
  const key = sourceKey(job.source);
  const automatic = integrated.get(key);
  const ageInHours = (Date.now() - new Date(checkedAt).getTime()) / 3600000;
  const [activity, workload, hoursMax] = editorialProfiles[job.id] || ["other", "uncertain", null];
  integrated.set(key, {
    ...job,
    eligibility: /mundial/i.test(job.location) ? "global" : "br",
    checkedAt: automatic?.checkedAt || checkedAt,
    activity, workload: automatic?.workload === "full_time" ? "full_time" : workload, hoursMax,
    status: automatic?.status === "listed" ? "listed" : ageInHours > 48 ? "stale" : "editorial",
    editorial: true
  });
}
const jobs = [...integrated.values()].sort((a, b) =>
  Number(a.status === "stale") - Number(b.status === "stale") ||
  Number(Boolean(b.editorial)) - Number(Boolean(a.editorial))
);
const storageKey = "extra-income-jobs-ai:v1";
const statusOptions = ["Em preparação", "Enviada", "Entrevista", "Oferta", "Encerrada"];
const routes = {
  hoje: ["Encontre trabalho que cabe na sua semana.", "Vagas de meio período, freelance e tarefas de IA, com requisitos e fonte de candidatura."],
  explorar: ["Explore oportunidades", "Compare dedicação, remuneração e requisitos."],
  salvas: ["Oportunidades salvas", "Acompanhe as vagas que você quer avaliar."],
  candidaturas: ["Minhas candidaturas", "Registre seu progresso depois de se candidatar na fonte."]
};
const byId = id => document.getElementById(id);
const text = (tag, value, className) => {
  const node = document.createElement(tag);
  node.textContent = value;
  if (className) node.className = className;
  return node;
};
const createButton = (label, action, primary = false) => {
  const button = text("button", label, primary ? "primary" : "");
  button.type = "button";
  button.addEventListener("click", action);
  return button;
};
let storageWarning = false;
function loadState() {
  try {
    const saved = JSON.parse(localStorage.getItem(storageKey) || "{}");
    const applications = saved?.applications;
    return {
      saved: Array.isArray(saved?.saved) ? saved.saved.filter(id => typeof id === "string") : [],
      applications: applications && typeof applications === "object" && !Array.isArray(applications) ? applications : {}
    };
  } catch {
    storageWarning = true;
    return { saved: [], applications: {} };
  }
}
const state = loadState();

function persist() {
  try { localStorage.setItem(storageKey, JSON.stringify(state)); }
  catch { storageWarning = true; }
}
const normalize = value => String(value).normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase();
const trackName = job => job.track === "ia" ? "Tarefas de IA" : "Part-time e freelance";
const dateFormat = new Intl.DateTimeFormat("pt-BR", { timeZone: "UTC" });
const displayDate = date => date ? dateFormat.format(new Date(date)) : "sem coleta anterior";
const route = () => Object.hasOwn(routes, location.hash.slice(1)) ? location.hash.slice(1) : "hoje";
const applyLink = (url, label, primary) => {
  const anchor = text("a", label, primary ? "button primary" : "button");
  const target = new URL(url);
  if (target.protocol !== "https:") throw new Error("Fonte deve usar HTTPS");
  anchor.href = target.href;
  anchor.rel = "noopener noreferrer";
  anchor.target = "_blank";
  return anchor;
};

function toggleSave(job, button) {
  const wasSaved = state.saved.includes(job.id);
  state.saved = wasSaved ? state.saved.filter(id => id !== job.id) : [...state.saved, job.id];
  persist();
  if (route() === "salvas" && wasSaved) {
    render();
    byId("page-title").focus();
    return;
  }
  button.textContent = wasSaved ? "Salvar" : "Remover de salvas";
  button.setAttribute("aria-pressed", String(!wasSaved));
  if (storageWarning) byId("status").textContent = "Seu navegador bloqueou a gravação. Alterações válidas nesta sessão.";
}
function jobCard(job) {
  const card = text("article", "", "card");
  const actions = text("div", "", "actions");
  const saved = state.saved.includes(job.id);
  const favorite = createButton(saved ? "Remover de salvas" : "Salvar", () => toggleSave(job, favorite));
  favorite.setAttribute("aria-pressed", String(saved));
  actions.append(createButton("Ver detalhes", () => openDetail(job), true), favorite);
  card.append(text("span", trackName(job), "pill"), text("h2", job.title), text("p", job.company + (job.via ? " · via " + job.via : "") + " · " + job.location, "meta"),
    text("p", job.schedule), text("strong", job.pay || "Remuneração a consultar"), text("p", job.tags.join(" · "), "meta"));
  const application = state.applications[job.id];
  if (job.status === "stale") card.append(text("p", "Requer nova checagem", "pill"));
  if (job.status === "pending") card.append(text("p", "Alerta · aguardando validação", "pill"));
  if (application) card.append(text("p", application.status, "pill"));
  card.append(actions);
  return card;
}
function openDetail(job) {
  const content = byId("detail-content");
  const title = text("h2", job.title);
  title.id = "job-title";
  const list = document.createElement("ul");
  for (const requirement of job.requirements) list.append(text("li", requirement));
  const select = document.createElement("select");
  select.append(new Option("Não acompanhada", ""));
  for (const status of statusOptions) select.append(new Option(status, status));
  select.value = state.applications[job.id]?.status || "";
  const label = text("label", "Status da candidatura");
  label.append(select);
  const feedback = text("p", "", "meta");
  feedback.setAttribute("role", "status");
  select.addEventListener("change", () => {
    if (select.value) {
      const current = state.applications[job.id];
      const changed = {status: select.value, at: new Date().toISOString()};
      state.applications[job.id] = {...changed, history: [...(Array.isArray(current?.history) ? current.history : []), changed]};
    } else delete state.applications[job.id];
    persist();
    feedback.textContent = storageWarning ? "O navegador bloqueou a gravação." : "Status atualizado neste navegador.";
  });
  const actions = text("div", "", "actions");
  actions.append(applyLink(job.apply, "Abrir candidatura", true), applyLink(job.source, "Ver anúncio", false));
  content.replaceChildren(title, text("p", job.company + (job.via ? " · via " + job.via : "") + " · " + job.location), text("p", job.summary),
    text("p", job.schedule + " · " + (job.pay || "Remuneração a consultar")),
    text("p", workloadLabels[job.workload] || workloadLabels.uncertain, "meta"), list,
    text("p", "Checagem da fonte: " + displayDate(job.checkedAt) +
      (job.status === "stale" ? " · Requer nova checagem." : ""), "meta"), actions, label, feedback);
  byId("detail").showModal();
}
function render() {
  const page = route();
  byId("page-title").textContent = routes[page][0];
  byId("subtitle").textContent = routes[page][1];
  for (const link of document.querySelectorAll("nav a")) {
    if (link.hash === "#" + page) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  const useFilters = page === "hoje" || page === "explorar";
  byId("filters").hidden = !useFilters;
  const query = normalize(byId("search").value).trim();
  const track = byId("track").value;
  const pay = byId("pay").value;
  const eligibility = byId("eligibility").value;
  const activity = byId("activity").value;
  const workload = byId("workload").value;
  const visible = jobs.filter(job => {
    if (page === "salvas") return state.saved.includes(job.id);
    if (page === "candidaturas") return Boolean(state.applications[job.id]);
    return (!track || track === job.track) && (!pay || (pay === "known") === Boolean(job.pay)) &&
      (!eligibility || job.eligibility === eligibility) &&
      (!activity || job.activity === activity) &&
      (!workload || (job.workload || "uncertain") === workload &&
        (workload !== "up_to_20" || job.status !== "stale" && job.status !== "pending" &&
          Number.isFinite(job.hoursMax) && job.hoursMax <= 20)) &&
      normalize([job.title, job.company, ...job.tags].join(" ")).includes(query);
  });
  const filtering = query || track || pay || eligibility || activity || workload;
  byId("clear-filters").hidden = !useFilters || !filtering;
  byId("status").textContent = visible.length + (visible.length === 1 ? " oportunidade" : " oportunidades") +
    (useFilters && filtering ? " de " + jobs.length + " no catálogo" : "") +
    (useFilters ? " · " + visible.filter(job => job.eligibility === "br").length + " com Brasil indicado" : "") +
    (storageWarning ? " · Armazenamento local indisponível." : "");
  const empty = { salvas: "Você ainda não salvou vagas.", candidaturas: "Abra uma vaga e registre o status da candidatura." };
  byId("results").replaceChildren(...(visible.length ? visible.map(jobCard) : [text("p", empty[page] || "Nenhuma vaga com esses filtros.", "empty")]));
}
byId("search").addEventListener("input", render);
byId("track").addEventListener("change", render);
byId("pay").addEventListener("change", render);
byId("eligibility").addEventListener("change", render);
byId("activity").addEventListener("change", render);
byId("workload").addEventListener("change", render);
byId("clear-filters").addEventListener("click", () => {
  for (const id of ["search", "track", "pay", "eligibility", "activity", "workload"]) byId(id).value = "";
  render();
  byId("search").focus();
});
byId("close").addEventListener("click", () => byId("detail").close());
byId("detail").addEventListener("close", () => {
  const triggerIndex = [...byId("results").children].findIndex(card => card.contains(document.activeElement));
  render();
  if (triggerIndex >= 0) byId("results").children[triggerIndex]?.querySelector("button")?.focus();
});
window.addEventListener("hashchange", () => { render(); byId("page-title").focus(); });
for (const source of collected.sources) {
  byId("source-list").append(text("li", source.name + " · " + source.kept + " anúncios · " +
    displayDate(source.checked) + (source.error ? " · " + source.error : "")));
}
render();
