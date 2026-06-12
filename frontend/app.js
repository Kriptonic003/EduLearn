/**
 * EduLearn - Track-Based LMS Automation Engine Frontend
 * Completely rewritten for maximum reliability, direct event binding,
 * clear debugging logs, and seamless navigation.
 */

// Determine API base dynamically to support direct file:// loading or server hosting
const API_BASE = window.location.protocol === "file:" 
    ? "http://127.0.0.1:8000/api" 
    : "/api";

console.log(`[LMS Startup] Initializing application. API Base set to: ${API_BASE}`);

// ==========================================
// 1. APPLICATION STATE
// ==========================================
const state = {
    userId: null,
    username: null,
    activeTrack: null,
    roadmap: [],
    progress: {},
    activeLesson: null,
    activeQuizModuleId: null
};

// ==========================================
// 2. DOM ELEMENT ACQUISITION
// ==========================================
const DOM = {
    // Screens
    loginScreen: document.getElementById("login-screen"),
    trackScreen: document.getElementById("track-screen"),
    dashboardScreen: document.getElementById("dashboard-screen"),
    
    // Login Screen Elements
    loginForm: document.getElementById("login-form"),
    usernameInput: document.getElementById("username"),
    usernameDisplays: document.querySelectorAll(".username-display"),
    
    // Track Screen Elements
    tracksGrid: document.getElementById("tracks-grid"),
    
    // Dashboard Header / Stats Elements
    activeTrackName: document.getElementById("active-track-name"),
    streakCount: document.getElementById("streak-count"),
    completionPercentage: document.getElementById("completion-percentage"),
    progressBarFill: document.getElementById("progress-bar-fill"),
    btnChangeTrack: document.getElementById("btn-change-track"),
    roadmapPath: document.getElementById("roadmap-path"),
    
    // Interaction View Wrappers
    viewLocked: document.getElementById("interaction-locked"),
    viewLesson: document.getElementById("interaction-lesson"),
    viewQuiz: document.getElementById("interaction-quiz"),
    viewQuizResult: document.getElementById("interaction-quiz-result"),
    
    // Lesson Viewer Elements
    lessonTitle: document.getElementById("lesson-title"),
    lessonContentText: document.getElementById("lesson-content-text"),
    sandboxCode: document.getElementById("sandbox-code"),
    btnCompleteLesson: document.getElementById("btn-complete-lesson"),
    studyPointsList: document.getElementById("study-points-list"),
    studyExerciseDesc: document.getElementById("study-exercise-desc"),
    
    // Quiz Viewer Elements
    quizTitle: document.getElementById("quiz-title"),
    quizQuestionsContainer: document.getElementById("quiz-questions-container"),
    quizForm: document.getElementById("quiz-form"),
    
    // Toast Element
    toast: document.getElementById("toast"),
    toastMessage: document.getElementById("toast-message")
};

// Log warning if any critical DOM elements are missing
Object.entries(DOM).forEach(([key, val]) => {
    if (!val && key !== "usernameDisplays") {
        console.warn(`[LMS DOM Warning] Element matching key "${key}" was not found in the HTML.`);
    }
});

// ==========================================
// 3. TOAST NOTIFICATION UTILITY
// ==========================================
let toastTimeout = null;

function showToast(message, type = "info") {
    console.log(`[LMS Toast] [${type.toUpperCase()}] ${message}`);
    if (!DOM.toast || !DOM.toastMessage) return;
    
    DOM.toastMessage.textContent = message;
    const icon = DOM.toast.querySelector(".toast-icon");
    
    if (icon) {
        if (type === "success") {
            icon.className = "fa-solid fa-circle-check toast-icon";
            icon.style.color = "var(--success)";
        } else if (type === "warning") {
            icon.className = "fa-solid fa-triangle-exclamation toast-icon";
            icon.style.color = "var(--warning)";
        } else if (type === "error") {
            icon.className = "fa-solid fa-circle-xmark toast-icon";
            icon.style.color = "var(--danger)";
        } else {
            icon.className = "fa-solid fa-info-circle toast-icon";
            icon.style.color = "var(--primary)";
        }
    }
    
    DOM.toast.classList.remove("hidden");
    
    if (toastTimeout) clearTimeout(toastTimeout);
    toastTimeout = setTimeout(() => {
        DOM.toast.classList.add("hidden");
    }, 4000);
}

