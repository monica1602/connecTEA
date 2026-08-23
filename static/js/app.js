/* ═══════════════════════════════════════════════
   ConnecTEA — Frontend SPA
   Cobre todas as RNs via chamadas à API Flask
═══════════════════════════════════════════════ */

"use strict";

// ─── Estado global ──────────────────────────────────────────────────────────
const State = {
  user: null,
  currentPage: "home",
  searchParams: { q: "", type: "", specialty_id: null, city: "", state: "", noise_max: 5, light_max: 5, movement_max: 5, tea_verified: false, page: 1 },
  specialties: [],
  sensoryFeatures: [],
};

// ─── Utils ───────────────────────────────────────────────────────────────────

async function api(method, path, body) {
  const opts = { method, headers: { "Content-Type": "application/json" }, credentials: "include" };
  if (body) opts.body = JSON.stringify(body);
  const res = await fetch(path, opts);
  return res.json();
}

const get  = (p)    => api("GET",    p);
const post = (p, b) => api("POST",   p, b);
const put  = (p, b) => api("PUT",    p, b);

function el(id) { return document.getElementById(id); }

function renderTemplate(id) {
  const tpl = document.getElementById(id);
  if (!tpl) return "";
  const clone = tpl.content.cloneNode(true);
  const div = document.createElement("div");
  div.appendChild(clone);
  return div.innerHTML;
}

function toast(msg, type = "info", duration = 3500) {
  const c = el("toast-container");
  const t = document.createElement("div");
  t.className = `toast ${type}`;
  t.textContent = msg;
  c.appendChild(t);
  setTimeout(() => t.remove(), duration);
}

function openModal(html) {
  el("modal-content").innerHTML = html;
  el("modal-overlay").classList.remove("hidden");
}
function closeModal(ev) {
  if (!ev || ev.target === el("modal-overlay")) {
    el("modal-overlay").classList.add("hidden");
  }
}

