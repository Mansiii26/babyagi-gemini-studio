function setPreset(text) {
  document.getElementById('objective').value = text;
}

function appendLog(className, text) {
  const box = document.getElementById('consoleOutput');
  const div = document.createElement('div');
  div.className = className;
  div.textContent = text;
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

function clearLogs() {
  document.getElementById('consoleOutput').innerHTML = '';
}

function renderFiles(files) {
  const container = document.getElementById('filesList');
  if (!files || files.length === 0) return;
  container.innerHTML = files
    .map(f => `<a class="file-pill" href="/api/files/${encodeURIComponent(f)}" download>Download ${f}</a>`)
    .join('');
}

async function startAgent() {
  const objective = document.getElementById('objective').value.trim();
  const initial_task = document.getElementById('initialTask').value.trim();
  const max_steps = parseInt(document.getElementById('maxSteps').value, 10);
  const api_key = document.getElementById('apiKey').value.trim();
  const btn = document.getElementById('runBtn');
  const statusBadge = document.getElementById('statusBadge');

  if (!objective) {
    alert("Please enter an objective first.");
    return;
  }

  btn.disabled = true;
  statusBadge.innerHTML = 'Status: <span style="color:#f59e0b;">Running Agents...</span>';
  clearLogs();

  try {
    const response = await fetch('/api/run', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ objective, initial_task, max_steps, api_key })
    });

    if (!response.ok) {
      throw new Error(`Server returned HTTP ${response.status}`);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const parts = buffer.split('\n\n');
      buffer = parts.pop();

      for (const part of parts) {
        if (!part.startsWith('data: ')) continue;
        const data = JSON.parse(part.slice(6));

        if (data.type === 'status') {
          appendLog('msg-status', data.message);
        } else if (data.type === 'task_start') {
          appendLog('msg-step', `Step ${data.step}/${data.max_steps} — Executing: ${data.current_task}`);
          const qList = document.getElementById('taskQueue');
          qList.innerHTML =
            `<li class="queue-item active">Active: ${data.current_task}</li>` +
            data.queue.map(t => `<li class="queue-item">${t}</li>`).join('');
        } else if (data.type === 'log') {
          appendLog('msg-log', data.message);
        } else if (data.type === 'task_done') {
          appendLog('msg-done', `ChangePropagationAgent Review:\n${data.changes}`);
          if (data.files) renderFiles(data.files);
        } else if (data.type === 'complete') {
          appendLog('msg-done', data.message);
          statusBadge.innerHTML = 'Status: <span style="color:#10b981;">Completed</span>';
        } else if (data.type === 'error') {
          appendLog('msg-error', data.message);
          statusBadge.innerHTML = 'Status: <span style="color:#f43f5e;">Error</span>';
        }
      }
    }
  } catch (err) {
    appendLog('msg-error', `Connection error: ${err.message}`);
    statusBadge.innerHTML = 'Status: <span style="color:#f43f5e;">Error</span>';
  } finally {
    btn.disabled = false;
  }
}