// ==========================================
// 4. API REQUEST WRAPPER
// ==========================================
async function apiRequest(endpoint, options = {}) {
    try {
        const url = `${API_BASE}${endpoint}`;
        const headers = { "Content-Type": "application/json", ...options.headers };
        console.log(`[LMS API Request] ${options.method || "GET"} ${url}`, options.body ? JSON.parse(options.body) : "");
        
        const response = await fetch(url, { ...options, headers });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: "API Error occurred" }));
            throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        console.log(`[LMS API Response] Success:`, data);
        return data;
    } catch (error) {
        console.error(`[LMS API Error] Failed endpoint ${endpoint}:`, error);
        showToast(error.message, "error");
        throw error;
    }
}

// ==========================================
// 5. VIEW NAVIGATION ENGINE
// ==========================================
function showScreen(activeScreen) {
    if (!activeScreen) return;
    console.log(`[LMS Navigation] Activating screen: ${activeScreen.id}`);
    
    const screens = [DOM.loginScreen, DOM.trackScreen, DOM.dashboardScreen];
    screens.forEach(s => {
        if (s) {
            s.classList.remove("active");
            s.style.display = "none";
        }
    });
    
    activeScreen.style.display = "block";
    // Short delay to allow browser to trigger CSS transition smoothly
    setTimeout(() => {
        activeScreen.classList.add("active");
    }, 20);
}

function showInteractionView(activeView) {
    if (!activeView) return;
    console.log(`[LMS Navigation] Activating interaction view: ${activeView.id}`);
    
    const views = [DOM.viewLocked, DOM.viewLesson, DOM.viewQuiz, DOM.viewQuizResult];
    views.forEach(v => {
        if (v) {
            v.classList.remove("active");
            v.style.display = "none";
        }
    });
    
    activeView.style.display = "flex";
    setTimeout(() => {
        activeView.classList.add("active");
    }, 50);
}

// ==========================================
// 6. LOGIN & ENROLLMENT LOGIC
// ==========================================
if (DOM.loginForm) {
    DOM.loginForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const username = DOM.usernameInput.value.trim();
        if (!username) return;
        
        console.log(`[LMS Login] Attempting login for username: "${username}"`);
        try {
            const user = await apiRequest("/users/login", {
                method: "POST",
                body: JSON.stringify({ username })
            });
            
            state.userId = user.id;
            state.username = user.username;
            
            DOM.usernameDisplays.forEach(el => el.textContent = user.username);
            showToast(`Signed in successfully as ${user.username}`, "success");
            
            // Check if user is already enrolled in a track
            try {
                await loadDashboardProgress();
                showScreen(DOM.dashboardScreen);
            } catch (error) {
                console.log(`[LMS Login] User not enrolled in any track. Loading tracks list.`);
                await loadTracks();
                showScreen(DOM.trackScreen);
            }
        } catch (err) {
            // Error is handled & toasted inside apiRequest
        }
    });
}

// Fetch tracks and render cards dynamically
async function loadTracks() {
    try {
        console.log("[LMS Tracks] Loading available learning tracks...");
        const tracks = await apiRequest("/tracks");
        if (!DOM.tracksGrid) return;
        
        DOM.tracksGrid.innerHTML = "";
        
        if (!tracks || tracks.length === 0) {
            DOM.tracksGrid.innerHTML = `
                <div class="tracks-empty-state">
                    <p>No learning tracks are available yet. Restart the server to seed the database.</p>
                </div>
            `;
            return;
        }
        
        tracks.forEach(track => {
            const card = document.createElement("div");
            card.className = "glass-card track-card";
            card.dataset.trackId = track.id;
            card.setAttribute("role", "button");
            card.setAttribute("tabindex", "0");
            
            // Assign dynamic icon class
            let iconClass = "fa-code";
            if (track.name.includes("Automation")) iconClass = "fa-robot";
            else if (track.name.includes("Foundations")) iconClass = "fa-brain";
            else if (track.name.includes("Content")) iconClass = "fa-palette";
            
            card.innerHTML = `
                <div class="track-icon-wrapper">
                    <i class="fa-solid ${iconClass}"></i>
                </div>
                <div class="track-info">
                    <h3>${track.name}</h3>
                    <p>${track.description || "No description provided."}</p>
                </div>
                <span class="btn btn-primary btn-block btn-sm track-card-action">
                    Start Learning <i class="fa-solid fa-arrow-right"></i>
                </span>
            `;
            
            // Attach direct event listeners
            card.addEventListener("click", () => {
                console.log(`[LMS Track Card] Card clicked for track ID: ${track.id} ("${track.name}")`);
                selectTrack(track.id);
            });
            
            card.addEventListener("keydown", (e) => {
                if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    console.log(`[LMS Track Card] Keypress (${e.key}) on track ID: ${track.id}`);
                    selectTrack(track.id);
                }
            });
            
            DOM.tracksGrid.appendChild(card);
        });
        console.log("[LMS Tracks] Track cards rendered successfully.");
    } catch (err) {
        // Handled inside apiRequest
    }
}

