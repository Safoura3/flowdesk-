/*
 * FlowDesk — logique du tableau de bord.
 * Récupère les données via l'API REST et met à jour KPI, graphiques,
 * tableau des demandes et flux de notifications.
 */
const API = "/api";
let gStatut, gCategorie, gPriorite;

const PALETTE = {
  statut:   ["#f59e0b", "#4f46e5", "#10b981"],            // Nouvelle / En cours / Traitee
  priorite: ["#ef4444", "#f59e0b", "#3b82f6", "#9ca3af"], // Urgente / Haute / Moyenne / Basse
  categorie:["#4f46e5", "#ff6b57", "#10b981", "#f59e0b", "#8b5cf6", "#06b6d4"],
};

async function chargerStats() {
  const s = await (await fetch(`${API}/stats`)).json();
  document.getElementById("k-total").textContent = s.total;
  document.getElementById("k-urgentes").textContent = s.urgentes;
  document.getElementById("k-auto").textContent = s.taux_automatisation + "%";
  document.getElementById("k-traite").textContent = s.taux_traitement + "%";

  gStatut = donut(gStatut, "g-statut", s.par_statut, PALETTE.statut);
  gPriorite = donut(gPriorite, "g-priorite", s.par_priorite, PALETTE.priorite);
  gCategorie = barres(gCategorie, "g-categorie", s.par_categorie, PALETTE.categorie);
}

function donut(instance, id, data, couleurs) {
  if (instance) instance.destroy();
  return new Chart(document.getElementById(id), {
    type: "doughnut",
    data: { labels: Object.keys(data), datasets: [{ data: Object.values(data), backgroundColor: couleurs, borderWidth: 0 }] },
    options: { plugins: { legend: { position: "bottom", labels: { boxWidth: 12, font: { size: 11 } } } }, cutout: "62%" },
  });
}
function barres(instance, id, data, couleurs) {
  if (instance) instance.destroy();
  return new Chart(document.getElementById(id), {
    type: "bar",
    data: { labels: Object.keys(data), datasets: [{ data: Object.values(data), backgroundColor: couleurs }] },
    options: { indexAxis: "y", plugins: { legend: { display: false } }, scales: { x: { beginAtZero: true, ticks: { precision: 0 } } } },
  });
}

async function chargerDemandes() {
  const params = new URLSearchParams();
  const st = document.getElementById("f-statut").value;
  const pr = document.getElementById("f-priorite").value;
  if (st) params.set("statut", st);
  if (pr) params.set("priorite", pr);
  const demandes = await (await fetch(`${API}/demandes?${params}`)).json();

  const recherche = document.getElementById("recherche").value.toLowerCase();
  const filtrees = demandes.filter(d =>
    d.titre.toLowerCase().includes(recherche) || (d.demandeur || "").toLowerCase().includes(recherche));

  const tbody = document.getElementById("tbody");
  tbody.innerHTML = "";
  document.getElementById("vide").hidden = filtrees.length > 0;

  for (const d of filtrees) {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td class="titre-cell">${esc(d.titre)}<small>${esc(d.demandeur || "")}</small></td>
      <td><span class="badge b-cat">${esc(d.categorie)}</span></td>
      <td><span class="badge p-${d.priorite}">${d.priorite}</span></td>
      <td><span class="badge b-canal">${esc(d.canal)}</span></td>
      <td>${esc(d.responsable)}</td>
      <td>
        <select class="statut-select" data-id="${d.id}">
          ${["Nouvelle", "En cours", "Traitee"].map(s => `<option ${s === d.statut ? "selected" : ""}>${s}</option>`).join("")}
        </select>
      </td>
      <td><button class="btn-suppr" data-del="${d.id}" title="Supprimer">🗑</button></td>`;
    tbody.appendChild(tr);
  }

  tbody.querySelectorAll(".statut-select").forEach(sel =>
    sel.addEventListener("change", () => majStatut(sel.dataset.id, sel.value)));
  tbody.querySelectorAll("[data-del]").forEach(b =>
    b.addEventListener("click", () => supprimer(b.dataset.del)));
}

async function majStatut(id, statut) {
  await fetch(`${API}/demandes/${id}`, { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ statut }) });
  chargerStats();
}
async function supprimer(id) {
  if (!confirm("Supprimer cette demande ?")) return;
  await fetch(`${API}/demandes/${id}`, { method: "DELETE" });
  rafraichir();
}

async function chargerNotifs() {
  const notifs = await (await fetch(`${API}/notifications`)).json();
  const box = document.getElementById("notifs");
  if (notifs.length === 0) { box.innerHTML = '<p class="empty">Aucune activité.</p>'; return; }
  box.innerHTML = notifs.map(n => `
    <div class="notif">
      <div class="pic ${n.canal === "Slack" ? "slack" : ""}">${n.canal === "Slack" ? "⚡" : "✉"}</div>
      <div class="txt"><b>${esc(n.destinataire)}</b> · ${esc(n.canal)}<br>${esc(n.message)}</div>
    </div>`).join("");
}

function esc(t) { const d = document.createElement("div"); d.textContent = t == null ? "" : t; return d.innerHTML; }
function rafraichir() { chargerStats(); chargerDemandes(); chargerNotifs(); }

document.getElementById("recherche").addEventListener("input", chargerDemandes);
document.getElementById("f-statut").addEventListener("change", chargerDemandes);
document.getElementById("f-priorite").addEventListener("change", chargerDemandes);
rafraichir();
