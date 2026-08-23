/* ═══════════════════════════════════════════════
   ConnecTEA — Frontend SPA  (mobile-first)
═══════════════════════════════════════════════ */
"use strict";

// ─── Estado global ────────────────────────────────────────────────────────────
const State = {
  user: null,
  currentPage: "home",
  searchParams: {
    q: "", type: "", specialty_id: null,
    city: "", state: "", noise_max: 5, light_max: 5,
    movement_max: 5, tea_verified: false, page: 1,
  },
  specialties: [],
  sensoryFeatures: [],
  categories: [
    { name:"Psicologia",              icon:"🧠" },
    { name:"Fonoaudiologia",           icon:"🎙️" },
    { name:"Terapia Ocupacional",      icon:"🛠️" },
    { name:"ABA / Análise do Comportamento", icon:"📊" },
    { name:"Fisioterapia",             icon:"🏃" },
    { name:"Neurologia",               icon:"⚡" },
    { name:"Odontologia",              icon:"🦷" },
    { name:"Nutrição",                 icon:"🥗" },
    { name:"Salão de Beleza",          icon:"✂️" },
    { name:"Restaurante",              icon:"🍽️" },
    { name:"Academia / Atividade Física", icon:"💪" },
    { name:"Escola / Centro Educacional", icon:"🏫" },
    { name:"Clínica Multidisciplinar", icon:"🏥" },
    { name:"Educação Especial",        icon:"📚" },
    { name:"Espaço de Lazer",          icon:"⭐" },
  ],
};

// ─── Utils ────────────────────────────────────────────────────────────────────

async function api(method, path, body) {
  const opts = {
    method,
    headers: { "Content-Type": "application/json" },
    credentials: "include",
  };
  if (body) opts.body = JSON.stringify(body);
  const res = await fetch(path, opts);
  return res.json();
}
const get  = (p)    => api("GET",  p);
const post = (p, b) => api("POST", p, b);
const put  = (p, b) => api("PUT",  p, b);

const el = (id) => document.getElementById(id);

function renderTemplate(id) {
  const tpl = el(id);
  if (!tpl) return "";
  const clone = tpl.content.cloneNode(true);
  const div   = document.createElement("div");
  div.appendChild(clone);
  return div.innerHTML;
}

function toast(msg, type = "info", ms = 3200) {
  const c = el("toast-container");
  const t = document.createElement("div");
  t.className = `toast ${type}`;
  t.textContent = msg;
  c.appendChild(t);
  setTimeout(() => t.remove(), ms);
}

function openModal(html) {
  el("modal-content").innerHTML = html;
  el("modal-overlay").classList.remove("hidden");
  document.body.style.overflow = "hidden";
}
function closeModal(ev) {
  if (!ev || ev.target === el("modal-overlay")) {
    el("modal-overlay").classList.add("hidden");
    document.body.style.overflow = "";
  }
}

function openSheet(html) {
  el("sheet-content").innerHTML = html;
  el("sheet-overlay").classList.remove("hidden");
  document.body.style.overflow = "hidden";
}
function closeSheet() {
  el("sheet-overlay").classList.add("hidden");
  document.body.style.overflow = "";
}

function timeAgo(iso) {
  if (!iso) return "";
  const d    = new Date(iso);
  const diff = Math.round((Date.now() - d.getTime()) / 1000);
  if (diff < 60)    return "agora mesmo";
  if (diff < 3600)  return `${Math.floor(diff / 60)} min atrás`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h atrás`;
  return d.toLocaleDateString("pt-BR");
}

function starsHTML(n, max = 5) {
  let s = "";
  for (let i = 1; i <= max; i++)
    s += `<span style="color:${i <= n ? "#F59E0B" : "#D1D5DB"}">★</span>`;
  return s;
}

const sensoryLabel = (v) =>
  ({ 1:"Muito baixa", 2:"Baixa", 3:"Moderada", 4:"Alta", 5:"Muito alta" })[v] || "—";
const levelLabel   = (v) =>
  ({ 1:"Muito baixo", 2:"Baixo", 3:"Moderado", 4:"Alto", 5:"Muito alto"  })[v] || "—";

function compatClass(v) {
  if (v >= 75) return "compat-high";
  if (v >= 45) return "compat-medium";
  return "compat-low";
}
function compatLabel(v) {
  if (v >= 75) return `✅ ${v}%`;
  if (v >= 45) return `⚠️ ${v}%`;
  return `❌ ${v}%`;
}

function levelBarHTML(label, value) {
  const colors = ["lvl-1","lvl-2","lvl-3","lvl-4","lvl-5"];
  const pct    = ((value || 1) / 5) * 100;
  return `
    <div class="info-card">
      <div class="info-card-label">${label}</div>
      <div class="level-bar">
        <div class="level-bar-inner">
          <div class="level-bar-fill ${colors[(value||1)-1]}" style="width:${pct}%"></div>
        </div>
        <span style="font-size:.75rem;color:var(--text-muted);min-width:72px">${levelLabel(value)}</span>
      </div>
    </div>`;
}

function profileEmoji(p) {
  const map = {
    "Psicologia":"🧠","Fonoaudiologia":"🎙️","Terapia Ocupacional":"🛠️",
    "Fisioterapia":"🏃","Neurologia":"⚡","Nutrição":"🥗","Odontologia":"🦷",
    "ABA / Análise do Comportamento":"📊","Educação Especial":"📚",
    "Salão de Beleza":"✂️","Restaurante":"🍽️","Academia / Atividade Física":"💪",
    "Escola / Centro Educacional":"🏫","Clínica Multidisciplinar":"🏥",
    "Espaço de Lazer":"⭐",
  };
  if (p.specialties?.length) return map[p.specialties[0].name] || (p.profile_type === "establishment" ? "🏠" : "👤");
  return p.profile_type === "establishment" ? "🏠" : "👤";
}

// ─── Navegação SPA ────────────────────────────────────────────────────────────

function navigate(page, opts = {}) {
  State.currentPage = page;
  el("app").innerHTML = `<div class="loading"><div class="spinner"></div></div>`;

  // deep-link via query string para PWA shortcuts
  const url = new URL(window.location);
  url.searchParams.set("page", page);
  window.history.replaceState({}, "", url);

  renderPage(page, opts);
  window.scrollTo({ top: 0, behavior: "smooth" });
  updateBottomNav(page);
}