// Select track and initialize enrollment
async function selectTrack(trackId) {
    if (!state.userId) {
        showToast("Please sign in before selecting a track.", "warning");
        showScreen(DOM.loginScreen);
        return;
    }
    
    console.log(`[LMS Track Selection] User ${state.userId} selecting track ${trackId}`);
    
    // Visually toggle selecting state
    const selectedCard = DOM.tracksGrid ? DOM.tracksGrid.querySelector(`.track-card[data-track-id="${trackId}"]`) : null;
    if (selectedCard) selectedCard.classList.add("selecting");
    
    try {
        await apiRequest("/tracks/select", {
            method: "POST",
            body: JSON.stringify({ user_id: state.userId, track_id: trackId })
        });
        
        showToast("Learning track initialized successfully!", "success");
        await loadDashboardProgress();
        showScreen(DOM.dashboardScreen);
    } catch (err) {
        // Handled inside apiRequest
    } finally {
        if (selectedCard) selectedCard.classList.remove("selecting");
    }
}

// Change track action
if (DOM.btnChangeTrack) {
    DOM.btnChangeTrack.addEventListener("click", async () => {
        console.log("[LMS Dashboard] User clicked 'Change Track'. Resetting views.");
        await loadTracks();
        showScreen(DOM.trackScreen);
        showInteractionView(DOM.viewLocked);
        state.activeLesson = null;
        state.activeQuizModuleId = null;
    });
}

// ==========================================
// 7. DASHBOARD & ROADMAP RENDERING
// ==========================================
async function loadDashboardProgress() {
    try {
        console.log(`[LMS Progress] Loading dashboard progress for user ID: ${state.userId}`);
        const progress = await apiRequest(`/progress/${state.userId}`);
        
        state.progress = progress;
        state.activeTrack = progress.active_track;
        
        // Update dashboard elements
        if (DOM.activeTrackName) DOM.activeTrackName.textContent = progress.active_track.name;
        if (DOM.streakCount) DOM.streakCount.textContent = progress.streak;
        if (DOM.completionPercentage) DOM.completionPercentage.textContent = `${progress.completion_percentage}%`;
        if (DOM.progressBarFill) DOM.progressBarFill.style.width = `${progress.completion_percentage}%`;
        
        // Load learning roadmap
        await loadRoadmap();
    } catch (err) {
        throw err; // Re-throw to handle login screen redirection properly
    }
}

async function loadRoadmap(shouldFetch = true) {
    try {
        if (shouldFetch) {
            console.log(`[LMS Roadmap] Fetching roadmap for user ID: ${state.userId}`);
            const modules = await apiRequest(`/roadmap/${state.userId}`);
            state.roadmap = modules;
        }
        renderRoadmap(state.roadmap);
    } catch (err) {
        // Handled inside apiRequest
    }
}