function timeAgo(iso) {
  if (!iso) return "";
  const d = new Date(iso);
  const diff = Math.round((Date.now() - d.getTime()) / 1000);
  if (diff < 60)  return "agora mesmo";
  if (diff < 3600) return `${Math.floor(diff / 60)} min atrás`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h atrás`;
  return d.toLocaleDateString("pt-BR");
}

function starsHTML(n, max = 5) {
  let s = "";
  for (let i = 1; i <= max; i++) s += `<span style="color:${i<=n?'#F59E0B':'#D1D5DB'}">★</span>`;
  return s;
}

function sensoryLabel(v) {
  const labels = { 1: "Muito baixa", 2: "Baixa", 3: "Moderada", 4: "Alta", 5: "Muito alta" };
  return labels[v] || "—";
}

function levelLabel(v) {
  const labels = { 1: "Muito baixo", 2: "Baixo", 3: "Moderado", 4: "Alto", 5: "Muito alto" };
  return labels[v] || "—";
}

function compatClass(v) {
  if (v >= 75) return "compat-high";
  if (v >= 45) return "compat-medium";
  return "compat-low";
}

function compatLabel(v) {
  if (v >= 75) return `✅ ${v}% compatível`;
  if (v >= 45) return `⚠️ ${v}% compatível`;
  return `❌ ${v}% compatível`;
}

function levelBarHTML(label, value) {
  const colors = ["lvl-1","lvl-2","lvl-3","lvl-4","lvl-5"];
  const pct = (value / 5) * 100;
  return `
    <div class="info-card">
      <div class="info-card-label">${label}</div>
      <div class="level-bar">
        <div class="level-bar-inner">
          <div class="level-bar-fill ${colors[value-1]}" style="width:${pct}%"></div>
        </div>
        <span style="font-size:.8rem;color:var(--text-muted);min-width:80px">${levelLabel(value)}</span>
      </div>
    </div>`;
}

function profileTypeEmoji(p) {
  const map = {
    "Psicologia": "🧠", "Fonoaudiologia": "🎙️", "Terapia Ocupacional": "🛠️",
    "Fisioterapia": "🏃", "Neurologia": "⚡", "Nutrição": "🥗",
    "Odontologia": "🦷", "ABA / Análise do Comportamento": "📊",
    "Educação Especial": "📚", "Salão de Beleza": "✂️",
    "Restaurante": "🍽️", "Academia / Atividade Física": "💪",
    "Escola / Centro Educacional": "🏫", "Clínica Multidisciplinar": "🏥",
    "Espaço de Lazer": "⭐",
  };
  if (p.specialties && p.specialties.length > 0) {
    return map[p.specialties[0].name] || (p.profile_type === "establishment" ? "🏠" : "👤");
  }
  return p.profile_type === "establishment" ? "🏠" : "👤";
}

// ─── Navegação SPA ──────────────────────────────────────────────────────────

function navigate(page, opts = {}) {
  State.currentPage = page;
  const app = el("app");
  app.innerHTML = `<div class="loading"><div class="spinner"></div></div>`;
  renderPage(page, opts);
  window.scrollTo({ top: 0, behavior: "smooth" });
}

async function renderPage(page, opts) {
  const app = el("app");

  switch (page) {
    case "home":          await renderHome(); break;
    case "search":        await renderSearch(opts); break;
    case "profile":       await renderProfile(opts.id); break;
    case "login":         renderAuthPage("login"); break;
    case "register":      renderAuthPage("register"); break;
    case "sensory":       await renderSensory(); break;
    case "account":       await renderAccount(); break;
    case "notifications": await renderNotifications(); break;
    case "about":         app.innerHTML = renderTemplate("tpl-about"); break;
    case "admin":         await renderAdmin(); break;
    default:              app.innerHTML = `<div class="empty-state"><div class="empty-state-icon">🔍</div><h3>Página não encontrada</h3></div>`;
  }
  updateNav();
}

// ─── Header / Nav ────────────────────────────────────────────────────────────

function updateNav() {
  const loggedIn = !!State.user;
  const u = State.user;

  el("btn-login").style.display  = loggedIn ? "none" : "";
  el("btn-signup").style.display = loggedIn ? "none" : "";
  el("btn-logout").style.display = loggedIn ? "" : "none";
  el("btn-notif").style.display  = loggedIn ? "flex" : "none";

  const navAuth = el("nav-auth");
  if (loggedIn) {
    navAuth.innerHTML = `
      <a class="nav-link" onclick="navigate('account')">👤 ${u.name.split(" ")[0]}</a>
      ${u.role === "admin" ? `<a class="nav-link" onclick="navigate('admin')">🛡️ Admin</a>` : ""}
      <a class="nav-link" onclick="navigate('sensory')">🧩 Perfil Sensorial</a>
    `;
    if (u.unread_notifications > 0) {
      const badge = el("notif-badge");
      badge.textContent = u.unread_notifications;
      badge.style.display = "";
    }
  } else {
    navAuth.innerHTML = "";
  }
}

function toggleMobileNav() {
  const nav = el("main-nav");
  nav.style.display = nav.style.display === "flex" ? "none" : "flex";
}

function toggleFilters() {
  const fp = el("filters-panel");
  if (fp) fp.classList.toggle("open");
}

// ─── HOME ────────────────────────────────────────────────────────────────────

async function renderHome() {
  el("app").innerHTML = renderTemplate("tpl-home");

  // Stats
  try {
    const r = await get("/api/search?per_page=100");
    if (r.ok) {
      el("stat-profiles").textContent = r.total || 0;
      const verified = r.data ? r.data.filter(p => p.tea_verified).length : 0;
      el("stat-verified").textContent = verified;
      const reviews = r.data ? r.data.reduce((s, p) => s + (p.review_count || 0), 0) : 0;
      el("stat-reviews").textContent = reviews;
    }
  } catch(_) {}

  // Destaques
  try {
    const r = await get("/api/search?per_page=6&tea_verified=1");
    const grid = el("home-featured");
    if (r.ok && r.data && r.data.length > 0) {
      grid.innerHTML = r.data.map(p => profileCardHTML(p)).join("");
    } else {
      const r2 = await get("/api/search?per_page=6");
      if (r2.ok && r2.data) grid.innerHTML = r2.data.map(p => profileCardHTML(p)).join("");
    }
  } catch(_) {}
}

function doHeroSearch() {
  const q = (el("hero-search-input")?.value || "").trim();
  State.searchParams.q = q;
  navigate("search");
}

function quickSearch(specialty) {
  State.searchParams.q = specialty;
  navigate("search");
}

// ─── SEARCH ─────────────────────────────────────────────────────────────────

async function renderSearch(opts) {
  el("app").innerHTML = renderTemplate("tpl-search");

  // Carrega especialidades no select
  const specSelect = el("f-specialty");
  if (State.specialties.length === 0) {
    const r = await get("/api/specialties");
    if (r.ok) State.specialties = r.data;
  }
  State.specialties.forEach(s => {
    const opt = document.createElement("option");
    opt.value = s.id; opt.textContent = s.name;
    specSelect.appendChild(opt);
  });

  // Preenche search input com query salva
  if (State.searchParams.q) el("search-input").value = State.searchParams.q;
  if (State.searchParams.city)  el("f-city").value  = State.searchParams.city;
  if (State.searchParams.state) el("f-state").value = State.searchParams.state;

  // Inicializa labels dos range sliders
  updateRangeLabel("f-noise",    "noise-val");
  updateRangeLabel("f-light",    "light-val");
  updateRangeLabel("f-movement", "movement-val");

  await runSearch();
}

function updateRangeLabel(inputId, labelId) {
  const v = parseInt(el(inputId)?.value || "5");
  const lbl = el(labelId);
  if (!lbl) return;
  const labels = { 1:"Muito baixo", 2:"Baixo", 3:"Moderado", 4:"Alto", 5:"Qualquer" };
  lbl.textContent = v === 5 ? "Qualquer" : labels[v];
}

function setTypeFilter(btn, type) {
  document.querySelectorAll(".filter-type-btn").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
  State.searchParams.type = type;
}

function clearFilters() {
  State.searchParams = { q: "", type: "", specialty_id: null, city: "", state: "", noise_max: 5, light_max: 5, movement_max: 5, tea_verified: false, page: 1 };
  el("search-input").value = "";
  el("f-city").value = "";
  el("f-state").value = "";
  el("f-specialty").value = "";
  el("f-noise").value = 5; updateRangeLabel("f-noise","noise-val");
  el("f-light").value = 5; updateRangeLabel("f-light","light-val");
  el("f-movement").value = 5; updateRangeLabel("f-movement","movement-val");
  el("f-verified").checked = false;
  document.querySelectorAll(".filter-type-btn").forEach(b => b.classList.remove("active"));
  document.querySelector("[data-type='']")?.classList.add("active");
  runSearch();
}

async function runSearch() {
  const results = el("search-results");
  const meta    = el("search-meta");
  if (!results) return;

  results.innerHTML = `<div class="loading" style="grid-column:1/-1"><div class="spinner"></div></div>`;

  // Lê filtros dos controles se estiverem presentes
  if (el("search-input")) State.searchParams.q    = el("search-input").value.trim();
  if (el("f-city"))        State.searchParams.city  = el("f-city").value.trim();
  if (el("f-state"))       State.searchParams.state = el("f-state").value.trim().toUpperCase();
  if (el("f-specialty"))   State.searchParams.specialty_id = el("f-specialty").value || null;
  if (el("f-noise"))       State.searchParams.noise_max    = parseInt(el("f-noise").value);
  if (el("f-light"))       State.searchParams.light_max    = parseInt(el("f-light").value);
  if (el("f-movement"))    State.searchParams.movement_max = parseInt(el("f-movement").value);
  if (el("f-verified"))    State.searchParams.tea_verified = el("f-verified").checked;

  const p = State.searchParams;
  const qs = new URLSearchParams();
  if (p.q)            qs.set("q",            p.q);
  if (p.type)         qs.set("type",         p.type);
  if (p.specialty_id) qs.set("specialty_id", p.specialty_id);
  if (p.city)         qs.set("city",         p.city);
  if (p.state)        qs.set("state",        p.state);
  if (p.noise_max    < 5) qs.set("noise_max",    p.noise_max);
  if (p.light_max    < 5) qs.set("light_max",    p.light_max);
  if (p.movement_max < 5) qs.set("movement_max", p.movement_max);
  if (p.tea_verified)     qs.set("tea_verified", "1");
  qs.set("page",     p.page || 1);
  qs.set("per_page", 12);

  const r = await get(`/api/search?${qs.toString()}`);

  if (!r.ok) {
    results.innerHTML = `<div class="empty-state" style="grid-column:1/-1"><div class="empty-state-icon">⚠️</div><h3>Erro ao buscar</h3></div>`;
    return;
  }

  if (meta) {
    meta.textContent = r.total === 0
      ? "Nenhum resultado encontrado."
      : `${r.total} resultado${r.total !== 1 ? "s" : ""} encontrado${r.total !== 1 ? "s" : ""}`;
  }

  if (r.data.length === 0) {
    results.innerHTML = `
      <div class="empty-state" style="grid-column:1/-1">
        <div class="empty-state-icon">🔍</div>
        <h3>Nenhum resultado</h3>
        <p>Tente ajustar os filtros ou a busca.</p>
      </div>`;
    return;
  }

  results.innerHTML = r.data.map(p => profileCardHTML(p)).join("");

  // Paginação
  const pgContainer = el("search-pagination");
  if (pgContainer && r.pages > 1) {
    let html = "";
    for (let i = 1; i <= r.pages; i++) {
      html += `<button class="page-btn${i === r.page ? " active" : ""}" onclick="goToPage(${i})">${i}</button>`;
    }
    pgContainer.innerHTML = html;
  }
}

function goToPage(n) {
  State.searchParams.page = n;
  runSearch();
  el("search-main")?.scrollTo({ top: 0, behavior: "smooth" });
}

// ─── Profile Card ─────────────────────────────────────────────────────────────

function profileCardHTML(p) {
  const emoji = profileTypeEmoji(p);
  const typeLabel = p.profile_type === "professional" ? "Profissional" : "Estabelecimento";
  const typeClass = p.profile_type === "establishment" ? "establishment" : "";
  const ratingHTML = p.avg_rating
    ? `${starsHTML(Math.round(p.avg_rating))} <span class="rating-val">${p.avg_rating}</span> <span class="review-count">(${p.review_count})</span>`
    : `<span class="review-count">Sem avaliações</span>`;
  const sealHTML = p.tea_verified
    ? `<span class="seal-badge">✅ Selo TEA</span>`
    : "";
  const compatHTML = (p.compatibility !== null && p.compatibility !== undefined)
    ? `<span class="compat-badge ${compatClass(p.compatibility)}">${compatLabel(p.compatibility)}</span>`
    : "";

  return `
    <div class="card" onclick="navigate('profile',{id:${p.id}})">
      <div class="card-cover">${emoji}</div>
      <div class="card-body">
        <span class="card-type-badge ${typeClass}">${typeLabel}</span>
        <div class="card-title">${p.display_name}</div>
        <div class="card-desc">${p.description || ""}</div>
        <div class="card-meta">
          <span class="stars">${ratingHTML}</span>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:.4rem;margin-top:.5rem">
          ${sealHTML}
          ${compatHTML}
        </div>
        ${p.city ? `<div class="card-location">📍 ${p.city}${p.state ? ", "+p.state : ""}</div>` : ""}
      </div>
    </div>`;
}

// ─── PROFILE PAGE ─────────────────────────────────────────────────────────────

async function renderProfile(id) {
  const r = await get(`/api/profiles/${id}`);
  if (!r.ok) {
    el("app").innerHTML = `<div class="empty-state"><div class="empty-state-icon">😔</div><h3>Perfil não encontrado</h3></div>`;
    return;
  }
  const p = r.data;
  const emoji = profileTypeEmoji(p);
  const typeLabel = p.profile_type === "professional" ? "Profissional" : "Estabelecimento";
  const sealBadge = p.tea_verified
    ? `<span class="seal-badge">✅ Selo TEA ConnecTEA</span>`
    : `<span class="seal-badge seal-badge-pending">⏳ Verificação pendente</span>`;
  const compatBadge = (p.compatibility !== null && p.compatibility !== undefined)
    ? `<span class="compat-badge ${compatClass(p.compatibility)}">${compatLabel(p.compatibility)}</span>` : "";

  const specialtiesHTML = p.specialties.map(s => `<span class="feature-pill">${s.name}</span>`).join("");
  const featuresHTML    = p.sensory_features.map(f => `<span class="feature-pill">${f.label}</span>`).join("");

  const html = `
    <div class="page-profile">
      <div class="profile-cover">${emoji}</div>
      <div class="profile-header">
        <div class="profile-logo">${emoji}</div>
        <div class="profile-title-area">
          <div class="profile-name">${p.display_name}</div>
          <div class="profile-badges">
            <span class="card-type-badge${p.profile_type==="establishment"?" establishment":""}">${typeLabel}</span>
            ${sealBadge}
            ${compatBadge}
          </div>
        </div>
        <div style="margin-left:auto;margin-bottom:.5rem;display:flex;gap:.5rem;flex-wrap:wrap">
          ${p.phone ? `<a class="btn btn-outline btn-sm" href="tel:${p.phone}">📞 Ligar</a>` : ""}
          ${p.whatsapp ? `<a class="btn btn-success btn-sm" href="https://wa.me/55${p.whatsapp.replace(/\D/g,'')}" target="_blank">💬 WhatsApp</a>` : ""}
          ${State.user ? `<button class="btn btn-ghost btn-sm" onclick="openReportModal(${p.id})">🚩 Denunciar</button>` : ""}
        </div>
      </div>

      <div class="profile-body">
        <div class="profile-tabs">
          <div class="profile-tab active" onclick="switchProfileTab('tab-overview',this)">Visão geral</div>
          <div class="profile-tab" onclick="switchProfileTab('tab-environment',this)">Ambiente</div>
          <div class="profile-tab" onclick="switchProfileTab('tab-reviews',this)">Avaliações (${p.review_count})</div>
          ${p.accepts_booking ? `<div class="profile-tab" onclick="switchProfileTab('tab-booking',this)">Agendar</div>` : ""}
        </div>

        <!-- Visão geral -->
        <div id="tab-overview" class="tab-panel">
          <p style="margin-bottom:1.25rem;color:var(--text-muted)">${p.description || ""}</p>
          <div class="info-grid">
            ${p.city ? `<div class="info-card"><div class="info-card-label">Localização</div><div class="info-card-value">📍 ${p.city}${p.state ? ", "+p.state : ""}</div></div>` : ""}
            ${p.phone ? `<div class="info-card"><div class="info-card-label">Telefone</div><div class="info-card-value">${p.phone}</div></div>` : ""}
            ${p.website ? `<div class="info-card"><div class="info-card-label">Site</div><div class="info-card-value"><a href="${p.website}" target="_blank">${p.website}</a></div></div>` : ""}
          </div>
          ${specialtiesHTML ? `<h3 style="margin:1rem 0 .6rem">Especialidades</h3><div class="features-grid">${specialtiesHTML}</div>` : ""}
          ${featuresHTML ? `<h3 style="margin:1rem 0 .6rem">Recursos de acessibilidade</h3><div class="features-grid">${featuresHTML}</div>` : ""}
        </div>

        <!-- Ambiente -->
        <div id="tab-environment" class="tab-panel hidden">
          <div class="info-grid">
            ${levelBarHTML("Nível de ruído",       p.noise_level)}
            ${levelBarHTML("Intensidade de luz",   p.light_level)}
            ${levelBarHTML("Movimentação",         p.movement_level)}
          </div>
          ${p.routine_notes ? `<div class="info-card" style="margin-top:.75rem"><div class="info-card-label">Rotina e previsibilidade</div><p style="font-size:.9rem">${p.routine_notes}</p></div>` : ""}
          ${p.sensory_notes ? `<div class="info-card" style="margin-top:.75rem"><div class="info-card-label">Outros estímulos sensoriais</div><p style="font-size:.9rem">${p.sensory_notes}</p></div>` : ""}
          ${p.last_info_update ? `<p style="font-size:.78rem;color:var(--text-light);margin-top:.75rem">Atualizado em: ${new Date(p.last_info_update).toLocaleDateString("pt-BR")}</p>` : ""}
        </div>

        <!-- Avaliações -->
        <div id="tab-reviews" class="tab-panel hidden">
          <div id="reviews-container">
            <div class="loading"><div class="spinner"></div></div>
          </div>
          ${State.user ? reviewFormHTML(p.id) : `<p class="text-muted" style="margin-top:1rem"><a onclick="navigate('login')">Entre</a> para deixar uma avaliação.</p>`}
        </div>

        <!-- Agendamento -->
        ${p.accepts_booking ? `
        <div id="tab-booking" class="tab-panel hidden">
          ${bookingFormHTML(p)}
        </div>` : ""}
      </div>
    </div>`;

  el("app").innerHTML = html;

  // Carrega avaliações
  loadReviews(p.id);
}

function switchProfileTab(tabId, btn) {
  document.querySelectorAll(".profile-tab").forEach(t => t.classList.remove("active"));
  document.querySelectorAll("#app .tab-panel").forEach(t => t.classList.add("hidden"));
  btn.classList.add("active");
  el(tabId)?.classList.remove("hidden");
}

async function loadReviews(profileId) {
  const c = el("reviews-container");
  if (!c) return;
  const r = await get(`/api/profiles/${profileId}/reviews`);
  if (!r.ok || r.data.length === 0) {
    c.innerHTML = `<div class="empty-state"><div class="empty-state-icon">💬</div><h3>Nenhuma avaliação ainda</h3><p>Seja o primeiro a avaliar!</p></div>`;
    return;
  }

  c.innerHTML = `<div class="reviews-list">${r.data.map(rv => reviewCardHTML(rv)).join("")}</div>`;
}

function reviewCardHTML(rv) {
  const isTeaOrFamily = ["tea","family"].includes(rv.reviewer_role);
  const teaBadge = isTeaOrFamily ? `<span class="review-tea-badge">${rv.reviewer_role === "tea" ? "TEA" : "Familiar"}</span>` : "";
  const authorInitial = rv.author?.name?.[0] || "?";
  return `
    <div class="review-card">
      <div class="review-header">
        <div class="review-avatar">${authorInitial}</div>
        <div>
          <div class="review-author-name">${rv.author?.name || "Anônimo"} ${teaBadge}</div>
          <div class="review-author-role">${starsHTML(rv.rating)} <span class="review-date">${timeAgo(rv.created_at)}</span></div>
        </div>
      </div>
      ${rv.title ? `<div class="review-title">${rv.title}</div>` : ""}
      <div class="review-body">${rv.body}</div>
      <div class="review-hash">🔐 ${rv.content_hash?.substring(0,16)}…</div>
      ${State.user ? `<button class="btn btn-xs btn-ghost" style="margin-top:.4rem" onclick="openReportReviewModal(${rv.id})">🚩 Denunciar avaliação</button>` : ""}
    </div>`;
}

function reviewFormHTML(profileId) {
  return `
    <div class="review-form" style="margin-top:1.5rem">
      <h3>Deixe sua avaliação</h3>
      <label>Nota geral</label>
      <div class="star-input" id="star-input-${profileId}">
        ${[1,2,3,4,5].map(i => `<button type="button" class="star-btn" data-v="${i}" onclick="setStarRating(${profileId},${i})">★</button>`).join("")}
      </div>
      <input type="hidden" id="review-rating-${profileId}" value="0" />
      <label>Título (opcional)</label>
      <input type="text" id="review-title-${profileId}" placeholder="Resumo da sua experiência" />
      <label>Sua avaliação</label>
      <textarea id="review-body-${profileId}" rows="4" placeholder="Descreva sua experiência com este local ou profissional…"></textarea>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:.75rem;margin-top:.75rem">
        <div><label>Ruído</label><select id="rr-noise-${profileId}"><option value="">—</option>${[1,2,3,4,5].map(i=>`<option value="${i}">${i} — ${levelLabel(i)}</option>`).join("")}</select></div>
        <div><label>Iluminação</label><select id="rr-light-${profileId}"><option value="">—</option>${[1,2,3,4,5].map(i=>`<option value="${i}">${i} — ${levelLabel(i)}</option>`).join("")}</select></div>
        <div><label>Movimentação</label><select id="rr-move-${profileId}"><option value="">—</option>${[1,2,3,4,5].map(i=>`<option value="${i}">${i} — ${levelLabel(i)}</option>`).join("")}</select></div>
        <div><label>Preparo da equipe</label><select id="rr-staff-${profileId}"><option value="">—</option>${[1,2,3,4,5].map(i=>`<option value="${i}">${i} — ${levelLabel(i)}</option>`).join("")}</select></div>
      </div>
      <div class="form-error" id="review-error-${profileId}"></div>
      <button class="btn btn-primary" style="margin-top:.75rem" onclick="submitReview(${profileId})">Enviar avaliação</button>
    </div>`;
}

function setStarRating(profileId, n) {
  el(`review-rating-${profileId}`).value = n;
  document.querySelectorAll(`#star-input-${profileId} .star-btn`).forEach(btn => {
    btn.classList.toggle("active", parseInt(btn.dataset.v) <= n);
  });
}