async function renderPage(page, opts) {
  switch (page) {
    case "home":          await renderHome();              break;
    case "search":        await renderSearch(opts);        break;
    case "profile":       await renderProfile(opts.id);    break;
    case "login":         renderAuthPage("login");         break;
    case "register":      renderAuthPage("register");      break;
    case "sensory":       await renderSensory();           break;
    case "account":       await renderAccount();           break;
    case "notifications": await renderNotifications();     break;
    case "about":         el("app").innerHTML = renderTemplate("tpl-about"); break;
    case "admin":         await renderAdmin();             break;
    default:
      el("app").innerHTML = `<div class="empty-state">
        <div class="empty-state-icon">🔍</div><h3>Página não encontrada</h3></div>`;
  }
  updateNav();
}

// ─── Bottom Nav ───────────────────────────────────────────────────────────────

function updateBottomNav(page) {
  const map = {
    home: "bnav-home", search: "bnav-search",
    sensory: "bnav-sensory", account: "bnav-account",
    notifications: "bnav-notifications",
  };
  document.querySelectorAll(".bnav-btn").forEach(b => b.classList.remove("active"));
  if (map[page]) el(map[page])?.classList.add("active");
}

// ─── Header / Nav ─────────────────────────────────────────────────────────────

function updateNav() {
  const loggedIn = !!State.user;
  const u        = State.user;

  el("btn-login").style.display  = loggedIn ? "none" : "";
  el("btn-signup").style.display = loggedIn ? "none" : "";
  el("btn-logout").style.display = loggedIn ? ""     : "none";
  el("btn-notif").style.display  = loggedIn ? "flex" : "none";

  // Botão notificações no bottom nav
  const bnavNotif = el("bnav-notifications");
  if (bnavNotif) bnavNotif.style.display = loggedIn ? "" : "none";

  const navAuth = el("nav-auth");
  if (loggedIn) {
    navAuth.innerHTML = `
      <a class="nav-link" onclick="navigate('account')">👤 ${u.name.split(" ")[0]}</a>
      <a class="nav-link" onclick="navigate('sensory')">🧩 Sensorial</a>
      ${u.role === "admin" ? `<a class="nav-link" onclick="navigate('admin')">🛡️ Admin</a>` : ""}
    `;
    const count = u.unread_notifications || 0;
    if (count > 0) {
      const badge = el("notif-badge");
      if (badge) { badge.textContent = count; badge.style.display = ""; }
      const bnavBadge = el("bnav-badge");
      if (bnavBadge) { bnavBadge.textContent = count; bnavBadge.style.display = ""; }
    }
  } else {
    navAuth.innerHTML = "";
  }
}

// ─── HOME ─────────────────────────────────────────────────────────────────────

async function renderHome() {
  el("app").innerHTML = renderTemplate("tpl-home");

  // Categorias — renderiza imediatamente sem API
  const catGrid = el("cat-grid");
  if (catGrid) {
    catGrid.innerHTML = State.categories.slice(0, 10).map(c => `
      <div class="cat-card" onclick="quickSearch('${c.name}')">
        <div class="cat-card-icon">${c.icon}</div>
        <div>${c.name.split(" ")[0]}</div>
      </div>`).join("");
  }

  // Destaques — carrega primeiro (mais importante visualmente)
  const featuredR = await get("/api/search?per_page=8&tea_verified=1");
  const grid = el("home-featured");
  if (grid) {
    if (featuredR.ok && featuredR.data?.length) {
      grid.innerHTML = featuredR.data.map(p => profileCardHTML(p, "scroll")).join("");
    } else {
      // fallback: busca sem filtro
      const fallR = await get("/api/search?per_page=8");
      if (fallR.ok && fallR.data?.length) {
        grid.innerHTML = fallR.data.map(p => profileCardHTML(p, "scroll")).join("");
      }
    }
  }

  // Stats — rota dedicada, leve, sem carregar dados completos
  const statsR = await get("/api/stats");
  if (statsR.ok) {
    el("stat-profiles").textContent = statsR.data.profiles    || 0;
    el("stat-verified").textContent = statsR.data.tea_verified || 0;
    el("stat-reviews").textContent  = statsR.data.reviews      || 0;
  }
}

function doHeroSearch() {
  const q = (el("hero-search-input")?.value || "").trim();
  State.searchParams = { ...State.searchParams, q, page: 1 };
  navigate("search");
}

function quickSearch(q) {
  State.searchParams = { ...State.searchParams, q, type: "", page: 1 };
  navigate("search");
}

// ─── SEARCH ───────────────────────────────────────────────────────────────────

async function renderSearch() {
  el("app").innerHTML = renderTemplate("tpl-search");

  // Carrega especialidades para o sheet de filtros
  if (!State.specialties.length) {
    const r = await get("/api/specialties");
    if (r.ok) State.specialties = r.data;
  }

  if (State.searchParams.q) {
    const inp = el("search-input");
    if (inp) inp.value = State.searchParams.q;
  }

  // Mostra sidebar de filtros em desktop (injetada dinamicamente)
  if (window.innerWidth >= 1024) injectDesktopSidebar();

  await runSearch();
}

function injectDesktopSidebar() {
  const pageSrch = el("app").querySelector(".page-search");
  if (!pageSrch) return;
  pageSrch.classList.add("page-search-desktop");

  const sidebar = document.createElement("aside");
  sidebar.className = "search-sidebar";
  sidebar.innerHTML = filtersHTML();
  const main = pageSrch.querySelector(".search-main") || pageSrch;

  // Cria wrapper
  const wrapper = document.createElement("div");
  wrapper.style.cssText = "display:flex;flex:1;min-height:0";
  pageSrch.appendChild(wrapper);
  wrapper.appendChild(sidebar);

  const mainEl = document.createElement("div");
  mainEl.className = "search-main";
  mainEl.style.flex = "1";
  // Move conteúdo existente para mainEl
  while (pageSrch.firstChild && pageSrch.firstChild !== wrapper) {
    mainEl.appendChild(pageSrch.firstChild);
  }
  wrapper.insertBefore(mainEl, sidebar);
}