function renderRoadmap(modules) {
    if (!DOM.roadmapPath) return;
    console.log("[LMS Roadmap] Rendering modules and lessons...");
    DOM.roadmapPath.innerHTML = "";
    
    modules.forEach((mod) => {
        const modSection = document.createElement("div");
        
        let modStateClass = "locked";
        if (mod.is_completed) modStateClass = "completed";
        else if (mod.is_unlocked) modStateClass = "active";
        
        modSection.className = `module-section ${modStateClass}`;
        
        // Status Badge details
        let statusText = "Locked";
        let statusIcon = "fa-lock";
        
        if (mod.is_completed) {
            statusText = "Completed";
            statusIcon = "fa-circle-check";
        } else if (mod.is_unlocked) {
            const allLessonsDone = mod.lessons.every(l => l.is_completed);
            if (allLessonsDone) {
                statusText = "Quiz Ready";
                statusIcon = "fa-award";
            } else {
                statusText = "In Progress";
                statusIcon = "fa-spinner fa-spin-pulse";
            }
        }
        
        const isQuizUnlocked = mod.is_unlocked && mod.lessons.every(l => l.is_completed);
        
        modSection.innerHTML = `
            <div class="module-info-row">
                <div class="module-title-wrapper">
                    <span class="module-number">Module ${mod.order_index}</span>
                    <span class="module-title">${mod.name}</span>
                </div>
                <span class="module-status-badge ${mod.is_completed ? 'status-completed' : mod.is_unlocked ? (isQuizUnlocked ? 'status-quiz-ready' : 'status-active') : 'status-locked'}">
                    <i class="fa-solid ${statusIcon}"></i> ${statusText}
                </span>
            </div>
            <div class="lessons-list"></div>
        `;
        
        const lessonsList = modSection.querySelector(".lessons-list");
        
        // Render individual lesson nodes
        mod.lessons.forEach(lesson => {
            const lessonNode = document.createElement("div");
            
            let lessonClass = "lesson-node";
            if (lesson.is_completed) lessonClass += " completed";
            else if (lesson.is_unlocked) lessonClass += " unlocked";
            
            if (state.activeLesson && state.activeLesson.id === lesson.id) {
                lessonClass += " active-lesson";
            }
            
            lessonNode.className = lessonClass;
            
            const iconClass = lesson.is_completed 
                ? "fa-check" 
                : lesson.is_unlocked 
                    ? (state.activeLesson && state.activeLesson.id === lesson.id ? "fa-book-open" : "fa-unlock") 
                    : "fa-lock";
            
            lessonNode.innerHTML = `
                <div class="lesson-node-left">
                    <div class="lesson-icon-indicator">
                        <i class="fa-solid ${iconClass}"></i>
                    </div>
                    <span class="lesson-node-name">${lesson.name}</span>
                </div>
                <div class="lesson-node-arrow">
                    <i class="fa-solid fa-chevron-right"></i>
                </div>
            `;
            
            // Interaction events for lesson node
            if (lesson.is_unlocked) {
                lessonNode.addEventListener("click", () => {
                    console.log(`[LMS Lesson Node] Clicking unlocked lesson: "${lesson.name}"`);
                    selectLesson(lesson, mod);
                });
            } else {
                lessonNode.addEventListener("click", () => {
                    showToast("This lesson is locked. Complete the previous steps to unlock it.", "warning");
                });
            }
            
            lessonsList.appendChild(lessonNode);
        });
        
        // Render module quiz evaluation node
        if (mod.has_quiz) {
            const quizNode = document.createElement("div");
            
            let quizClass = "quiz-node";
            if (mod.is_completed) quizClass += " completed";
            else if (isQuizUnlocked) quizClass += " unlocked";
            
            quizNode.className = quizClass;
            
            const quizIcon = mod.is_completed 
                ? "fa-circle-check" 
                : isQuizUnlocked 
                    ? "fa-award" 
                    : "fa-lock";
            
            quizNode.innerHTML = `
                <div class="quiz-node-left">
                    <i class="fa-solid ${quizIcon} quiz-node-icon"></i>
                    <span class="quiz-node-title">Module ${mod.order_index} Quiz Evaluation</span>
                </div>
                <div class="lesson-node-arrow">
                    <i class="fa-solid fa-chevron-right"></i>
                </div>
            `;
            
            // Interaction events for quiz node
            if (isQuizUnlocked) {
                quizNode.addEventListener("click", () => {
                    console.log(`[LMS Quiz Node] Starting quiz for module ${mod.id}`);
                    triggerQuiz(mod.id);
                });
            } else if (mod.is_completed) {
                quizNode.addEventListener("click", () => {
                    showToast("You have already passed this evaluation quiz!", "success");
                });
            } else {
                quizNode.addEventListener("click", () => {
                    showToast("Complete all 5 lessons to unlock the module quiz.", "warning");
                });
            }
            
            lessonsList.appendChild(quizNode);
        }
        
        DOM.roadmapPath.appendChild(modSection);
    });
    console.log("[LMS Roadmap] Roadmap rendered successfully.");
}