async function submitReview(profileId) {
  const rating    = parseInt(el(`review-rating-${profileId}`)?.value || "0");
  const body      = el(`review-body-${profileId}`)?.value?.trim() || "";
  const title     = el(`review-title-${profileId}`)?.value?.trim() || "";
  const errEl     = el(`review-error-${profileId}`);
  const noiseR    = el(`rr-noise-${profileId}`)?.value;
  const lightR    = el(`rr-light-${profileId}`)?.value;
  const moveR     = el(`rr-move-${profileId}`)?.value;
  const staffR    = el(`rr-staff-${profileId}`)?.value;

  if (!rating) { errEl.textContent = "Selecione uma nota."; return; }
  if (body.length < 10) { errEl.textContent = "Escreva ao menos 10 caracteres."; return; }
  errEl.textContent = "";

  const r = await post(`/api/profiles/${profileId}/reviews`, {
    rating, body, title,
    noise_rating:    noiseR    ? parseInt(noiseR)    : null,
    light_rating:    lightR    ? parseInt(lightR)    : null,
    movement_rating: moveR     ? parseInt(moveR)     : null,
    staff_rating:    staffR    ? parseInt(staffR)    : null,
  });

  if (!r.ok) { errEl.textContent = r.error; return; }

  toast("Avaliação enviada com sucesso!", "success");
  loadReviews(profileId);
  // Limpa form
  el(`review-body-${profileId}`).value  = "";
  el(`review-title-${profileId}`).value = "";
  el(`review-rating-${profileId}`).value = "0";
  document.querySelectorAll(`#star-input-${profileId} .star-btn`).forEach(b => b.classList.remove("active"));
}

