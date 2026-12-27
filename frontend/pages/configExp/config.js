import { initializeHardware } from './hardware.js';
import { initializePhases } from './phases.js';
import { initializeProtocol } from './protocol.js';

const TASK_CONFIG = [
    { id: 'finger_tapping', name: 'Finger Tapping', hasMovementTypes: true },
    { id: 'motor_imagery', name: 'Motor Imagery' },
    { id: 'resting_state', name: 'Resting State' },
];

// ===== STATE =====
const phaseState = {
    rest: { duration: 5, jitter: 0, pulse: { enabled: false, points: [{ position: 500, jitter: 0 }] } },
    prep: { duration: 3, jitter: 0, pulse: { enabled: false, points: [{ position: 500, jitter: 0 }] } },
    task: { duration: 5, jitter: 0, pulse: { enabled: false, points: [{ position: 500, jitter: 0 }] }, taskTypes: ['right_hand'] }
};

const triggerCodes = {
    rest: 1, prep: 2, task_right: 3, task_left: 4, task_bilateral: 5, tms_pulse: 10
};

document.addEventListener('DOMContentLoaded', async () => {
    const taskListContainer = document.getElementById('task-list');
    const numTrials = document.getElementById('num-trials');
    const randomizeToggle = document.getElementById('randomize-toggle');
    const seedGroup = document.getElementById('seed-group');
    const seedValue = document.getElementById('seed-value');
    const trialCountDisplay = document.getElementById('trial-count-display');

    // ===== HEADER CONTROLS =====
    randomizeToggle.addEventListener('change', () => {
        seedGroup.style.display = randomizeToggle.checked ? 'flex' : 'none';
        if (!randomizeToggle.checked) seedValue.value = '';
    });
    numTrials.addEventListener('input', () => { trialCountDisplay.textContent = numTrials.value; });

    // ===== TASK BUTTONS =====
    function initializeTaskButtons() {
        taskListContainer.innerHTML = '';
        TASK_CONFIG.forEach((task, i) => {
            const btn = document.createElement('button');
            btn.className = 'task-button';
            btn.textContent = task.name;
            btn.dataset.taskId = task.id;
            if (i === 0) btn.classList.add('selected');
            btn.addEventListener('click', () => {
                document.querySelectorAll('.task-button').forEach(b => b.classList.remove('selected'));
                btn.classList.add('selected');
                const resting = task.id === 'resting_state';
                document.getElementById('resting-settings').hidden = !resting;
                const imagery = task.id === 'motor_imagery';
                document.getElementById('imagery-settings').hidden = !imagery;
                document.querySelector('.diagram-section').hidden = resting || imagery;
                document.getElementById('trigger-config-btn').hidden = resting || imagery;
                numTrials.min = numTrials.step = imagery ? 2 : 1;
                numTrials.closest('.inline-field').hidden = resting;
                randomizeToggle.closest('.inline-field').hidden = resting;
                seedGroup.hidden = resting;
            });
            taskListContainer.appendChild(btn);
        });
    }

    initializeTaskButtons();
    const updateDiagram = initializePhases(phaseState, triggerCodes, numTrials, trialCountDisplay);
    updateDiagram();
    await initializeProtocol(phaseState, triggerCodes, updateDiagram);
    await initializeHardware();
});