// ==========================================
// 8. LESSON VIEWER & SANDBOX ENGINE
// ==========================================
function getStudyContent(lesson, trackName) {
    let keyPoints = [];
    let codeSnippet = "";
    let exerciseText = "";
    
    const isSoftware = trackName.includes("Software");
    const isAutomation = trackName.includes("Automation");
    const isFoundations = trackName.includes("Foundations");
    
    if (isSoftware) {
        if (lesson.name.includes("Semantic")) {
            keyPoints = [
                "Semantic elements (<header>, <nav>, <main>, <article>, <footer>) define their content's meaning.",
                "Improves Search Engine Optimization (SEO) by structure indexing.",
                "Enables Accessibility (a11y) screen readers to navigate content grids easily."
            ];
            codeSnippet = `<!-- Semantic Page Layout -->
<header>
    <h1>Project Portal</h1>
    <nav><a href="/home">Home</a></nav>
</header>
<main>
    <article>
        <h2>HTML5 Semantic Architecture</h2>
        <p>Standardized elements enrich document readability.</p>
    </article>
</main>`;
            exerciseText = "Write a semantic skeleton with a header, navigation, main article, and a footer, then validate it.";
        } else if (lesson.name.includes("Grid & Flexbox")) {
            keyPoints = [
                "Flexbox is optimal for one-dimensional linear flow layouts.",
                "CSS Grid provides robust control for complex two-dimensional column-row grids.",
                "Use container attributes (display, align-items, grid-template-columns) to organize elements."
            ];
            codeSnippet = `/* CSS Grid Setup */
.grid-container {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 15px;
}
.grid-item {
    background: var(--primary-glow);
    padding: 20px;
    border-radius: 8px;
}`;
            exerciseText = "Create a 3-column layout grid with a 15px gap, and center align card items vertically using align-items.";
        } else if (lesson.name.includes("JavaScript Modern")) {
            keyPoints = [
                "Modern ES6+ syntax includes arrow functions, let/const scoping, and template literals.",
                "Destructuring helps extract values from arrays or object attributes with minimal syntax.",
                "Spread and rest operators (...) provide flexible array/object shallow copying."
            ];
            codeSnippet = `// Modern ES6 JS Workflow
const userProfile = { username: "peeter_dev", role: "Developer" };
const { username, role } = userProfile; // Destructure

const fetchDetails = (msg) => {
    return \`User \${username} loaded: \${msg}\`; // Template Literal
};
console.log(fetchDetails("Active status"));`;
            exerciseText = "Declare a user object, destructure its keys, and format a welcome message using template literals.";
        } else if (lesson.name.includes("DOM Manipulation")) {
            keyPoints = [
                "The Document Object Model (DOM) represents HTML documents as trees of scriptable nodes.",
                "Use querySelector and getElementById to target specific UI nodes dynamically.",
                "Attach event listeners (addEventListener) to respond to user gestures (clicks, keystrokes)."
            ];
            codeSnippet = `// Event binding and DOM mutation
const actionButton = document.getElementById("action-btn");
actionButton.addEventListener("click", (e) => {
    const outputDiv = document.querySelector(".output");
    outputDiv.textContent = "Data successfully compiled!";
    outputDiv.style.color = "var(--success)";
});`;
            exerciseText = "Select an element by class name, modify its textContent, and change its style.color dynamically in response to click events.";
        } else if (lesson.name.includes("Fetching APIs")) {
            keyPoints = [
                "The Fetch API handles async HTTP requests returning promises.",
                "Use async/await blocks to format clean, readable asynchronous promise chains.",
                "Wrap requests in try/catch statement boundaries to gracefully manage network errors."
            ];
            codeSnippet = `// Async API call wrapper
async function fetchServerStats() {
    try {
        const response = await fetch("/api/status");
        if (!response.ok) throw new Error("Network offline");
        const stats = await response.json();
        console.log("Stats compiled:", stats);
    } catch (err) {
        console.error("Fetch failure:", err.message);
    }
}`;
            exerciseText = "Perform a GET request to an external mock endpoint, parse the response payload to JSON, and log values.";
        } else {
            keyPoints = [
                `Study the core fundamentals of ${lesson.name}.`,
                "Review code organization, module imports, database integrations, or deployment patterns.",
                "Focus on styling consistency, error safety, and robust architecture patterns."
            ];
            codeSnippet = `// Reference for ${lesson.name}
function executeProcess() {
    const context = "${lesson.name}";
    console.log("Analyzing: " + context);
    return true;
}
executeProcess();`;
            exerciseText = `Complete a short review of ${lesson.name} and implement the sample code template.`;
        }
    } else if (isAutomation) {
        if (lesson.name.includes("Integration")) {
            keyPoints = [
                "Workflows connect separate APIs automatically using a Trigger -> Action paradigm.",
                "Triggers initiate runs on specific events (e.g. database updates, webhooks).",
                "Actions execute subsequent transactions (e.g. sending Slack notifications, syncing databases)."
            ];
            codeSnippet = `// Simple integration JSON trigger schema
{
    "trigger_event": "new_row_added",
    "source_app": "google_sheets",
    "payload": {
        "user_email": "john@example.com",
        "signup_date": "2026-06-12"
    }
}`;
            exerciseText = "Design a flowchart mapping a trigger from Google Forms forwarding an automated payload action to Slack.";
        } else if (lesson.name.includes("Zapier & Make")) {
            keyPoints = [
                "Zapier and Make are visual low-code/no-code platforms connecting standard apps.",
                "Multi-step scenarios allow routing filters, data logic branches, and custom formatters.",
                "Integrations run on scheduled polling frequencies or receive real-time webhook push payloads."
            ];
            codeSnippet = `# Simulated Zapier integration mapping
def sync_sheet_to_crm(row_data):
    lead_id = create_crm_contact(
        name=row_data['first_name'],
        email=row_data['email']
    )
    print(f"Lead mapped successfully. CRM ID: {lead_id}")
    return lead_id`;
            exerciseText = "Create a multi-step workflow scenario. Filter leads by domain, then post matched lead details to Discord.";
        } else if (lesson.name.includes("Webhooks")) {
            keyPoints = [
                "Webhooks are HTTP POST callbacks triggered by source platforms in real time.",
                "They eliminate polling inefficiencies by pushing payloads directly to server endpoints.",
                "Always return a 200 OK status immediately upon webhook receipt to acknowledge delivery."
            ];
            codeSnippet = `// FastAPI webhook listener endpoint
@app.post("/webhooks/stripe")
async def stripe_webhook(payload: dict):
    event_type = payload.get("type")
    if event_type == "payment_intent.succeeded":
        await activate_subscription(payload["data"]["object"]["customer"])
    return {"status": "received"}`;
            exerciseText = "Expose a local POST endpoint, simulate a webhook trigger, and extract the JSON payload attributes.";
        } else {
            keyPoints = [
                `Master workflow orchestration regarding ${lesson.name}.`,
                "Use system integrations, webhook payload parsing, and prompt calibration configurations.",
                "Expose automated flows as REST endpoints and configure error paths with notifications."
            ];
            codeSnippet = `// Automation scenario: ${lesson.name}
{
    "service": "${lesson.name}",
    "status": "active",
    "operations_count": 482
}`;
            exerciseText = `Configure a custom payload webhook mapping for ${lesson.name} and test execution flows.`;
        }
    } else if (isFoundations) {
        if (lesson.name.includes("History")) {
            keyPoints = [
                "AI evolved from early logic/expert rulesets to statistical machine learning.",
                "Expert systems relied on hardcoded 'if-then' conditional execution trees.",
                "Modern machine learning builds models from patterns inside raw training datasets."
            ];
            codeSnippet = `# Expert rule-based conditional tree logic
def predict_expert_rule(features):
    if features['age'] > 60 and features['bp'] == 'high':
        return "High Risk"
    return "Normal Risk"`;
            exerciseText = "Contrast rule-based expert logic with statistical inference models in a short analysis report.";
        } else if (lesson.name.includes("Supervised")) {
            keyPoints = [
                "Supervised learning trains models on labeled datasets with inputs and matching outputs.",
                "Common tasks include regression (predicting continuous outputs) and classification (predicting classes).",
                "Datasets are split into training (for learning) and validation/testing (for generalization evaluation)."
            ];
            codeSnippet = `# Simple linear regression training setup
from sklearn.linear_model import LinearRegression
import numpy as np

# training inputs (features) and outputs (labels)
X = np.array([[1], [2], [3], [4]])
y = np.array([2, 4, 6, 8])

model = LinearRegression().fit(X, y)
print("Prediction for [5]:", model.predict([[5]]))`;
            exerciseText = "Fit a simple linear regression model to input-output coordinates and predict unknown coordinates.";
        } else {
            keyPoints = [
                `Explore math, structures, and algorithms for ${lesson.name}.`,
                "Review layer connections, weights, loss gradients, parameters, and tokens.",
                "Master neural activation structures and gradient optimization metrics."
            ];
            codeSnippet = `# Foundations simulation: ${lesson.name}
def compute_activation(inputs, weights, bias):
    z = sum(i * w for i, w in zip(inputs, weights)) + bias
    return max(0, z) # ReLU activation
print("ReLU Activation output:", compute_activation([1.5, 0.5], [0.8, -0.4], 0.1))`;
            exerciseText = `Calculate the forward pass activation output using weights and bias parameters.`;
        }
    } else {
        if (lesson.name.includes("Generative")) {
            keyPoints = [
                "Generative image models start with random gaussian noise processes.",
                "Diffusion networks iteratively subtract predicted noise to shape target images.",
                "Prompts act as coordinate guides steering the generation space."
            ];
            codeSnippet = `# Diffusion text-to-image pipeline simulation
def generate_image_process(prompt, steps=30):
    image_latents = initialize_noise()
    for step in range(steps):
        noise_prediction = unet_predict_noise(image_latents, prompt, step)
        image_latents = subtract_noise(image_latents, noise_prediction)
    return decode_to_pixels(image_latents)`;
            exerciseText = "Map the visual generation pipeline showing noise addition, latent steps, and final pixel decoding.";
        } else {
            keyPoints = [
                `Review generation pipelines for ${lesson.name}.`,
                "Configure prompts, negative terms, character references, and consistency guidelines.",
                "Process output results, clean audio static, compile layers, and export files."
            ];
            codeSnippet = `// Content Generation Pipeline: ${lesson.name}
{
    "asset_type": "${lesson.name}",
    "resolution": "4K UHD",
    "rendering_engine": "Diffusion Latent"
}`;
            exerciseText = `Format a content production template detailing parameters and assets.`;
        }
    }
    
    return { keyPoints, codeSnippet, exerciseText };
}

