const form = document.getElementById("evaluation-form");
const result = document.getElementById("result");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  result.hidden = false;
  result.textContent = "Evaluating...";

  const payload = {
    question: document.getElementById("question").value,
    reference_answer: document.getElementById("reference").value,
    student_answer: document.getElementById("student").value,
    max_score: Number(document.getElementById("max-score").value),
    rubric_keywords: document.getElementById("keywords").value
      .split(",")
      .map((item) => item.trim())
      .filter(Boolean),
  };

  try {
    const response = await fetch("/api/v1/evaluate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.message || "Evaluation failed");
    result.innerHTML = `
      <h2>${data.label.toUpperCase()} · ${data.score}/${data.max_score}</h2>
      <p>Confidence: ${(data.confidence * 100).toFixed(1)}%</p>
      <ul>${data.feedback.map((item) => `<li>${item}</li>`).join("")}</ul>
      <details><summary>Explanation signals</summary><pre>${JSON.stringify(data.explanation, null, 2)}</pre></details>
    `;
  } catch (error) {
    result.textContent = error.message;
  }
});