function filtersHTML() {
  const specs = State.specialties.map(s =>
    `<option value="${s.id}"${State.searchParams.specialty_id == s.id ? " selected" : ""}>${s.name}</option>`
  ).join("");

  return `
    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:.75rem">
      <strong>Filtros</strong>
      <button class="btn btn-xs btn-ghost" onclick="clearFilters()">Limpar</button>
    </div>

    <span class="filter-label">Cidade</span>
    <input type="text" id="f-city" class="filter-input" placeholder="Ex: São Paulo"
      value="${State.searchParams.city}" />

    <span class="filter-label">Estado (UF)</span>
    <input type="text" id="f-state" class="filter-input" placeholder="SP" maxlength="2"
      style="text-transform:uppercase" value="${State.searchParams.state}" />

    <span class="filter-label">Especialidade</span>
    <select id="f-specialty" class="filter-select">
      <option value="">Todas</option>${specs}
    </select>

    <span class="filter-label">Nível de ruído máximo</span>
    <div class="range-row">
      <input type="range" id="f-noise" min="1" max="5"
        value="${State.searchParams.noise_max}"
        oninput="updateRangeLabel('f-noise','noise-val')" />
      <span id="noise-val" class="range-val">${rangeLabel(State.searchParams.noise_max)}</span>
    </div>

    <span class="filter-label">Iluminação máxima</span>
    <div class="range-row">
      <input type="range" id="f-light" min="1" max="5"
        value="${State.searchParams.light_max}"
        oninput="updateRangeLabel('f-light','light-val')" />
      <span id="light-val" class="range-val">${rangeLabel(State.searchParams.light_max)}</span>
    </div>

    <span class="filter-label">Movimentação máxima</span>
    <div class="range-row">
      <input type="range" id="f-movement" min="1" max="5"
        value="${State.searchParams.movement_max}"
        oninput="updateRangeLabel('f-movement','movement-val')" />
      <span id="movement-val" class="range-val">${rangeLabel(State.searchParams.movement_max)}</span>
    </div>

    <label class="filter-check" style="margin-top:.75rem">
      <input type="checkbox" id="f-verified" ${State.searchParams.tea_verified ? "checked" : ""} />
      <span>Somente Selo TEA ✓</span>
    </label>

    <button class="btn btn-primary btn-block mt-2" onclick="applyFilters()">Aplicar</button>`;
}

function openFiltersSheet() {
  openSheet(filtersHTML());
}

function applyFilters() {
  collectFilters();
  closeSheet();
  closeModal();
  runSearch();
}

function collectFilters() {
  if (el("f-city"))     State.searchParams.city         = el("f-city").value.trim();
  if (el("f-state"))    State.searchParams.state        = el("f-state").value.trim().toUpperCase();
  if (el("f-specialty"))State.searchParams.specialty_id = el("f-specialty").value || null;
  if (el("f-noise"))    State.searchParams.noise_max    = parseInt(el("f-noise").value);
  if (el("f-light"))    State.searchParams.light_max    = parseInt(el("f-light").value);
  if (el("f-movement")) State.searchParams.movement_max = parseInt(el("f-movement").value);
  if (el("f-verified")) State.searchParams.tea_verified = el("f-verified").checked;
  State.searchParams.page = 1;
}

function clearFilters() {
  State.searchParams = {
    ...State.searchParams,
    city: "", state: "", specialty_id: null,
    noise_max: 5, light_max: 5, movement_max: 5,
    tea_verified: false, page: 1,
  };
  closeSheet();
  closeModal();
  // Re-renderiza filtros se estiver aberto o sidebar desktop
  const sidebar = document.querySelector(".search-sidebar");
  if (sidebar) sidebar.innerHTML = filtersHTML();
  runSearch();
}

function rangeLabel(v) {
  return v >= 5 ? "Qualquer" : levelLabel(v);
}

function updateRangeLabel(inputId, labelId) {
  const v   = parseInt(el(inputId)?.value || "5");
  const lbl = el(labelId);
  if (lbl) lbl.textContent = rangeLabel(v);
}

function setTypeFilter(btn, type) {
  document.querySelectorAll(".filter-type-btn").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
  State.searchParams.type = type;
  State.searchParams.page = 1;
  runSearch();
}

async function runSearch() {
  const results = el("search-results");
  const meta    = el("search-meta");
  if (!results) return;

  results.innerHTML = `<div class="loading" style="padding:3rem"><div class="spinner"></div></div>`;

  if (el("search-input")) State.searchParams.q = el("search-input").value.trim();
  collectFilters();

  const p  = State.searchParams;
  const qs = new URLSearchParams();
  if (p.q)             qs.set("q",            p.q);
  if (p.type)          qs.set("type",         p.type);
  if (p.specialty_id)  qs.set("specialty_id", p.specialty_id);
  if (p.city)          qs.set("city",         p.city);
  if (p.state)         qs.set("state",        p.state);
  if (p.noise_max    < 5) qs.set("noise_max",    p.noise_max);
  if (p.light_max    < 5) qs.set("light_max",    p.light_max);
  if (p.movement_max < 5) qs.set("movement_max", p.movement_max);
  if (p.tea_verified)     qs.set("tea_verified", "1");
  qs.set("page",     p.page || 1);
  qs.set("per_page", 12);

  const r = await get(`/api/search?${qs}`);

  if (!r.ok) {
    results.innerHTML = `<div class="empty-state"><div class="empty-state-icon">⚠️</div><h3>Erro ao buscar</h3></div>`;
    return;
  }

  if (meta) meta.textContent = r.total === 0
    ? "Nenhum resultado encontrado."
    : `${r.total} resultado${r.total !== 1 ? "s" : ""} encontrado${r.total !== 1 ? "s" : ""}`;

  if (!r.data.length) {
    results.innerHTML = `
      <div class="empty-state">
        <div class="empty-state-icon">🔍</div>
        <h3>Nenhum resultado</h3>
        <p>Tente ajustar os filtros ou a busca.</p>
      </div>`;
    return;
  }

  results.innerHTML = r.data.map(p => profileCardHTML(p, "list")).join("");

  // Paginação
  const pgC = el("search-pagination");
  if (pgC && r.pages > 1) {
    pgC.innerHTML = Array.from({ length: r.pages }, (_, i) => i + 1).map(i =>
      `<button class="page-btn${i === r.page ? " active" : ""}" onclick="goToPage(${i})">${i}</button>`
    ).join("");
  }
}

function goToPage(n) {
  State.searchParams.page = n;
  runSearch();
  el("app").scrollTo?.({ top: 0 });
  window.scrollTo({ top: 0, behavior: "smooth" });
}

// ─── Profile Card ──────────────────────────────────────────────────────────────