function selectLesson(lesson, module) {
    state.activeLesson = lesson;
    state.activeQuizModuleId = null;
    
    // Load content
    if (DOM.lessonTitle) DOM.lessonTitle.textContent = lesson.name;
    if (DOM.lessonContentText) DOM.lessonContentText.textContent = lesson.content;
    
    // Update module index indicators
    const modBadge = DOM.viewLesson ? DOM.viewLesson.querySelector(".module-index-badge") : null;
    const lesBadge = DOM.viewLesson ? DOM.viewLesson.querySelector(".lesson-index-badge") : null;
    if (modBadge) modBadge.textContent = `Module ${module.order_index}`;
    if (lesBadge) lesBadge.textContent = `Lesson ${lesson.order_index} of 5`;
    
    // Generate and inject study content dynamically
    const study = getStudyContent(lesson, state.activeTrack.name);
    
    if (DOM.studyPointsList) {
        DOM.studyPointsList.innerHTML = "";
        study.keyPoints.forEach(pt => {
            const li = document.createElement("li");
            li.textContent = pt;
            DOM.studyPointsList.appendChild(li);
        });
    }
    
    if (DOM.sandboxCode) {
        DOM.sandboxCode.textContent = study.codeSnippet;
    }
    
    if (DOM.studyExerciseDesc) {
        DOM.studyExerciseDesc.textContent = study.exerciseText;
    }
    
    // Highlight selected node visually in learning path
    loadRoadmap(false);
    showInteractionView(DOM.viewLesson);
}

