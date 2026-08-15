const API_BASE_URL = window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1"
    ? ""
    : "http://localhost:8000";
const rosterContainer = document.getElementById("student-cards");
const rosterSection = document.getElementById("roster-list");
const studentForm = document.getElementById("student-form");
const errorBanner = document.getElementById("error-banner");
const rosterCount = document.getElementById("roster-count");

function showError(message) {
    errorBanner.textContent = message;
    errorBanner.classList.add("visible");
}

function hideError() {
    errorBanner.textContent = "";
    errorBanner.classList.remove("visible");
}

async function fetchRoster() {
    try {
        const response = await fetch(`${API_BASE_URL}/students/`);
        if (!response.ok) {
            showError("Could not load the student roster from the backend.");
            return;
        }
        const students = await response.json();
        hideError();
        renderRoster(students);
    } catch (error) {
        console.error(error);
        showError("Could not reach the StudyTrack backend.");
    }
}

function createStudentCard(student) {
    const card = document.createElement("div");
    card.className = "student-card";
    card.dataset.studentId = student.id;

    const cardTop = document.createElement("div");
    cardTop.className = "card-top";

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.textContent = student.name.charAt(0).toUpperCase();

    const nameEl = document.createElement("p");
    nameEl.className = "student-name";
    nameEl.textContent = student.name;

    cardTop.appendChild(avatar);
    cardTop.appendChild(nameEl);

    const emailEl = document.createElement("p");
    emailEl.innerHTML = `<span class="detail-label">Email</span>${student.email}`;

    const ageEl = document.createElement("p");
    ageEl.dataset.role = "age";
    ageEl.innerHTML = `<span class="detail-label">Age</span>${student.age}`;

    const controls = document.createElement("div");
    controls.className = "card-controls";

    const ageInput = document.createElement("input");
    ageInput.type = "number";
    ageInput.value = student.age;
    ageInput.min = "1";

    const saveButton = document.createElement("button");
    saveButton.type = "button";
    saveButton.className = "save-age";
    saveButton.textContent = "Save Age";

    const deleteButton = document.createElement("button");
    deleteButton.type = "button";
    deleteButton.className = "delete-student";
    deleteButton.textContent = "Delete";

    controls.appendChild(ageInput);
    controls.appendChild(saveButton);
    controls.appendChild(deleteButton);

    card.appendChild(cardTop);
    card.appendChild(emailEl);
    card.appendChild(ageEl);
    card.appendChild(controls);

    return card;
}

function renderRoster(students) {
    rosterContainer.innerHTML = "";
    if (rosterCount) {
        rosterCount.textContent = `${students.length} student${students.length === 1 ? "" : "s"}`;
    }

    if (!students.length) {
        const emptyState = document.createElement("p");
        emptyState.className = "empty-state";
        emptyState.textContent = "No students yet. Add the first one using the form.";
        rosterContainer.appendChild(emptyState);
        return;
    }

    students.forEach((student) => {
        rosterContainer.appendChild(createStudentCard(student));
    });
}

async function handleRosterClick(event) {
    const target = event.target;
    const card = target.closest(".student-card");
    if (!card) {
        return;
    }

    const studentId = card.dataset.studentId;
    if (!studentId) {
        return;
    }

    if (target.matches("button.save-age")) {
        const ageInput = card.querySelector("input[type='number']");
        const ageDisplay = card.querySelector("p[data-role='age']");
        if (!ageInput || !ageDisplay) {
            return;
        }

        const newAge = Number(ageInput.value);
        try {
            const response = await fetch(`${API_BASE_URL}/students/${studentId}`, {
                method: "PATCH",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({ age: newAge }),
            });
            if (!response.ok) {
                showError("Could not save the student age.");
                return;
            }
            hideError();
            ageDisplay.textContent = `Age: ${newAge}`;
        } catch (error) {
            console.error(error);
            showError("Could not reach the StudyTrack backend.");
        }
    }

    if (target.matches("button.delete-student")) {
        try {
            const response = await fetch(`${API_BASE_URL}/students/${studentId}`, {
                method: "DELETE",
            });
            if (!response.ok) {
                showError("Could not delete the student.");
                return;
            }
            hideError();
            card.remove();
        } catch (error) {
            console.error(error);
            showError("Could not reach the StudyTrack backend.");
        }
    }
}

