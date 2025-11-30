let tasks = [];
let analyzedTasks = []; // will store API result

const titleInput = document.getElementById("title");
const dueDateInput = document.getElementById("due_date");
const hoursInput = document.getElementById("hours");
const importanceInput = document.getElementById("importance");
const depsInput = document.getElementById("dependencies");
const tasksPreview = document.getElementById("tasksPreview");
const resultsDiv = document.getElementById("results");
const modeSelect = document.getElementById("modeSelect");

document.getElementById("addTaskBtn").addEventListener("click", () => {
  const depsText = depsInput.value.trim();
  const deps = depsText
    ? depsText.split(",").map((id) => parseInt(id.trim(), 10)).filter(Boolean)
    : [];

  const task = {
    title: titleInput.value,
    due_date: dueDateInput.value,
    estimated_hours: parseFloat(hoursInput.value || "0"),
    importance: parseInt(importanceInput.value || "5", 10),
    dependencies: deps,
  };

  tasks.push(task);
  tasksPreview.textContent = JSON.stringify(tasks, null, 2);

  // clear inputs
  titleInput.value = "";
  dueDateInput.value = "";
  hoursInput.value = "";
  importanceInput.value = "";
  depsInput.value = "";
});

document.getElementById("analyzeBtn").addEventListener("click", async () => {
  if (tasks.length === 0) {
    alert("Please add at least one task");
    return;
  }

  try {
    const response = await fetch("http://127.0.0.1:8000/api/tasks/analyze/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(tasks),
    });

    if (!response.ok) {
      const errorData = await response.json();
      console.error(errorData);
      alert("Error from API. Check console for details.");
      return;
    }

    analyzedTasks = await response.json();
    renderResults(); // show using Smart Balance first
  } catch (err) {
    console.error(err);
    alert("Could not reach backend. Is the server running?");
  }
});

modeSelect.addEventListener("change", () => {
  if (analyzedTasks.length === 0) return;
  renderResults();
});

function renderResults() {
  let data = [...analyzedTasks];
  const mode = modeSelect.value;

  if (mode === "fastest") {
    data.sort((a, b) => a.estimated_hours - b.estimated_hours);
  } else if (mode === "impact") {
    data.sort((a, b) => b.importance - a.importance);
  } else if (mode === "deadline") {
    data.sort((a, b) => new Date(a.due_date) - new Date(b.due_date));
  } else {
    // smart balance -> use backend score
    data.sort((a, b) => b.score - a.score);
  }

  resultsDiv.innerHTML = "";

  data.forEach((task) => {
    const div = document.createElement("div");
    div.classList.add("task-card");

    let priorityClass = "priority-medium";
    if (task.score >= 20) priorityClass = "priority-high";
    else if (task.score < 12) priorityClass = "priority-low";

    div.classList.add(priorityClass);

    div.innerHTML = `
      <strong>${task.title}</strong><br/>
      Due: ${task.due_date} |
      Hours: ${task.estimated_hours} |
      Importance: ${task.importance} |
      Score: ${task.score}
    `;

    resultsDiv.appendChild(div);
  });
}