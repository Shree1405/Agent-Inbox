/**
 * AWDS Assistant Dashboard Logic
 * Handles Email Inbox triage and Task Management.
 */

const API_BASE = window.location.origin;

const elements = {
    modeSelector: document.getElementById('mode-selector'),
    resetBtn: document.getElementById('reset-btn'),
    modalResetBtn: document.getElementById('modal-reset-btn'),
    timeBar: document.getElementById('time-bar'),
    timeText: document.getElementById('time-text'),
    budgetBar: document.getElementById('budget-bar'),
    budgetText: document.getElementById('budget-text'),
    rewardText: document.getElementById('reward-text'),
    lastActionText: document.getElementById('last-action-text'),
    inboxBody: document.getElementById('inbox-body'),
    inboxCount: document.getElementById('inbox-count'),
    tasksBody: document.getElementById('tasks-body'),
    taskCount: document.getElementById('task-count'),
    actionLog: document.getElementById('action-log'),
    overlay: document.getElementById('overlay'),
    finalScore: document.getElementById('final-score'),
    gradeReason: document.getElementById('grade-reason'),
    
    // Action Modal
    actionModal: document.getElementById('action-modal'),
    modalTitle: document.getElementById('modal-title'),
    modalSubmitBtn: document.getElementById('modal-submit-btn'),
    modalCloseBtn: document.getElementById('modal-close-btn'),
    triageFields: document.getElementById('triage-fields'),
    extractionFields: document.getElementById('extraction-fields'),
    emailCategory: document.getElementById('email-category'),
    emailPriority: document.getElementById('email-priority'),
    taskDesc: document.getElementById('task-desc'),
    taskDeadline: document.getElementById('task-deadline')
};

let currentState = null;
let currentActionTargetId = null;
let currentActionMode = 'triage';

async function apiRequest(endpoint, method = 'GET', body = null) {
    const options = { method, headers: { 'Content-Type': 'application/json' } };
    if (body) options.body = JSON.stringify(body);
    const response = await fetch(`${API_BASE}${endpoint}`, options);
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || 'API Error');
    return data;
}

// ── State Actions ────────────────────────────────────────────────────────────

async function resetSimulation() {
    const mode = elements.modeSelector.value;
    const data = await apiRequest('/reset', 'POST', { task_mode: mode });
    currentState = data.observation;
    elements.actionLog.innerHTML = '';
    addLog(`Assistant shift started: ${mode.toUpperCase()} MODE.`);
    elements.overlay.classList.add('hidden');
    elements.actionModal.classList.add('hidden');
    updateUI();
}

async function handleAction(action) {
    const mode = elements.modeSelector.value;
    try {
        const data = await apiRequest('/step', 'POST', { task_mode: mode, action });
        currentState = data.observation;
        addLog(`${action.action_type.replace('_', ' ')}: item ${action.item_id} | res: ${data.reward.toFixed(3)}`);
        if (data.done) finishEpisode();
        updateUI();
    } catch (err) {
        addLog(`Error: ${err.message}`, 'error');
    }
}

async function finishEpisode() {
    const mode = elements.modeSelector.value;
    const grade = await apiRequest(`/grade?task_mode=${mode}`);
    elements.finalScore.textContent = grade.score.toFixed(4);
    elements.gradeReason.textContent = grade.reason;
    elements.overlay.classList.remove('hidden');
}

// ── UI Modal Handlers ────────────────────────────────────────────────────────

function openTriage(emailId) {
    currentActionTargetId = emailId;
    currentActionMode = 'triage';
    elements.modalTitle.textContent = `Triage Email #${emailId}`;
    elements.triageFields.classList.remove('hidden');
    elements.extractionFields.classList.add('hidden');
    elements.actionModal.classList.remove('hidden');
}

function openExtraction(emailId) {
    currentActionTargetId = emailId;
    currentActionMode = 'extraction';
    elements.modalTitle.textContent = `Extract Task from Email #${emailId}`;
    elements.triageFields.classList.add('hidden');
    elements.extractionFields.classList.remove('hidden');
    elements.actionModal.classList.remove('hidden');
}

elements.modalSubmitBtn.addEventListener('click', () => {
    if (currentActionMode === 'triage') {
        handleAction({
            action_type: 'triage_email',
            item_id: currentActionTargetId,
            category: elements.emailCategory.value,
            priority: parseInt(elements.emailPriority.value)
        });
    } else {
        handleAction({
            action_type: 'extract_task',
            item_id: currentActionTargetId,
            description: elements.taskDesc.value,
            deadline: parseInt(elements.taskDeadline.value)
        });
    }
    elements.actionModal.classList.add('hidden');
});

// ── UI Sync ──────────────────────────────────────────────────────────────────

function updateUI() {
    if (!currentState) return;

    const res = currentState.resources;
    elements.timeText.textContent = `${res.time_remaining} Units`;
    elements.budgetText.textContent = `$${res.budget_remaining.toFixed(0)}`;
    elements.rewardText.textContent = (currentState.cumulative_reward || 0).toFixed(3);
    
    // Render Inbox
    elements.inboxCount.textContent = `${currentState.inbox.length} Messages`;
    elements.inboxBody.innerHTML = currentState.inbox.map(email => `
        <tr class="fade-up">
            <td><strong>${email.subject}</strong></td>
            <td>${email.sender}</td>
            <td><span class="status-badge status-${email.status}">${email.status}</span></td>
            <td>
                ${email.status === 'unread' ? `<button class="glass-btn primary small-btn" onclick="openTriage(${email.id})">Triage</button>` : ''}
                ${email.status === 'triaged' ? `<button class="glass-btn small-btn" onclick="openExtraction(${email.id})">Extract</button>` : ''}
            </td>
        </tr>
    `).join('');

    // Render Tasks
    elements.taskCount.textContent = `${currentState.tasks.length} Tasks`;
    elements.tasksBody.innerHTML = currentState.tasks.map(task => `
        <tr class="fade-up">
            <td>${task.description}</td>
            <td>By Step ${task.deadline}</td>
            <td><span class="status-badge status-${task.status}">${task.status}</span></td>
            <td>
                ${task.status === 'pending' ? `<button class="glass-btn primary small-btn" onclick="handleAction({action_type:'execute_task', item_id:${task.id}})">Execute</button>` : '—'}
            </td>
        </tr>
    `).join('');
}

function addLog(msg, type = 'info') {
    const entry = document.createElement('div');
    entry.className = `log-entry ${type}`;
    const time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    entry.innerHTML = `<span class="log-timestamp">[${time}]</span> ${msg}`;
    elements.actionLog.prepend(entry);
}

async function syncState() {
    try {
        const mode = elements.modeSelector.value;
        const data = await apiRequest(`/state?task_mode=${mode}`);
        if (data.status === 'not_initialized') return;
        
        // Only update if something changed (step_count)
        if (!currentState || data.step_count !== currentState.step_count) {
            currentState = data;
            updateUI();
        }
    } catch (err) {
        // Silent fail for background polling
    }
}

// ── Global Handlers & Init ──────────────────────────────────────────────────

window.openTriage = openTriage;
window.openExtraction = openExtraction;
window.handleAction = handleAction;

elements.resetBtn.addEventListener('click', resetSimulation);
elements.modalResetBtn.addEventListener('click', resetSimulation);
elements.modalCloseBtn.addEventListener('click', () => elements.actionModal.classList.add('hidden'));

// Start polling
setInterval(syncState, 2000);

window.addEventListener('load', resetSimulation);