function profileCardHTML(p, mode = "grid") {
  const emoji     = profileEmoji(p);
  const typeLabel = p.profile_type === "professional" ? "Profissional" : "Estabelecimento";
  const typeCls   = p.profile_type === "establishment" ? "establishment" : "";

  const ratingHTML = p.avg_rating
    ? `${starsHTML(Math.round(p.avg_rating))} <span class="rating-val">${p.avg_rating}</span> <span class="review-count">(${p.review_count})</span>`
    : `<span class="review-count">Sem avaliações</span>`;

  const sealHTML   = p.tea_verified ? `<span class="seal-badge">✅ Selo TEA</span>` : "";
  const compatHTML = p.compatibility != null
    ? `<span class="compat-badge ${compatClass(p.compatibility)}">${compatLabel(p.compatibility)}</span>` : "";

  return `
    <div class="card" onclick="navigate('profile',{id:${p.id}})" role="listitem">
      <div class="card-cover">${emoji}</div>
      <div class="card-body">
        <span class="card-type-badge ${typeCls}">${typeLabel}</span>
        <div class="card-title">${p.display_name}</div>
        <div class="card-desc">${p.description || ""}</div>
        <div class="card-meta"><span class="stars">${ratingHTML}</span></div>
        <div class="card-badges">${sealHTML}${compatHTML}</div>
        ${p.city ? `<div class="card-location">📍 ${p.city}${p.state ? ", " + p.state : ""}</div>` : ""}
      </div>
    </div>`;
}

// ─── PROFILE PAGE ──────────────────────────────────────────────────────────────

async function renderProfile(id) {
  const r = await get(`/api/profiles/${id}`);
  if (!r.ok) {
    el("app").innerHTML = `<div class="empty-state"><div class="empty-state-icon">😔</div><h3>Perfil não encontrado</h3></div>`;
    return;
  }
  const p         = r.data;
  const emoji     = profileEmoji(p);
  const typeLabel = p.profile_type === "professional" ? "Profissional" : "Estabelecimento";
  const typeCls   = p.profile_type === "establishment" ? "establishment" : "";

  const sealBadge = p.tea_verified
    ? `<span class="seal-badge">✅ Selo TEA</span>`
    : `<span class="seal-badge seal-badge-pending">⏳ Pendente</span>`;

  const compatBadge = p.compatibility != null
    ? `<span class="compat-badge ${compatClass(p.compatibility)}">${compatLabel(p.compatibility)}</span>` : "";

  const specsHTML = p.specialties.map(s => `<span class="feature-pill">${s.name}</span>`).join("");
  const featsHTML = p.sensory_features.map(f => `<span class="feature-pill">${f.label}</span>`).join("");

  el("app").innerHTML = `
    <div class="page-profile">
      <div class="profile-cover">${emoji}</div>
      <div class="profile-header">
        <div class="profile-logo">${emoji}</div>
        <div class="profile-title-area">
          <div class="profile-name">${p.display_name}</div>
          <div class="profile-badges">
            <span class="card-type-badge ${typeCls}">${typeLabel}</span>
            ${sealBadge} ${compatBadge}
          </div>
        </div>
      </div>

      <div class="profile-actions">
        ${p.phone    ? `<a class="btn btn-outline btn-sm" href="tel:${p.phone}">📞 Ligar</a>` : ""}
        ${p.whatsapp ? `<a class="btn btn-success btn-sm" href="https://wa.me/55${p.whatsapp.replace(/\D/g,"")}" target="_blank" rel="noopener">💬 WhatsApp</a>` : ""}
        ${State.user ? `<button class="btn btn-ghost btn-sm" onclick="openReportModal(${p.id})">🚩</button>` : ""}
      </div>

      <div class="profile-body">
        <div class="profile-tabs">
          <div class="profile-tab active"  onclick="switchProfileTab('ptab-overview',this)">Visão geral</div>
          <div class="profile-tab"         onclick="switchProfileTab('ptab-environment',this)">Ambiente</div>
          <div class="profile-tab"         onclick="switchProfileTab('ptab-reviews',this)">Avaliações (${p.review_count})</div>
          ${p.accepts_booking ? `<div class="profile-tab" onclick="switchProfileTab('ptab-booking',this)">Agendar</div>` : ""}
        </div>

        <div id="ptab-overview">
          <p style="margin-bottom:1rem;color:var(--text-muted);font-size:.9rem">${p.description || ""}</p>
          <div class="info-grid">
            ${p.city   ? `<div class="info-card"><div class="info-card-label">Localização</div><div class="info-card-value">📍 ${p.city}${p.state ? ", "+p.state : ""}</div></div>` : ""}
            ${p.phone  ? `<div class="info-card"><div class="info-card-label">Telefone</div><div class="info-card-value">${p.phone}</div></div>` : ""}
            ${p.website? `<div class="info-card" style="grid-column:1/-1"><div class="info-card-label">Site</div><div class="info-card-value"><a href="${p.website}" target="_blank" rel="noopener">${p.website}</a></div></div>` : ""}
          </div>
          ${specsHTML ? `<h3 style="margin:.9rem 0 .5rem;font-size:.9rem">Especialidades</h3><div class="features-grid">${specsHTML}</div>` : ""}
          ${featsHTML ? `<h3 style="margin:.9rem 0 .5rem;font-size:.9rem">Recursos</h3><div class="features-grid">${featsHTML}</div>` : ""}
        </div>

        <div id="ptab-environment" class="hidden">
          <div class="info-grid">
            ${levelBarHTML("Nível de ruído",     p.noise_level)}
            ${levelBarHTML("Intensidade de luz", p.light_level)}
            ${levelBarHTML("Movimentação",       p.movement_level)}
          </div>
          ${p.routine_notes ? `<div class="info-card" style="margin-top:.6rem"><div class="info-card-label">Rotina e previsibilidade</div><p style="font-size:.87rem">${p.routine_notes}</p></div>` : ""}
          ${p.sensory_notes ? `<div class="info-card" style="margin-top:.6rem"><div class="info-card-label">Outros estímulos</div><p style="font-size:.87rem">${p.sensory_notes}</p></div>` : ""}
          ${p.last_info_update ? `<p style="font-size:.72rem;color:var(--text-light);margin-top:.6rem">Atualizado: ${new Date(p.last_info_update).toLocaleDateString("pt-BR")}</p>` : ""}
        </div>

        <div id="ptab-reviews" class="hidden">
          <div id="reviews-container"><div class="loading"><div class="spinner"></div></div></div>
          ${State.user ? reviewFormHTML(p.id) : `<p style="margin-top:1rem;font-size:.88rem;color:var(--text-muted)"><a onclick="navigate('login')">Entre</a> para avaliar.</p>`}
        </div>

        ${p.accepts_booking ? `<div id="ptab-booking" class="hidden">${bookingFormHTML(p)}</div>` : ""}
      </div>
    </div>`;

  loadReviews(p.id);
}

