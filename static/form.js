/*
 * FlowDesk — soumission d'une demande.
 * Envoie le formulaire à l'API, qui applique l'automatisation, puis affiche
 * le résultat (catégorie, priorité, score, responsable) calculé automatiquement.
 */
document.getElementById("form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const donnees = {
    titre: document.getElementById("titre").value,
    description: document.getElementById("description").value,
    demandeur: document.getElementById("demandeur").value,
    email: document.getElementById("email").value,
    canal: "Formulaire web",
  };

  const reponse = await fetch("/api/demandes", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(donnees),
  });

  if (!reponse.ok) { alert("Le titre de la demande est obligatoire."); return; }

  const d = await reponse.json();
  document.getElementById("r-cat").textContent = d.categorie;
  document.getElementById("r-prio").textContent = d.priorite;
  document.getElementById("r-score").textContent = d.score + " / 100";
  document.getElementById("r-resp").textContent = d.responsable;
  document.getElementById("resultat").classList.add("show");
  e.target.reset();
  document.getElementById("resultat").scrollIntoView({ behavior: "smooth" });
});
