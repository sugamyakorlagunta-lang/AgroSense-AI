const form = document.getElementById("farmForm");
const results = document.getElementById("results");
const money = n => "₹" + Number(n).toLocaleString("en-IN", {maximumFractionDigits: 2});
const litres = n => Number(n).toLocaleString("en-IN") + " L";
function list(id, items) {
  const ul = document.getElementById(id);
  ul.innerHTML = "";
  items.forEach(item => { const li = document.createElement("li"); li.textContent = item; ul.appendChild(li); });
}
form.addEventListener("submit", async event => {
  event.preventDefault();
  const button = form.querySelector("button[type=submit]");
  button.disabled = true; button.textContent = "Analysing farm…";
  const data = Object.fromEntries(new FormData(form).entries());
  try {
    const response = await fetch("/api/analyze", {
      method: "POST", headers: {"Content-Type":"application/json"}, body: JSON.stringify(data)
    });
    const payload = await response.json();
    if (!response.ok || !payload.ok) throw new Error(payload.error || "Unable to analyse these inputs.");
    const r = payload.result;
    document.getElementById("waterNeed").textContent = litres(r.recommended_litres);
    document.getElementById("waterSaved").textContent = litres(r.saved_litres);
    document.getElementById("irrigationSaved").textContent = money(r.irrigation_savings);
    document.getElementById("totalSaved").textContent = money(r.estimated_total_savings);
    document.getElementById("waterStatus").textContent = r.water_status;
    document.getElementById("waterAdvice").textContent = r.water_advice;
    document.getElementById("cropEt").textContent = r.crop_et_mm + " mm/day";
    document.getElementById("netNeed").textContent = r.net_need_mm + " mm/day";
    list("nutrientFlags", r.nutrient_flags);
    list("organicList", r.organic_recommendations);
    list("conventionalList", r.conventional_recommendations);
    document.getElementById("organicCost").textContent = money(r.organic_cost);
    document.getElementById("conventionalCost").textContent = money(r.conventional_cost);
    document.getElementById("treatmentChoice").textContent = r.treatment_choice + " Difference: " + money(r.treatment_saving);
    const maxCost = Math.max(r.organic_cost, r.conventional_cost, 1);
    document.getElementById("organicBar").style.width = (r.organic_cost / maxCost * 100) + "%";
    document.getElementById("conventionalBar").style.width = (r.conventional_cost / maxCost * 100) + "%";
    document.getElementById("disclaimer").textContent = r.disclaimer;
    results.classList.remove("hidden");
    results.scrollIntoView({behavior:"smooth", block:"start"});
  } catch (error) {
    alert(error.message);
  } finally {
    button.disabled = false; button.innerHTML = 'Analyse my farm <span>→</span>';
  }
});
document.getElementById("printBtn").addEventListener("click", () => window.print());
