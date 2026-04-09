const API = "http://127.0.0.1:8000/analyze";

function getDocs() {
  return Array.from(document.querySelectorAll("input:checked"))
    .map(e => e.value);
}

async function analyze() {

  const data = {
    age: parseInt(document.getElementById("age").value),
    income: parseInt(document.getElementById("income").value),
    category: "General",
    gender: "Male",
    occupation: document.getElementById("occupation").value,
    state: "Karnataka",
    documents: getDocs()
  };

  const res = await fetch(API, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(data)
  });

  const result = await res.json();

  document.getElementById("best").innerHTML =
    "⭐ Best Scheme: " + result.best_scheme;

  let html = "";

  result.details.forEach(s => {
    html += `
    <div class="mt-4 p-4 border rounded shadow">
      <h3 class="text-blue-600 font-bold">${s.scheme}</h3>

      <p><b>Benefits:</b> ${s.benefits}</p>

      <p><b>Required:</b> ${s.documents_required.join(", ")}</p>

      <p><b>Missing:</b> ${
        s.missing_documents.length 
        ? "<span class='text-red-500'>" + s.missing_documents.join(", ") + "</span>"
        : "<span class='text-green-600'>None</span>"
      }</p>

      <p><b>Steps:</b> ${s.steps.join(", ")}</p>

      <p><b>Risk:</b> ${s.risk}</p>
    </div>
    `;
  });

  document.getElementById("details").innerHTML = html;

  document.getElementById("ai").innerHTML =
    "<b>🤖 AI Guidance:</b><br>" + result.ai_response;
}