function bookingFormHTML(p) {
  return `
    <div class="booking-box">
      <h3>Solicitar agendamento</h3>
      <label>Serviço desejado</label>
      <input type="text" id="bk-service" placeholder="Ex: Consulta, corte de cabelo…" />
      <div class="form-row">
        <div><label>Data</label><input type="date" id="bk-date" min="${new Date().toISOString().split('T')[0]}" /></div>
        <div><label>Horário</label><input type="time" id="bk-time" /></div>
      </div>
      <label>Observações / necessidades especiais</label>
      <textarea id="bk-notes" rows="3" placeholder="Informe necessidades específicas para que o local possa se preparar…"></textarea>
      <div class="form-error" id="bk-error"></div>
      <button class="btn btn-primary" style="margin-top:.75rem" onclick="submitBooking(${p.id})">
        ${State.user ? "Solicitar agendamento" : "Entre para agendar"}
      </button>
    </div>`;
}

async function submitBooking(profileId) {
  if (!State.user) { navigate("login"); return; }
  const service = el("bk-service")?.value?.trim() || "";
  const date    = el("bk-date")?.value || "";
  const time    = el("bk-time")?.value || "";
  const notes   = el("bk-notes")?.value?.trim() || "";
  const errEl   = el("bk-error");

  if (!date || !time) { errEl.textContent = "Selecione data e horário."; return; }
  errEl.textContent = "";

  const r = await post(`/api/profiles/${profileId}/appointments`, { service_desc: service, date, time, notes });
  if (!r.ok) { errEl.textContent = r.error; return; }

  toast("Agendamento solicitado! Aguarde a confirmação.", "success");
  el("bk-date").value = "";
  el("bk-time").value = "";
  el("bk-service").value = "";
  el("bk-notes").value  = "";
}