function switchProfileTab(tabId, btn) {
  document.querySelectorAll(".profile-tab").forEach(t => t.classList.remove("active"));
  document.querySelectorAll(".page-profile [id^='ptab-']").forEach(t => t.classList.add("hidden"));
  btn.classList.add("active");
  el(tabId)?.classList.remove("hidden");
}

async function loadReviews(profileId) {
  const c = el("reviews-container");
  if (!c) return;
  const r = await get(`/api/profiles/${profileId}/reviews`);
  if (!r.ok || !r.data.length) {
    c.innerHTML = `<div class="empty-state"><div class="empty-state-icon">💬</div><h3>Nenhuma avaliação ainda</h3></div>`;
    return;
  }
  c.innerHTML = `<div class="reviews-list">${r.data.map(reviewCardHTML).join("")}</div>`;
}

function reviewCardHTML(rv) {
  const isTEA    = ["tea","family"].includes(rv.reviewer_role);
  const teaBadge = isTEA ? `<span class="review-tea-badge">${rv.reviewer_role === "tea" ? "TEA" : "Familiar"}</span>` : "";
  const initial  = (rv.author?.name?.[0] || "?").toUpperCase();
  return `
    <div class="review-card">
      <div class="review-header">
        <div class="review-avatar">${initial}</div>
        <div>
          <div class="review-author-name">${rv.author?.name || "Anônimo"} ${teaBadge}</div>
          <div class="review-author-meta">${starsHTML(rv.rating)} <span>${timeAgo(rv.created_at)}</span></div>
        </div>
      </div>
      ${rv.title ? `<div class="review-title">${rv.title}</div>` : ""}
      <div class="review-body">${rv.body}</div>
      <div class="review-hash">🔐 ${rv.content_hash?.substring(0,16)}…</div>
      ${State.user ? `<button class="btn btn-xs btn-ghost" style="margin-top:.35rem" onclick="openReportReviewModal(${rv.id})">🚩 Denunciar</button>` : ""}
    </div>`;
}

function reviewFormHTML(profileId) {
  const levels = [1,2,3,4,5].map(i =>
    `<option value="${i}">${i} — ${levelLabel(i)}</option>`).join("");
  return `
    <div class="review-form">
      <h3>Sua avaliação</h3>
      <label>Nota geral</label>
      <div class="star-input" id="star-input-${profileId}">
        ${[1,2,3,4,5].map(i => `<button type="button" class="star-btn" data-v="${i}" onclick="setStarRating(${profileId},${i})">★</button>`).join("")}
      </div>
      <input type="hidden" id="review-rating-${profileId}" value="0" />
      <label>Título (opcional)</label>
      <input type="text" id="review-title-${profileId}" placeholder="Resumo da experiência" />
      <label>Avaliação</label>
      <textarea id="review-body-${profileId}" rows="3" placeholder="Descreva sua experiência…"></textarea>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:.6rem;margin-top:.6rem">
        <div><label>Ruído</label><select id="rr-noise-${profileId}"><option value="">—</option>${levels}</select></div>
        <div><label>Iluminação</label><select id="rr-light-${profileId}"><option value="">—</option>${levels}</select></div>
        <div><label>Movimentação</label><select id="rr-move-${profileId}"><option value="">—</option>${levels}</select></div>
        <div><label>Equipe</label><select id="rr-staff-${profileId}"><option value="">—</option>${levels}</select></div>
      </div>
      <div class="form-error" id="review-error-${profileId}"></div>
      <button class="btn btn-primary btn-block" style="margin-top:.75rem" onclick="submitReview(${profileId})">Enviar avaliação</button>
    </div>`;
}

function setStarRating(profileId, n) {
  el(`review-rating-${profileId}`).value = n;
  document.querySelectorAll(`#star-input-${profileId} .star-btn`).forEach(btn =>
    btn.classList.toggle("active", parseInt(btn.dataset.v) <= n)
  );
}

async function submitReview(profileId) {
  const rating = parseInt(el(`review-rating-${profileId}`)?.value || "0");
  const body   = (el(`review-body-${profileId}`)?.value || "").trim();
  const errEl  = el(`review-error-${profileId}`);

  if (!rating)          { errEl.textContent = "Selecione uma nota."; return; }
  if (body.length < 10) { errEl.textContent = "Escreva ao menos 10 caracteres."; return; }
  errEl.textContent = "";

  const r = await post(`/api/profiles/${profileId}/reviews`, {
    rating, body,
    title:           (el(`review-title-${profileId}`)?.value || "").trim() || null,
    noise_rating:    el(`rr-noise-${profileId}`)?.value ? parseInt(el(`rr-noise-${profileId}`).value) : null,
    light_rating:    el(`rr-light-${profileId}`)?.value ? parseInt(el(`rr-light-${profileId}`).value) : null,
    movement_rating: el(`rr-move-${profileId}`)?.value  ? parseInt(el(`rr-move-${profileId}`).value)  : null,
    staff_rating:    el(`rr-staff-${profileId}`)?.value ? parseInt(el(`rr-staff-${profileId}`).value) : null,
  });

  if (!r.ok) { errEl.textContent = r.error; return; }
  toast("Avaliação enviada!", "success");
  loadReviews(profileId);
  el(`review-body-${profileId}`).value  = "";
  el(`review-title-${profileId}`).value = "";
  el(`review-rating-${profileId}`).value = "0";
  document.querySelectorAll(`#star-input-${profileId} .star-btn`).forEach(b => b.classList.remove("active"));
}

function bookingFormHTML(p) {
  const today = new Date().toISOString().split("T")[0];
  return `
    <div class="booking-box">
      <h3>Solicitar agendamento</h3>
      <label>Serviço</label>
      <input type="text" id="bk-service" placeholder="Ex: Consulta, corte de cabelo…" />
      <div class="form-row">
        <div><label>Data</label><input type="date" id="bk-date" min="${today}" /></div>
        <div><label>Horário</label><input type="time" id="bk-time" /></div>
      </div>
      <label>Observações</label>
      <textarea id="bk-notes" rows="3" placeholder="Necessidades especiais, sensibilidades importantes…"></textarea>
      <div class="form-error" id="bk-error"></div>
      <button class="btn btn-primary btn-block" style="margin-top:.75rem" onclick="submitBooking(${p.id})">
        ${State.user ? "Solicitar agendamento" : "Entre para agendar"}
      </button>
    </div>`;
}

