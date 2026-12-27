export function initializePhases(phaseState, triggerCodes, numTrials, trialCountDisplay) {
    let currentModalPhase = null;
    // Phase modal refs
    const modalOverlay = document.getElementById('modal-overlay');
    const modalDot = document.getElementById('modal-dot');
    const modalTitle = document.getElementById('modal-title');
    const modalDuration = document.getElementById('modal-duration');
    const modalJitter = document.getElementById('modal-jitter');
    const modalTaskTypes = document.getElementById('modal-task-types');
    const modalPulseEnabled = document.getElementById('modal-pulse-enabled');
    const pulseCountGroup = document.getElementById('pulse-count-group');
    const modalPulseCount = document.getElementById('modal-pulse-count');
    const pulseRowsContainer = document.getElementById('pulse-rows-container');

    // Trigger modal ref
    const triggerModalOverlay = document.getElementById('trigger-modal-overlay');

    // ===== DIAGRAM =====
    function updateDiagram() {
        for (const phase of ['rest', 'prep', 'task']) {
            const s = phaseState[phase];
            const timeLabel = document.getElementById(`${phase}-time-label`);
            let txt = `${s.duration}s`;
            if (s.jitter > 0) txt += ` ± ${s.jitter}s`;
            timeLabel.textContent = txt;

            const pulseLabel = document.getElementById(`${phase}-pulse-label`);
            if (s.pulse.enabled && s.pulse.points.length > 0) {
                pulseLabel.textContent = `⚡ × ${s.pulse.points.length}`;
            } else {
                pulseLabel.textContent = '—';
            }

            const track = document.getElementById(`${phase}-timeline`).querySelector('.timeline-track');
            track.querySelectorAll('.timeline-region, .timeline-marker').forEach(el => el.remove());

            if (s.pulse.enabled && s.duration > 0) {
                const durMs = s.duration * 1000;
                for (const p of s.pulse.points) {
                    const centerPct = Math.min(98, Math.max(1, (p.position / durMs) * 100));
                    if (p.jitter > 0) {
                        const leftPct = Math.max(0, ((p.position - p.jitter) / durMs) * 100);
                        const rightPct = Math.min(100, ((p.position + p.jitter) / durMs) * 100);
                        const region = document.createElement('div');
                        region.className = 'timeline-region';
                        region.style.left = `${leftPct}%`;
                        region.style.width = `${Math.max(2, rightPct - leftPct)}%`;
                        track.appendChild(region);
                    }
                    const marker = document.createElement('div');
                    marker.className = 'timeline-marker';
                    marker.style.left = `${centerPct}%`;
                    track.appendChild(marker);
                }
            }
        }
        trialCountDisplay.textContent = numTrials.value;
    }

    // ===== PHASE MODAL =====
    const phaseNames = { rest: 'Repouso', prep: 'Preparo', task: 'Tarefa' };
    const phaseColors = { rest: '#7a7a85', prep: '#e6b800', task: '#00BFFF' };

    function renderPulseRows(count) {
        pulseRowsContainer.innerHTML = '';
        if (!currentModalPhase) return;
        const points = phaseState[currentModalPhase].pulse.points;
        for (let i = 0; i < count; i++) {
            const existing = points[i] || { position: 500, jitter: 0 };
            const row = document.createElement('div');
            row.className = 'pulse-row';
            row.innerHTML = `
                <span class="pulse-row-label">P${i + 1}</span>
                <div class="form-group">
                    <label>Posição (ms)</label>
                    <input type="number" class="pulse-pos-input" data-index="${i}" value="${existing.position}" min="0">
                </div>
                <div class="form-group">
                    <label>Jitter ±(ms)</label>
                    <input type="number" class="pulse-jitter-input" data-index="${i}" value="${existing.jitter}" min="0">
                </div>
            `;
            pulseRowsContainer.appendChild(row);
        }
    }

    function openPhaseModal(phase) {
        currentModalPhase = phase;
        const s = phaseState[phase];
        modalDot.style.background = phaseColors[phase];
        modalTitle.textContent = `Configurar ${phaseNames[phase]}`;
        modalDuration.value = s.duration;
        modalJitter.value = s.jitter;
        modalPulseEnabled.checked = s.pulse.enabled;
        const showPulse = s.pulse.enabled;
        pulseCountGroup.style.display = showPulse ? 'flex' : 'none';
        pulseRowsContainer.style.display = showPulse ? 'flex' : 'none';
        modalPulseCount.value = s.pulse.points.length;
        if (showPulse) renderPulseRows(s.pulse.points.length);
        if (phase === 'task') {
            modalTaskTypes.style.display = 'block';
            document.querySelectorAll('input[name="modal-task-type"]').forEach(cb => {
                cb.checked = s.taskTypes?.includes(cb.value) || false;
            });
        } else {
            modalTaskTypes.style.display = 'none';
        }
        modalOverlay.classList.add('active');
    }

    function closePhaseModal() {
        modalOverlay.classList.remove('active');
        currentModalPhase = null;
    }

    function savePhaseModal() {
        if (!currentModalPhase) return;
        const s = phaseState[currentModalPhase];
        s.duration = parseFloat(modalDuration.value) || 0;
        s.jitter = parseFloat(modalJitter.value) || 0;
        s.pulse.enabled = modalPulseEnabled.checked;
        if (s.pulse.enabled) {
            const posInputs = pulseRowsContainer.querySelectorAll('.pulse-pos-input');
            const jitterInputs = pulseRowsContainer.querySelectorAll('.pulse-jitter-input');
            s.pulse.points = [];
            for (let i = 0; i < posInputs.length; i++) {
                s.pulse.points.push({
                    position: parseFloat(posInputs[i].value) || 0,
                    jitter: parseFloat(jitterInputs[i].value) || 0,
                });
            }
        }
        if (currentModalPhase === 'task') {
            s.taskTypes = Array.from(document.querySelectorAll('input[name="modal-task-type"]:checked')).map(cb => cb.value);
        }
        updateDiagram();
        closePhaseModal();
    }

    document.querySelectorAll('.phase-block').forEach(block => {
        block.setAttribute('role', 'button');
        block.addEventListener('keydown', event => {
            if (event.key === 'Enter' || event.key === ' ') {
                event.preventDefault();
                block.click();
            }
        });
        block.addEventListener('click', () => openPhaseModal(block.dataset.phase));
    });
    document.getElementById('modal-close').addEventListener('click', closePhaseModal);
    document.getElementById('modal-cancel').addEventListener('click', closePhaseModal);
    document.getElementById('modal-save').addEventListener('click', savePhaseModal);
    modalPulseEnabled.addEventListener('change', () => {
        const show = modalPulseEnabled.checked;
        pulseCountGroup.style.display = show ? 'flex' : 'none';
        pulseRowsContainer.style.display = show ? 'flex' : 'none';
        if (show) renderPulseRows(parseInt(modalPulseCount.value) || 1);
    });
    modalPulseCount.addEventListener('input', () => {
        renderPulseRows(Math.max(1, Math.min(10, parseInt(modalPulseCount.value) || 1)));
    });

    // ===== TRIGGER CODES MODAL =====
    function openTriggerModal() {
        document.getElementById('tc-rest').value = triggerCodes.rest;
        document.getElementById('tc-prep').value = triggerCodes.prep;
        document.getElementById('tc-task-right').value = triggerCodes.task_right;
        document.getElementById('tc-task-left').value = triggerCodes.task_left;
        document.getElementById('tc-task-bilateral').value = triggerCodes.task_bilateral;
        document.getElementById('tc-tms-pulse').value = triggerCodes.tms_pulse;
        triggerModalOverlay.classList.add('active');
    }
    function closeTriggerModal() { triggerModalOverlay.classList.remove('active'); }
    function saveTriggerModal() {
        triggerCodes.rest = parseInt(document.getElementById('tc-rest').value) || 1;
        triggerCodes.prep = parseInt(document.getElementById('tc-prep').value) || 2;
        triggerCodes.task_right = parseInt(document.getElementById('tc-task-right').value) || 3;
        triggerCodes.task_left = parseInt(document.getElementById('tc-task-left').value) || 4;
        triggerCodes.task_bilateral = parseInt(document.getElementById('tc-task-bilateral').value) || 5;
        triggerCodes.tms_pulse = parseInt(document.getElementById('tc-tms-pulse').value) || 10;
        closeTriggerModal();
    }
    document.getElementById('trigger-config-btn').addEventListener('click', openTriggerModal);
    document.getElementById('trigger-modal-close').addEventListener('click', closeTriggerModal);
    document.getElementById('trigger-modal-cancel').addEventListener('click', closeTriggerModal);
    document.getElementById('trigger-modal-save').addEventListener('click', saveTriggerModal);

    return updateDiagram;
}