// ─── REPORT MODALS ───────────────────────────────────────────────────────────

function openReportModal(profileId) {
  openModal(`
    <h2>Denunciar perfil</h2>
    <p style="margin:.75rem 0;color:var(--text-muted)">Ajude a manter a qualidade e veracidade das informações da plataforma.</p>
    <label>Motivo</label>
    <select id="rep-reason">
      <option value="false_info">Informações falsas sobre o ambiente</option>
      <option value="mismatch">O local não corresponde ao descrito</option>
      <option value="other">Outro</option>
    </select>
    <label>Descrição</label>
    <textarea id="rep-desc" rows="3" placeholder="Descreva o problema com detalhes…"></textarea>
    <div class="form-error" id="rep-error"></div>
    <button class="btn btn-danger" style="margin-top:.75rem;width:100%" onclick="submitReport(${profileId}, null)">Enviar denúncia</button>
  `);
}

function openReportReviewModal(reviewId) {
  openModal(`
    <h2>Denunciar avaliação</h2>
    <label>Motivo</label>
    <select id="rep-reason">
      <option value="offensive_review">Avaliação ofensiva ou inadequada</option>
      <option value="false_info">Informação falsa</option>
      <option value="other">Outro</option>
    </select>
    <label>Descrição</label>
    <textarea id="rep-desc" rows="3" placeholder="Descreva o problema…"></textarea>
    <div class="form-error" id="rep-error"></div>
    <button class="btn btn-danger" style="margin-top:.75rem;width:100%" onclick="submitReport(null, ${reviewId})">Enviar denúncia</button>
  `);
}