async function handleStudentFormSubmit(event) {
    event.preventDefault();

    const formData = new FormData(studentForm);
    const name = formData.get("name")?.toString().trim();
    const email = formData.get("email")?.toString().trim();
    const age = Number(formData.get("age"));

    if (!name || !email || !age) {
        showError("Please fill in name, email, and age.");
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/students/`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({ name, email, age }),
        });
        if (!response.ok) {
            showError("Could not add the student.");
            return;
        }
        const newStudent = await response.json();
        hideError();
        rosterContainer.appendChild(createStudentCard(newStudent));
        studentForm.reset();
    } catch (error) {
        console.error(error);
        showError("Could not reach the StudyTrack backend.");
    }
}

const assistantNotes = document.getElementById("assistant-notes");
const summarizeButton = document.getElementById("summarize-button");
const assistantSummary = document.getElementById("assistant-summary");
const assistantQuery = document.getElementById("assistant-query");
const searchButton = document.getElementById("search-button");
const assistantSearchResults = document.getElementById("assistant-search-results");

function renderAssistantSummary(data) {
    const difficultyMap = {
        easy: "🟢 Easy",
        medium: "🟡 Medium",
        hard: "🔴 Hard",
    };

    assistantSummary.classList.remove("assistant-empty");
    assistantSummary.innerHTML = `
        <div class="result-header">
          <div class="result-title"><span aria-hidden="true">📘</span> Topic</div>
          <span class="score-badge">${difficultyMap[data.difficulty] || data.difficulty.toUpperCase()}</span>
        </div>
        <div style="margin-bottom:0.6rem;font-weight:800;color:var(--text);">${data.topic}</div>
        <strong>💡 Key points</strong>
        <ol>${data.key_points.map(point => `<li>${point}</li>`).join("")}</ol>
    `;
}

function renderAssistantSearchResults(results) {
    assistantSearchResults.classList.remove("assistant-empty");

    if (!results.length) {
        assistantSearchResults.innerHTML = `
            <div class="empty-assistant-state">
              <span aria-hidden="true">📭</span>
              <p>No matching notes found.</p>
            </div>
        `;
        return;
    }

    assistantSearchResults.innerHTML = results.map(result => `
        <div class="search-result-item">
          <div class="result-marker" aria-hidden="true">📌</div>
          <div style="flex:1">
            <div class="score-badge" style="margin-bottom:0.4rem;">${result.score.toFixed(4)}</div>
            <p>${result.text}</p>
          </div>
        </div>
    `).join("");
}

async function handleSummarizeClick() {
    const text = assistantNotes.value;
    try {
        const response = await fetch(`${API_BASE_URL}/assistant/summarize`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({ text }),
        });
        if (!response.ok) {
            showError("Could not summarize the notes.");
            return;
        }
        const result = await response.json();
        hideError();
        renderAssistantSummary(result);
    } catch (error) {
        console.error(error);
        showError("Could not reach the StudyTrack backend.");
    }
}

async function handleSearchClick() {
    const query = assistantQuery.value;
    try {
        const response = await fetch(`${API_BASE_URL}/assistant/search?query=${encodeURIComponent(query)}`);
        if (!response.ok) {
            showError("Could not search the notes.");
            return;
        }
        const results = await response.json();
        hideError();
        renderAssistantSearchResults(results);
    } catch (error) {
        console.error(error);
        showError("Could not reach the StudyTrack backend.");
    }
}

rosterSection.addEventListener("click", handleRosterClick);
studentForm.addEventListener("submit", handleStudentFormSubmit);
summarizeButton.addEventListener("click", handleSummarizeClick);
searchButton.addEventListener("click", handleSearchClick);

document.addEventListener("DOMContentLoaded", fetchRoster);