async function submitBooking(profileId) {
  if (!State.user) { navigate("login"); return; }
  const date  = el("bk-date")?.value    || "";
  const time  = el("bk-time")?.value    || "";
  const errEl = el("bk-error");

  if (!date || !time) { errEl.textContent = "Selecione data e horário."; return; }
  errEl.textContent = "";

  const r = await post(`/api/profiles/${profileId}/appointments`, {
    service_desc: el("bk-service")?.value?.trim() || "",
    date, time,
    notes: el("bk-notes")?.value?.trim() || "",
  });
  if (!r.ok) { errEl.textContent = r.error; return; }

  toast("Agendamento solicitado! Aguarde a confirmação.", "success");
  el("bk-date").value = ""; el("bk-time").value = "";
}

// ─── REPORTS ──────────────────────────────────────────────────────────────────

function openReportModal(profileId) {
  const html = reportFormHTML(profileId, null, [
    { v: "false_info",  l: "Informações falsas sobre o ambiente" },
    { v: "mismatch",    l: "O local não corresponde ao descrito" },
    { v: "other",       l: "Outro" },
  ]);
  window.innerWidth < 768 ? openSheet(html) : openModal(html);
}

function openReportReviewModal(reviewId) {
  const html = reportFormHTML(null, reviewId, [
    { v: "offensive_review", l: "Avaliação ofensiva ou inadequada" },
    { v: "false_info",       l: "Informação falsa" },
    { v: "other",            l: "Outro" },
  ]);
  window.innerWidth < 768 ? openSheet(html) : openModal(html);
}

function reportFormHTML(profileId, reviewId, reasons) {
  const opts = reasons.map(r => `<option value="${r.v}">${r.l}</option>`).join("");
  return `
    <h2 style="font-size:1.1rem;margin-bottom:.75rem">Denunciar</h2>
    <label>Motivo</label>
    <select id="rep-reason">${opts}</select>
    <label>Descrição</label>
    <textarea id="rep-desc" rows="3" placeholder="Descreva o problema com detalhes…"></textarea>
    <div class="form-error" id="rep-error"></div>
    <button class="btn btn-danger btn-block" style="margin-top:.75rem"
      onclick="submitReport(${profileId}, ${reviewId})">Enviar denúncia</button>`;
}

async function submitReport(profileId, reviewId) {
  const reason = el("rep-reason")?.value;
  const desc   = (el("rep-desc")?.value || "").trim();
  if (desc.length < 10) { el("rep-error").textContent = "Descreva com ao menos 10 caracteres."; return; }

  const r = await post("/api/reports", { reason, description: desc, profile_id: profileId, review_id: reviewId });
  if (!r.ok) { el("rep-error").textContent = r.error; return; }

  closeSheet(); closeModal();
  toast("Denúncia enviada. Nossa equipe irá analisar.", "success");
}

// ─── AUTH ─────────────────────────────────────────────────────────────────────

function renderAuthPage(which) {
  el("app").innerHTML = renderTemplate(`tpl-${which}`);
}

async function doLogin(ev) {
  ev.preventDefault();
  const email    = (el("login-email")?.value || "").trim().toLowerCase();
  const password = el("login-password")?.value || "";
  const errEl    = el("login-error");

  const r = await post("/api/auth/login", { email, password });
  if (!r.ok) { errEl.textContent = r.error; return; }

  State.user = r.data;
  toast(`Bem-vindo(a), ${r.data.name.split(" ")[0]}!`, "success");
  navigate("home");
}

async function doRegister(ev) {
  ev.preventDefault();
  const name     = (el("reg-name")?.value || "").trim();
  const email    = (el("reg-email")?.value || "").trim().toLowerCase();
  const password = el("reg-password")?.value || "";
  const role     = el("reg-role")?.value || "community";
  const city     = (el("reg-city")?.value || "").trim();
  const state    = (el("reg-state")?.value || "").trim().toUpperCase();
  const errEl    = el("reg-error");

  const r = await post("/api/auth/register", { name, email, password, role, city, state });
  if (!r.ok) { errEl.textContent = r.error; return; }

  State.user = r.data;
  toast("Conta criada! Complete seu perfil sensorial.", "success");
  navigate(["tea","family"].includes(role) ? "sensory" : "home");
}

async function doLogout() {
  await post("/api/auth/logout");
  State.user = null;
  toast("Você saiu da plataforma.", "info");
  navigate("home");
}

function selectRole(card) {
  document.querySelectorAll(".role-card").forEach(c => c.classList.remove("active"));
  card.classList.add("active");
  el("reg-role").value = card.dataset.role;
}

function demoLogin(email, password) {
  el("login-email").value    = email;
  el("login-password").value = password;
  el("login-form").dispatchEvent(new Event("submit", { bubbles: true, cancelable: true }));
}

// ─── SENSORY ──────────────────────────────────────────────────────────────────

async function renderSensory() {
  if (!State.user) { navigate("login"); return; }
  el("app").innerHTML = renderTemplate("tpl-sensory");

  const r = await get("/api/user/sensory-profile");
  if (r.ok && r.data && Object.keys(r.data).length) {
    const sp = r.data;
    ["auditory","visual","tactile","olfactory","movement"].forEach(k => {
      const inp = el(`s-${k}`);
      if (inp) {
        inp.value = sp[`${k}_sensitivity`] || 3;
        updateSensLabel(inp, `s-${k}-val`);
      }
    });
    if (el("s-comm"))  el("s-comm").value  = sp.communication_notes || "";
    if (el("s-notes")) el("s-notes").value = sp.notes || "";
  }
}

function updateSensLabel(input, labelId) {
  const v   = parseInt(input.value);
  const lbl = el(labelId);
  if (lbl) lbl.textContent = `${v} — ${sensoryLabel(v)}`;
}

async function saveSensoryProfile(ev) {
  ev.preventDefault();
  const body = {
    auditory_sensitivity:  parseInt(el("s-auditory").value),
    visual_sensitivity:    parseInt(el("s-visual").value),
    tactile_sensitivity:   parseInt(el("s-tactile").value),
    olfactory_sensitivity: parseInt(el("s-olfactory").value),
    movement_sensitivity:  parseInt(el("s-movement").value),
    communication_notes:   el("s-comm").value.trim(),
    notes:                 el("s-notes").value.trim(),
  };
  const r = await put("/api/user/sensory-profile", body);
  if (!r.ok) { toast(r.error, "error"); return; }
  toast("Perfil sensorial salvo!", "success");
  navigate("home");
}

// ─── ACCOUNT ──────────────────────────────────────────────────────────────────