async function submitReport(profileId, reviewId) {
  const reason = el("rep-reason")?.value;
  const desc   = el("rep-desc")?.value?.trim() || "";
  if (desc.length < 10) { el("rep-error").textContent = "Descreva o problema com ao menos 10 caracteres."; return; }

  const r = await post("/api/reports", { reason, description: desc, profile_id: profileId, review_id: reviewId });
  if (!r.ok) { el("rep-error").textContent = r.error; return; }

  closeModal();
  toast("Denúncia enviada. Nossa equipe irá analisar.", "success");
}

// ─── AUTH ────────────────────────────────────────────────────────────────────

function renderAuthPage(which) {
  el("app").innerHTML = renderTemplate(`tpl-${which}`);
}

async function doLogin(ev) {
  ev.preventDefault();
  const email    = el("login-email")?.value?.trim() || "";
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
  const name     = el("reg-name")?.value?.trim() || "";
  const email    = el("reg-email")?.value?.trim() || "";
  const password = el("reg-password")?.value || "";
  const role     = el("reg-role")?.value || "community";
  const city     = el("reg-city")?.value?.trim() || "";
  const state    = el("reg-state")?.value?.trim().toUpperCase() || "";
  const errEl    = el("reg-error");

  const r = await post("/api/auth/register", { name, email, password, role, city, state });
  if (!r.ok) { errEl.textContent = r.error; return; }

  State.user = r.data;
  toast("Conta criada com sucesso! Complete seu perfil sensorial.", "success");

  if (["tea","family"].includes(role)) navigate("sensory");
  else navigate("home");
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

// ─── SENSORY PROFILE ────────────────────────────────────────────────────────

async function renderSensory() {
  if (!State.user) { navigate("login"); return; }
  el("app").innerHTML = renderTemplate("tpl-sensory");

  const r = await get("/api/user/sensory-profile");
  if (r.ok && r.data && Object.keys(r.data).length > 0) {
    const sp = r.data;
    el("s-auditory").value  = sp.auditory_sensitivity  || 3;
    el("s-visual").value    = sp.visual_sensitivity    || 3;
    el("s-tactile").value   = sp.tactile_sensitivity   || 3;
    el("s-olfactory").value = sp.olfactory_sensitivity || 3;
    el("s-movement").value  = sp.movement_sensitivity  || 3;
    el("s-comm").value      = sp.communication_notes || "";
    el("s-notes").value     = sp.notes || "";
    ["auditory","visual","tactile","olfactory","movement"].forEach(k => {
      updateSensLabel(el(`s-${k}`), `s-${k}-val`);
    });
  }
}

function updateSensLabel(input, labelId) {
  const v = parseInt(input.value);
  const lbl = typeof labelId === "string" ? el(labelId) : labelId;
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

// ─── ACCOUNT ────────────────────────────────────────────────────────────────

async function renderAccount() {
  if (!State.user) { navigate("login"); return; }
  el("app").innerHTML = renderTemplate("tpl-account");

  const u = State.user;
  el("acc-name").value  = u.name || "";
  el("acc-city").value  = u.city || "";
  el("acc-state").value = u.state || "";
  el("acc-bio").value   = u.bio || "";
  el("acc-phone").value = u.phone || "";

  // Mostrar aba de perfil se for prof/estabelecimento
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
  State.user.name  = body.name;
  State.user.city  = body.city;
  State.user.state = body.state;
  toast("Dados salvos!", "success");
  updateNav();
}

async function loadAppointments() {
  const c = el("appointments-list");
  if (!c) return;
  const r = await get("/api/appointments");
  if (!r.ok || r.data.length === 0) {
    c.innerHTML = `<div class="empty-state"><div class="empty-state-icon">📅</div><h3>Nenhum agendamento</h3></div>`;
    return;
  }
  const statusLabel = { pending:"Aguardando", confirmed:"Confirmado", cancelled:"Cancelado", completed:"Concluído" };
  c.innerHTML = r.data.map(a => `
    <div class="appt-card">
      <div>
        <div class="appt-info">${a.profile_name || "Perfil"}</div>
        <div class="appt-meta">📅 ${a.date ? new Date(a.date).toLocaleDateString("pt-BR") : "—"} às ${a.time || "—"}${a.service_desc ? " · " + a.service_desc : ""}</div>
      </div>
      <span class="appt-status status-${a.status}">${statusLabel[a.status] || a.status}</span>
    </div>`).join("");
}

async function loadMyProfile() {
  const c = el("my-profile-section");
  if (!c) return;
  const r = await get(`/api/profiles/${State.user.profile_id}`);
  if (!r.ok) {
    c.innerHTML = `
      <p style="color:var(--text-muted);margin-bottom:1rem">Você ainda não criou seu perfil público.</p>
      <button class="btn btn-primary" onclick="openCreateProfileModal()">Criar perfil</button>`;
    return;
  }
  const p = r.data;
  c.innerHTML = `
    <div class="info-card" style="margin-bottom:1rem">
      <div class="info-card-label">Seu perfil público</div>
      <div class="info-card-value">${p.display_name}</div>
    </div>
    <button class="btn btn-outline" onclick="navigate('profile',{id:${p.id}})">Ver perfil</button>
    <button class="btn btn-primary" style="margin-left:.5rem" onclick="openEditProfileModal(${p.id})">Editar</button>
  `;
}

function openCreateProfileModal() {
  const u = State.user;
  const type = u.role === "establishment" ? "establishment" : "professional";
  openModal(`
    <h2>Criar perfil público</h2>
    <label>Nome do perfil</label>
    <input type="text" id="cp-name" value="${u.name}" />
    <label>Descrição</label>
    <textarea id="cp-desc" rows="3" placeholder="Descreva seu serviço e como você atende pessoas com TEA…"></textarea>
    <label>Endereço</label>
    <input type="text" id="cp-addr" placeholder="Rua, número, bairro" />
    <div class="form-row">
      <div><label>Cidade</label><input type="text" id="cp-city" value="${u.city||""}" /></div>
      <div><label>Estado</label><input type="text" id="cp-state" value="${u.state||""}" maxlength="2" /></div>
    </div>
    <label>Telefone</label>
    <input type="text" id="cp-phone" value="${u.phone||""}" />
    <label class="filter-check" style="margin-top:.75rem">
      <input type="checkbox" id="cp-booking" />
      <span>Aceita agendamentos pela plataforma</span>
    </label>
    <div class="form-error" id="cp-error"></div>
    <button class="btn btn-primary" style="margin-top:1rem;width:100%" onclick="submitCreateProfile('${type}')">Criar perfil</button>
  `);
}

async function submitCreateProfile(type) {
  const name = el("cp-name")?.value?.trim();
  const desc = el("cp-desc")?.value?.trim();
  if (!name) { el("cp-error").textContent = "Nome é obrigatório."; return; }

  const r = await post("/api/profiles", {
    profile_type:    type,
    display_name:    name,
    description:     desc,
    address:         el("cp-addr")?.value?.trim() || "",
    city:            el("cp-city")?.value?.trim() || "",
    state:           el("cp-state")?.value?.trim().toUpperCase() || "",
    phone:           el("cp-phone")?.value?.trim() || "",
    accepts_booking: el("cp-booking")?.checked || false,
  });

  if (!r.ok) { el("cp-error").textContent = r.error; return; }
  State.user.profile_id = r.data.id;
  closeModal();
  toast("Perfil criado com sucesso!", "success");
  navigate("account");
}

function openEditProfileModal(profileId) {
  navigate("profile", { id: profileId });
}

// ─── TABS genérica ───────────────────────────────────────────────────────────

function switchTab(tabId, btn) {
  const container = btn.closest(".page-account") || document;
  container.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
  container.querySelectorAll(".tab-panel").forEach(p => p.classList.add("hidden"));
  btn.classList.add("active");
  el(tabId)?.classList.remove("hidden");
}

// ─── NOTIFICATIONS ───────────────────────────────────────────────────────────

async function renderNotifications() {
  if (!State.user) { navigate("login"); return; }
  el("app").innerHTML = renderTemplate("tpl-notifications");
  const r = await get("/api/notifications");
  const c = el("notif-list");
  if (!r.ok || r.data.length === 0) {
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
  el("notif-badge").style.display = "none";
  toast("Notificações marcadas como lidas.", "info");
  renderNotifications();
}

// ─── ADMIN ───────────────────────────────────────────────────────────────────

async function renderAdmin() {
  if (!State.user || State.user.role !== "admin") { navigate("home"); return; }
  el("app").innerHTML = renderTemplate("tpl-admin");

  const [statsR, reviewsR, reportsR] = await Promise.all([
    get("/api/admin/stats"),
    get("/api/admin/pending-reviews"),
    get("/api/reports"),
  ]);

  if (statsR.ok) {
    const s = statsR.data;
    el("admin-stats-grid").innerHTML = [
      ["Usuários",             s.users],
      ["Perfis",               s.profiles],
      ["Com Selo TEA",         s.tea_verified],
      ["Avaliações pendentes", s.reviews_pending],
      ["Denúncias abertas",    s.reports_open],
      ["Agendamentos",         s.appointments],
    ].map(([label, val]) => `
      <div class="admin-stat-card">
        <div class="admin-stat-num">${val}</div>
        <div class="admin-stat-label">${label}</div>
      </div>`).join("");
  }

  const revC = el("admin-reviews-list");
  if (reviewsR.ok && reviewsR.data.length > 0) {
    revC.innerHTML = reviewsR.data.map(r => `
      <div class="admin-review-card">
        <div style="font-weight:700">${r.author?.name || "Anônimo"} → ${r.profile_id}</div>
        <div style="margin:.3rem 0;color:var(--text-muted)">${r.body?.substring(0,120)}…</div>
        <div style="display:flex;gap:.5rem">
          <button class="btn btn-success btn-xs" onclick="moderateReview(${r.id},'approved')">✅ Aprovar</button>
          <button class="btn btn-danger btn-xs"  onclick="moderateReview(${r.id},'rejected')">❌ Rejeitar</button>
        </div>
      </div>`).join("");
  } else {
    revC.innerHTML = `<p class="text-muted">Nenhuma avaliação pendente.</p>`;
  }

  const repC = el("admin-reports-list");
  if (reportsR.ok && reportsR.data && reportsR.data.length > 0) {
    const open = reportsR.data.filter(r => r.status === "open");
    if (open.length > 0) {
      repC.innerHTML = open.map(r => `
        <div class="admin-review-card">
          <div style="font-weight:700">Denúncia #${r.id} · ${r.reason}</div>
          <div style="margin:.3rem 0;color:var(--text-muted)">${r.description?.substring(0,120)}</div>
          <div style="display:flex;gap:.5rem">
            <button class="btn btn-primary btn-xs" onclick="resolveReport(${r.id},'in_review')">Em análise</button>
            <button class="btn btn-success btn-xs" onclick="resolveReport(${r.id},'resolved')">Resolver</button>
            <button class="btn btn-ghost btn-xs"   onclick="resolveReport(${r.id},'dismissed')">Dispensar</button>
          </div>
        </div>`).join("");
    } else {
      repC.innerHTML = `<p class="text-muted">Nenhuma denúncia aberta.</p>`;
    }
  } else {
    repC.innerHTML = `<p class="text-muted">Nenhuma denúncia.</p>`;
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

// ─── BOOT ────────────────────────────────────────────────────────────────────

async function init() {
  // Verifica sessão existente
  try {
    const r = await get("/api/auth/me");
    if (r.ok) State.user = r.data;
  } catch(_) {}

  updateNav();
  navigate("home");
}

document.addEventListener("DOMContentLoaded", init);