// Mark Lesson Complete Action
if (DOM.btnCompleteLesson) {
    DOM.btnCompleteLesson.addEventListener("click", async () => {
        if (!state.activeLesson) return;
        
        console.log(`[LMS Lesson Completion] Marking lesson complete: ID ${state.activeLesson.id}`);
        try {
            await apiRequest("/lessons/complete", {
                method: "POST",
                body: JSON.stringify({ user_id: state.userId, lesson_id: state.activeLesson.id })
            });
            
            showToast(`Lesson "${state.activeLesson.name}" marked complete!`, "success");
            
            const completedIndex = state.activeLesson.order_index;
            const activeModule = state.roadmap.find(m => m.lessons.some(l => l.id === state.activeLesson.id));
            
            // Refresh stats and state
            await loadDashboardProgress();
            
            // Redirect check: If completing lesson 5, open Module Quiz automatically
            if (completedIndex === 5 && activeModule) {
                console.log("[LMS Lesson Completion] Lesson 5 completed. Redirecting to quiz.");
                showToast("All lessons completed! Redirecting you to the Module Quiz...", "warning");
                triggerQuiz(activeModule.id);
            } else {
                // Auto-select the next lesson in sequence
                const nextLessonSeq = activeModule.lessons.find(l => l.order_index === completedIndex + 1);
                if (nextLessonSeq) {
                    const updatedMod = state.roadmap.find(m => m.id === activeModule.id);
                    const updatedNextLesson = updatedMod.lessons.find(l => l.id === nextLessonSeq.id);
                    console.log(`[LMS Lesson Completion] Auto-selecting next lesson: "${updatedNextLesson.name}"`);
                    selectLesson(updatedNextLesson, updatedMod);
                } else {
                    showInteractionView(DOM.viewLocked);
                    state.activeLesson = null;
                }
            }
        } catch (err) {
            // Handled inside apiRequest
        }
    });
}