async function renderAccount() {
  if (!State.user) { navigate("login"); return; }
  el("app").innerHTML = renderTemplate("tpl-account");

  const u = State.user;
  el("account-title").textContent = u.name.split(" ")[0];
  el("acc-name").value  = u.name  || "";
  el("acc-city").value  = u.city  || "";
  el("acc-state").value = u.state || "";
  el("acc-bio").value   = u.bio   || "";
  el("acc-phone").value = u.phone || "";

  if (["professional","establishment"].includes(u.role)) {
    el("tab-btn-profile").style.display = "";
    loadMyProfile();
  }
  loadAppointments();
}

async function saveAccount(ev) {
  ev.preventDefault();
  const body = {
    name:  el("acc-name").value.trim(),
    city:  el("acc-city").value.trim(),
    state: el("acc-state").value.trim().toUpperCase(),
    bio:   el("acc-bio").value.trim(),
    phone: el("acc-phone").value.trim(),
  };
  const r = await put("/api/user/profile", body);
  if (!r.ok) { toast(r.error, "error"); return; }
  Object.assign(State.user, body);
  toast("Dados salvos!", "success");
  updateNav();
}

async function loadAppointments() {
  const c = el("appointments-list");
  if (!c) return;
  const r = await get("/api/appointments");
  if (!r.ok || !r.data.length) {
    c.innerHTML = `<div class="empty-state"><div class="empty-state-icon">📅</div><h3>Nenhum agendamento</h3></div>`;
    return;
  }
  const labels = { pending:"Aguardando", confirmed:"Confirmado", cancelled:"Cancelado", completed:"Concluído" };
  c.innerHTML = r.data.map(a => `
    <div class="appt-card">
      <div>
        <div class="appt-info">${a.profile_name || "Perfil"}</div>
        <div class="appt-meta">📅 ${a.date ? new Date(a.date).toLocaleDateString("pt-BR") : "—"} às ${a.time || "—"}${a.service_desc ? " · " + a.service_desc : ""}</div>
      </div>
      <span class="appt-status status-${a.status}">${labels[a.status] || a.status}</span>
    </div>`).join("");
}

async function loadMyProfile() {
  const c = el("my-profile-section");
  if (!c) return;

  const profileId = State.user.profile_id;
  if (!profileId) {
    c.innerHTML = `
      <p style="color:var(--text-muted);margin-bottom:.75rem">Você ainda não criou seu perfil público.</p>
      <button class="btn btn-primary btn-block" onclick="openCreateProfileModal()">Criar perfil público</button>`;
    return;
  }

  const r = await get(`/api/profiles/${profileId}`);
  if (!r.ok) {
    c.innerHTML = `<button class="btn btn-primary btn-block" onclick="openCreateProfileModal()">Criar perfil público</button>`;
    return;
  }
  const p = r.data;
  c.innerHTML = `
    <div class="info-card" style="margin-bottom:.75rem">
      <div class="info-card-label">Seu perfil público</div>
      <div class="info-card-value">${p.display_name}</div>
    </div>
    <div style="display:flex;gap:.5rem">
      <button class="btn btn-outline btn-sm" onclick="navigate('profile',{id:${p.id}})">Ver</button>
      <button class="btn btn-primary btn-sm" onclick="navigate('profile',{id:${p.id}})">Editar</button>
    </div>`;
}

function openCreateProfileModal() {
  const u    = State.user;
  const type = u.role === "establishment" ? "establishment" : "professional";
  const html = `
    <h2 style="font-size:1.1rem;margin-bottom:.75rem">Criar perfil público</h2>
    <label>Nome do perfil</label>
    <input type="text" id="cp-name" value="${u.name}" />
    <label>Descrição</label>
    <textarea id="cp-desc" rows="3" placeholder="Descreva seu serviço e como você atende pessoas com TEA…"></textarea>
    <label>Endereço</label>
    <input type="text" id="cp-addr" placeholder="Rua, número, bairro" />
    <div class="form-row">
      <div><label>Cidade</label><input type="text" id="cp-city" value="${u.city||""}" /></div>
      <div><label>UF</label><input type="text" id="cp-state" value="${u.state||""}" maxlength="2" /></div>
    </div>
    <label>Telefone</label>
    <input type="tel" id="cp-phone" value="${u.phone||""}" />
    <label class="filter-check" style="margin-top:.75rem">
      <input type="checkbox" id="cp-booking" />
      <span>Aceita agendamentos pela plataforma</span>
    </label>
    <div class="form-error" id="cp-error"></div>
    <button class="btn btn-primary btn-block" style="margin-top:.75rem"
      onclick="submitCreateProfile('${type}')">Criar perfil</button>`;
  window.innerWidth < 768 ? openSheet(html) : openModal(html);
}

async function submitCreateProfile(type) {
  const name = (el("cp-name")?.value || "").trim();
  if (!name) { el("cp-error").textContent = "Nome é obrigatório."; return; }

  const r = await post("/api/profiles", {
    profile_type: type, display_name: name,
    description:  el("cp-desc")?.value?.trim()  || "",
    address:      el("cp-addr")?.value?.trim()  || "",
    city:         el("cp-city")?.value?.trim()  || "",
    state:        el("cp-state")?.value?.trim().toUpperCase() || "",
    phone:        el("cp-phone")?.value?.trim() || "",
    accepts_booking: el("cp-booking")?.checked  || false,
  });
  if (!r.ok) { el("cp-error").textContent = r.error; return; }

  State.user.profile_id = r.data.id;
  closeSheet(); closeModal();
  toast("Perfil criado com sucesso!", "success");
  navigate("account");
}

// ─── TAB genérica ─────────────────────────────────────────────────────────────

function switchTab(tabId, btn) {
  const container = btn.closest(".page-account");
  container.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
  container.querySelectorAll(".tab-panel").forEach(p => p.classList.add("hidden"));
  btn.classList.add("active");
  el(tabId)?.classList.remove("hidden");
}

// ─── NOTIFICATIONS ────────────────────────────────────────────────────────────

async function renderNotifications() {
  if (!State.user) { navigate("login"); return; }
  el("app").innerHTML = renderTemplate("tpl-notifications");

  const r = await get("/api/notifications");
  const c = el("notif-list");
  if (!r.ok || !r.data.length) {
    c.innerHTML = `<div class="empty-state"><div class="empty-state-icon">🔔</div><h3>Sem notificações</h3></div>`;
    return;
  }
  c.innerHTML = r.data.map(n => `
    <div class="notif-item${n.is_read ? "" : " unread"}">
      <div class="notif-dot${n.is_read ? " read" : ""}"></div>
      <div>
        <div class="notif-title">${n.title}</div>
        <div class="notif-body">${n.body || ""}</div>
        <div class="notif-time">${timeAgo(n.created_at)}</div>
      </div>
    </div>`).join("");
}

