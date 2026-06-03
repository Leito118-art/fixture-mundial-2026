document.addEventListener("click", (event) => {
  const tab = event.target.closest(".tab");
  if (!tab) return;
  document.querySelectorAll(".tab").forEach((item) => item.classList.remove("active"));
  tab.classList.add("active");
  const filter = tab.dataset.filter;
  document.querySelectorAll(".match-card").forEach((card) => {
    card.style.display = filter === "all" || card.dataset.group === filter ? "" : "none";
  });
});

document.addEventListener("submit", async (event) => {
  const form = event.target.closest(".score-form");
  if (!form) return;
  event.preventDefault();

  const status = form.querySelector(".status");
  const data = new FormData(form);
  status.textContent = "Guardando...";

  const response = await fetch(`/api/resultado/${form.dataset.matchId}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      goles_local: data.get("goles_local"),
      goles_visitante: data.get("goles_visitante"),
    }),
  });

  if (response.ok) {
    status.textContent = "Guardado";
    setTimeout(() => {
      status.textContent = "";
      if (location.pathname !== "/fixture") location.reload();
    }, 600);
  } else {
    status.textContent = "Error";
  }
});