// ==========================================
// 9. QUIZ ENGINE IMPLEMENTATION
// ==========================================
async function triggerQuiz(moduleId) {
    state.activeQuizModuleId = moduleId;
    state.activeLesson = null;
    
    try {
        console.log(`[LMS Quiz] Loading quiz for module ID: ${moduleId}`);
        const quizData = await apiRequest(`/quizzes/${moduleId}`);
        const activeModule = state.roadmap.find(m => m.id === moduleId);
        
        if (DOM.quizTitle) {
            DOM.quizTitle.textContent = `Module ${activeModule.order_index} Quiz: ${activeModule.name}`;
        }
        
        if (!DOM.quizQuestionsContainer) return;
        DOM.quizQuestionsContainer.innerHTML = "";
        
        quizData.questions.forEach((q, qIndex) => {
            const qBlock = document.createElement("div");
            qBlock.className = "quiz-question-block";
            
            let optionsHTML = "";
            q.options.forEach((opt, optIdx) => {
                optionsHTML += `
                    <label class="quiz-option-label" data-q-id="${q.id}">
                        <input type="radio" name="question_${q.id}" value="${optIdx}" required>
                        <span>${opt}</span>
                    </label>
                `;
            });
            
            qBlock.innerHTML = `
                <div class="question-text">${qIndex + 1}. ${q.question}</div>
                <div class="quiz-options-list">
                    ${optionsHTML}
                </div>
            `;
            
            // Attach input change & highlight behaviors
            const labels = qBlock.querySelectorAll(".quiz-option-label");
            labels.forEach(lbl => {
                const radioInput = lbl.querySelector("input");
                if (radioInput) {
                    radioInput.addEventListener("change", () => {
                        labels.forEach(l => l.classList.remove("selected"));
                        lbl.classList.add("selected");
                    });
                }
            });
            
            DOM.quizQuestionsContainer.appendChild(qBlock);
        });
        
        // Highlight active quiz module node state
        loadRoadmap(false);
        showInteractionView(DOM.viewQuiz);
    } catch (err) {
        // Handled inside apiRequest
    }
}

// Submit Quiz Form handler
if (DOM.quizForm) {
    DOM.quizForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        if (!state.activeQuizModuleId) return;
        
        console.log(`[LMS Quiz] Submitting quiz for module ID: ${state.activeQuizModuleId}`);
        const formData = new FormData(DOM.quizForm);
        const answers = [];
        
        for (let pair of formData.entries()) {
            const questionId = parseInt(pair[0].replace("question_", ""));
            const optionIdx = parseInt(pair[1]);
            answers.push({
                question_id: questionId,
                selected_option_index: optionIdx
            });
        }
        
        try {
            const result = await apiRequest("/quizzes/submit", {
                method: "POST",
                body: JSON.stringify({
                    user_id: state.userId,
                    module_id: state.activeQuizModuleId,
                    answers: answers
                })
            });
            
            renderQuizResult(result);
        } catch (err) {
            // Handled inside apiRequest
        }
    });
}

// Render Results View
function renderQuizResult(result) {
    if (!DOM.viewQuizResult) return;
    DOM.viewQuizResult.innerHTML = "";
    
    console.log("[LMS Quiz] Grading finished. Rendering result view.");
    const container = document.createElement("div");
    container.className = `quiz-result-body ${result.passed ? 'result-passed' : 'result-failed'}`;
    
    const iconClass = result.passed ? "fa-circle-check" : "fa-circle-xmark";
    
    container.innerHTML = `
        <div class="result-icon-wrapper">
            <i class="fa-solid ${iconClass}"></i>
        </div>
        <h2>${result.passed ? 'Quiz Passed!' : 'Evaluation Failed'}</h2>
        <div class="result-score">Your Score: ${result.score}%</div>
        <p class="result-message">${result.message}</p>
        <button id="btn-quiz-result-continue" class="btn ${result.passed ? 'btn-primary' : 'btn-secondary'} btn-block">
            ${result.passed ? 'Unlock Next Module' : 'Review & Retry Quiz'}
        </button>
    `;
    
    DOM.viewQuizResult.appendChild(container);
    showInteractionView(DOM.viewQuizResult);
    
    // Setup result button action
    const btnContinue = document.getElementById("btn-quiz-result-continue");
    if (btnContinue) {
        btnContinue.addEventListener("click", async () => {
            if (result.passed) {
                console.log("[LMS Quiz] User passed and clicked continue. Reloading progress.");
                await loadDashboardProgress();
                
                // Auto-select first lesson of unlocked module if it exists
                if (result.next_module_id && result.next_lesson_id) {
                    const nextModuleObj = state.roadmap.find(m => m.id === result.next_module_id);
                    if (nextModuleObj) {
                        const nextLessonObj = nextModuleObj.lessons.find(l => l.id === result.next_lesson_id);
                        if (nextLessonObj) {
                            console.log(`[LMS Quiz] Auto-selecting next lesson: "${nextLessonObj.name}"`);
                            selectLesson(nextLessonObj, nextModuleObj);
                            return;
                        }
                    }
                }
                showInteractionView(DOM.viewLocked);
            } else {
                console.log("[LMS Quiz] User failed and clicked retry. Loading quiz again.");
                triggerQuiz(state.activeQuizModuleId);
            }
        });
    }
}