async function markAllRead() {
  await post("/api/notifications/read-all");
  const b1 = el("notif-badge"), b2 = el("bnav-badge");
  if (b1) b1.style.display = "none";
  if (b2) b2.style.display = "none";
  if (State.user) State.user.unread_notifications = 0;
  toast("Notificações marcadas como lidas.", "info");
  renderNotifications();
}

// ─── ADMIN ────────────────────────────────────────────────────────────────────

async function renderAdmin() {
  if (!State.user || State.user.role !== "admin") { navigate("home"); return; }
  el("app").innerHTML = renderTemplate("tpl-admin");

  const [sR, rvR, rpR] = await Promise.all([
    get("/api/admin/stats"),
    get("/api/admin/pending-reviews"),
    get("/api/reports"),
  ]);

  if (sR.ok) {
    const s = sR.data;
    el("admin-stats-grid").innerHTML = [
      ["Usuários",        s.users],
      ["Perfis",          s.profiles],
      ["Selo TEA",        s.tea_verified],
      ["Avaliações pend.",s.reviews_pending],
      ["Denúncias",       s.reports_open],
      ["Agendamentos",    s.appointments],
    ].map(([l,v]) => `
      <div class="admin-stat-card">
        <div class="admin-stat-num">${v}</div>
        <div class="admin-stat-label">${l}</div>
      </div>`).join("");
  }

  const rvC = el("admin-reviews-list");
  if (rvR.ok && rvR.data?.length) {
    rvC.innerHTML = rvR.data.map(r => `
      <div class="admin-review-card">
        <div style="font-weight:700;font-size:.88rem">${r.author?.name || "?"} → Perfil #${r.profile_id}</div>
        <div style="font-size:.82rem;color:var(--text-muted);margin:.25rem 0">${r.body?.substring(0,120)}…</div>
        <div style="display:flex;gap:.4rem;flex-wrap:wrap">
          <button class="btn btn-success btn-xs" onclick="moderateReview(${r.id},'approved')">✅ Aprovar</button>
          <button class="btn btn-danger btn-xs"  onclick="moderateReview(${r.id},'rejected')">❌ Rejeitar</button>
        </div>
      </div>`).join("");
  } else {
    rvC.innerHTML = `<p class="text-muted" style="font-size:.88rem">Nenhuma avaliação pendente.</p>`;
  }

  const rpC = el("admin-reports-list");
  const open = (rpR.ok && rpR.data || []).filter(r => r.status === "open");
  if (open.length) {
    rpC.innerHTML = open.map(r => `
      <div class="admin-review-card">
        <div style="font-weight:700;font-size:.88rem">Denúncia #${r.id} · ${r.reason}</div>
        <div style="font-size:.82rem;color:var(--text-muted);margin:.25rem 0">${r.description?.substring(0,100)}</div>
        <div style="display:flex;gap:.4rem;flex-wrap:wrap">
          <button class="btn btn-primary btn-xs" onclick="resolveReport(${r.id},'in_review')">Em análise</button>
          <button class="btn btn-success btn-xs" onclick="resolveReport(${r.id},'resolved')">Resolver</button>
          <button class="btn btn-ghost btn-xs"   onclick="resolveReport(${r.id},'dismissed')">Dispensar</button>
        </div>
      </div>`).join("");
  } else {
    rpC.innerHTML = `<p class="text-muted" style="font-size:.88rem">Nenhuma denúncia aberta.</p>`;
  }
}

async function moderateReview(id, status) {
  const r = await post(`/api/reviews/${id}/moderate`, { status });
  if (!r.ok) { toast(r.error, "error"); return; }
  toast(`Avaliação ${status === "approved" ? "aprovada" : "rejeitada"}.`, "success");
  renderAdmin();
}
async function resolveReport(id, status) {
  const r = await put(`/api/reports/${id}`, { status });
  if (!r.ok) { toast(r.error, "error"); return; }
  toast("Denúncia atualizada.", "success");
  renderAdmin();
}

// ─── PWA install prompt ───────────────────────────────────────────────────────

let _deferredInstall = null;
window.addEventListener("beforeinstallprompt", (e) => {
  e.preventDefault();
  _deferredInstall = e;
  // Mostra banner de instalação após 3s se não estiver instalado
  setTimeout(showInstallBanner, 3000);
});

function showInstallBanner() {
  if (!_deferredInstall) return;
  const banner = document.createElement("div");
  banner.id = "install-banner";
  banner.style.cssText = `
    position:fixed;bottom:calc(var(--bottom-nav-h) + var(--safe-bottom) + .5rem);
    left:.75rem;right:.75rem;z-index:200;
    background:#1f2937;color:#fff;border-radius:14px;
    padding:.9rem 1rem;display:flex;align-items:center;gap:.75rem;
    box-shadow:0 4px 20px rgba(0,0,0,.3);font-size:.88rem;
  `;
  banner.innerHTML = `
    <span style="font-size:1.5rem">🧩</span>
    <div style="flex:1"><strong>Instalar ConnecTEA</strong><br><span style="font-size:.8rem;opacity:.8">Adicione à tela inicial para acesso rápido</span></div>
    <button onclick="installPWA()" style="background:var(--primary);color:#fff;border:none;border-radius:8px;padding:.4rem .85rem;font-weight:700;cursor:pointer;font-size:.85rem">Instalar</button>
    <button onclick="document.getElementById('install-banner').remove()" style="background:none;border:none;color:#9CA3AF;cursor:pointer;font-size:1.1rem;padding:0 .25rem">✕</button>
  `;
  document.body.appendChild(banner);
}

async function installPWA() {
  if (!_deferredInstall) return;
  _deferredInstall.prompt();
  const { outcome } = await _deferredInstall.userChoice;
  _deferredInstall = null;
  document.getElementById("install-banner")?.remove();
  if (outcome === "accepted") toast("ConnecTEA instalado com sucesso!", "success");
}

// ─── BOOT ─────────────────────────────────────────────────────────────────────

async function init() {
  // Suporte a deep-link via query string (PWA shortcuts)
  const urlPage = new URLSearchParams(window.location.search).get("page");

  try {
    const r = await get("/api/auth/me");
    if (r.ok) State.user = r.data;
  } catch (_) {}

  updateNav();
  navigate(urlPage || "home");
}

document.addEventListener("DOMContentLoaded", init);
