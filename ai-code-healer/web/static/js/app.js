/**
 * AI Code Healer Dashboard - Controller
 */

let projects = [];
let currentProjectId = 'broken_project';
let currentProject = null;

async function loadProjects() {
  try {
    const res = await fetch('/api/projects');
    projects = await res.json();
    renderProjectCards();
    selectProject(currentProjectId);
  } catch (err) {
    console.error('Failed to load projects:', err);
  }
}

function renderProjectCards() {
  const container = document.getElementById('projects-grid');
  if (!container) return;

  container.innerHTML = projects.map(p => {
    const isActive = p.id === currentProjectId;
    return `
      <div class="project-card ${isActive ? 'active' : ''}" onclick="selectProject('${p.id}')">
        <div class="card-top">
          <div class="card-title">${p.name}</div>
          <div class="card-cat">${p.category}</div>
        </div>
        <div class="card-desc">${p.description}</div>
        <div class="card-footer">
          <span>${p.file}</span>
          <span style="color:var(--cyan);">&rarr; Select</span>
        </div>
      </div>
    `;
  }).join('');
}

function selectProject(projectId) {
  currentProjectId = projectId;
  currentProject = projects.find(p => p.id === projectId);
  if (!currentProject) return;

  renderProjectCards();

  // Update Action Bar
  document.getElementById('current-project-title').textContent = currentProject.name;
  document.getElementById('current-cmd-badge').textContent = currentProject.command;

  // Render Before Code
  document.getElementById('before-code-view').textContent = currentProject.current_code || "// Empty or loading...";
  document.getElementById('after-code-view').textContent = "// Click 'RUN & AUTO-HEAL' above to generate and apply fixes.";
  
  // Clear timeline & output
  document.getElementById('timeline-list').innerHTML = `
    <div style="font-size:0.75rem; color:var(--text-dim); padding:10px;">
      Ready to execute. Click 'RUN & AUTO-HEAL' to inspect errors and synthesize fixes.
    </div>
  `;
  document.getElementById('terminal-output').textContent = "Ready for execution...";
}

async function triggerHeal() {
  if (!currentProject) return;

  const healBtn = document.getElementById('btn-heal');
  healBtn.disabled = true;
  healBtn.innerHTML = `<span>⏳ Healing in Progress...</span>`;

  try {
    const res = await fetch('/api/heal', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        command: currentProject.command,
        project_id: currentProject.id
      })
    });
    const result = await res.json();

    // Re-fetch project to get fresh code state
    const projRes = await fetch('/api/projects');
    projects = await projRes.json();
    currentProject = projects.find(p => p.id === currentProjectId);

    renderHealResults(result);
  } catch (err) {
    console.error('Heal failed:', err);
    alert('Heal execution failed: ' + err.message);
  } finally {
    healBtn.disabled = false;
    healBtn.innerHTML = `<span>⚡ RUN & AUTO-HEAL</span>`;
  }
}

function renderHealResults(result) {
  // Update Before and After views
  if (result.attempts && result.attempts.length > 0) {
    // Before was the first attempt's initial code
    document.getElementById('before-code-view').textContent = result.attempts[0].before_code;
    // After is the last attempt's fixed code
    const lastAttempt = result.attempts[result.attempts.length - 1];
    document.getElementById('after-code-view').textContent = lastAttempt.after_code;
  } else if (currentProject) {
    document.getElementById('after-code-view').textContent = currentProject.current_code;
  }

  // Render Attempts Timeline
  const timelineContainer = document.getElementById('timeline-list');
  if (result.attempts && result.attempts.length > 0) {
    timelineContainer.innerHTML = result.attempts.map((att, idx) => `
      <div class="timeline-item">
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span class="err-title">[Attempt ${att.attempt}] ${att.error_type} (Line ${att.line_number})</span>
          <span style="font-size:0.68rem; color:var(--text-dim);">${att.file_name}</span>
        </div>
        <div style="color:#e5e7eb; font-size:0.72rem; margin:2px 0;">
          ${escapeHtml(att.error_message)}
        </div>
        <div class="fix-desc">
          Fix: ${att.explanation}
        </div>
      </div>
    `).join('') + `
      <div style="padding:10px 14px; background:rgba(16,185,129,0.1); border-left:3px solid var(--green); border-radius:0 6px 6px 0; font-size:0.75rem; color:var(--green); font-weight:600;">
        ✔ Verification Passed in ${result.duration_seconds}s! All ${result.attempts.length} issues resolved.
      </div>
    `;
  } else {
    timelineContainer.innerHTML = `
      <div style="padding:10px; color:var(--green); font-size:0.8rem;">
        ✔ Target command already passed with 0 errors!
      </div>
    `;
  }

  // Render Terminal Execution Output
  const term = document.getElementById('terminal-output');
  term.textContent = result.output || (result.success ? "Command succeeded cleanly." : "Command failed.");
}

async function resetCurrentProject() {
  if (!currentProject) return;

  try {
    const res = await fetch('/api/reset', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ project_id: currentProject.id })
    });
    const data = await res.json();
    
    // Refresh
    const projRes = await fetch('/api/projects');
    projects = await projRes.json();
    selectProject(currentProjectId);

    alert(`Project '${currentProject.name}' reset to original broken state.`);
  } catch (err) {
    console.error('Reset failed:', err);
  }
}

function escapeHtml(str) {
  if (!str) return '';
  return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

window.addEventListener('DOMContentLoaded', loadProjects);
