export async function initializeProtocol(phaseState, triggerCodes, updateDiagram) {
    const startButton = document.getElementById('start-button');
    const numTrials = document.getElementById('num-trials');
    const randomizeToggle = document.getElementById('randomize-toggle');
    const seedGroup = document.getElementById('seed-group');
    const seedValue = document.getElementById('seed-value');
    const condition = document.getElementById('rest-condition');
    const marker = document.getElementById('rest-code');
    const length = document.getElementById('rest-length');
    condition.onchange = () => { marker.value = condition.value === 'eyes_open' ? 6 : 7; };
    function buildConfig() {
        const taskId = document.querySelector('.task-button.selected').dataset.taskId;
        if (taskId === 'resting_state') {
            return {task_type: taskId, num_trials: 1, resting_block: {
                condition: condition.value, duration_seconds: length.valueAsNumber, marker: marker.valueAsNumber
            }};
        }
        if (taskId === 'motor_imagery') {
            const config = {task_type: taskId, num_trials: numTrials.valueAsNumber,
                randomize: randomizeToggle.checked, seed: seedValue.value ? seedValue.valueAsNumber : null};
            for (const name of ['rest', 'prep', 'task']) {
                config[name] = {duration_seconds: document.getElementById('mi-' + name).valueAsNumber};
            }
            return config;
        }
        const ts = phaseState.task;
        let movementType = 'right_hand';
        const selected = ts.taskTypes || ['right_hand'];
        if (selected.length === 1) movementType = selected[0];
        else if (selected.length > 1) movementType = 'mixed';
        else { movementType = 'right_hand'; selected.push('right_hand'); }

        function buildPulseConfig(phase) {
            const p = phaseState[phase].pulse;
            return {
                enabled: p.enabled,
                pulses: p.points.map(pt => ({ position_ms: pt.position, jitter_ms: pt.jitter }))
            };
        }

        return {
            task_type: document.querySelector('.task-button.selected')?.dataset.taskId || 'finger_tapping',
            num_trials: parseInt(numTrials.value) || 10,
            randomize: randomizeToggle.checked,
            seed: seedValue.value ? parseInt(seedValue.value) : null,
            rest: { duration_seconds: phaseState.rest.duration, jitter_seconds: phaseState.rest.jitter },
            prep: { duration_seconds: phaseState.prep.duration, jitter_seconds: phaseState.prep.jitter },
            task: { duration_seconds: phaseState.task.duration, jitter_seconds: phaseState.task.jitter },
            pulse_rest: buildPulseConfig('rest'),
            pulse_prep: buildPulseConfig('prep'),
            pulse_task: buildPulseConfig('task'),
            movement_type: movementType,
            mixed_task_types: selected,
            tms_intensity: Number(document.getElementById('tms-intensity').value),
            trigger_codes: { ...triggerCodes },
        };

    }

    function applyProtocol(data) {
        document.querySelector(`[data-task-id="${data.task_type}"]`).click();
        if (data.task_type === 'resting_state') {
            condition.value = data.resting_block.condition;
            length.value = data.resting_block.duration_seconds;
            marker.value = data.resting_block.marker;
            return;
        }
        numTrials.value = data.num_trials;
        randomizeToggle.checked = data.randomize;
        seedGroup.style.display = data.randomize ? 'flex' : 'none';
        seedValue.value = data.seed ?? '';
        if (data.task_type === 'motor_imagery') {
            for (const name of ['rest', 'prep', 'task']) {
                document.getElementById('mi-' + name).value = data[name].duration_seconds;
            }
            return;
        }
        document.getElementById('tms-intensity').value = data.tms_intensity;
        Object.assign(triggerCodes, data.trigger_codes);
        for (const name of ['rest', 'prep', 'task']) {
            const pulse = data['pulse_' + name];
            phaseState[name] = {
                duration: data[name].duration_seconds, jitter: data[name].jitter_seconds,
                pulse: { enabled: pulse.enabled, points: pulse.pulses.map(p => ({
                    position: p.position_ms, jitter: p.jitter_ms
                })) }
            };
        }
        phaseState.task.taskTypes = data.mixed_task_types.length ? data.mixed_task_types : [data.movement_type];
        updateDiagram();
    }

    async function loadProtocol(data) {
        if (data.phases) {
            const phases = data.phases;
            data.task_type = data.task || 'finger_tapping';
            data.mixed_task_types = phases.task.taskTypes || [];
            for (const name of ['rest', 'prep', 'task']) {
                const phase = phases[name];
                data[name] = { duration_seconds: phase.duration, jitter_seconds: phase.jitter };
                data['pulse_' + name] = { enabled: phase.pulse.enabled,
                    pulses: phase.pulse.points.map(p => ({position_ms:p.position, jitter_ms:p.jitter})) };
            }
            delete data.phases;
        }
        if (!data.task_type || (data.task_type !== 'resting_state' && (!data.task || !data.rest || !data.prep))) throw Error('Incomplete protocol');
        const resp = await fetch('/validate-protocol', {
            method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data)
        });
        if (!resp.ok) throw Error('Unsupported or invalid protocol');
        applyProtocol(await resp.json());
    }

    const file = document.getElementById('protocol-file');
    document.getElementById('import-button').onclick = () => file.click();
    file.onchange = async () => {
        if (!file.files.length) return;
        try { await loadProtocol(JSON.parse(await file.files[0].text())); }
        catch (error) { alert('Cannot import protocol: ' + error.message); }
        finally { file.value = ''; }
    };
    function validBlock() {
        if (!document.getElementById('imagery-settings').hidden) {
            return numTrials.reportValidity() && Array.from(document.querySelectorAll('#imagery-settings input'))
                .every(input => input.reportValidity());
        }
        if (document.getElementById('resting-settings').hidden) return true;
        length.required = marker.required = true;
        return length.reportValidity() && marker.reportValidity();
    }
    document.getElementById('export-button').onclick = () => {
        if (!validBlock()) return;
        const config = buildConfig();
        const link = document.createElement('a');
        link.download = config.task_type + '.json';
        link.href = URL.createObjectURL(new Blob([JSON.stringify(config, null, 2)], {type:'application/json'}));
        link.click();
        setTimeout(() => URL.revokeObjectURL(link.href), 1000);
    };
    startButton.addEventListener('click', async () => {
        if (!validBlock()) return;
        const config = buildConfig();
        try {
            const resp = await fetch('/set-config', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(config)
            });
            if (!resp.ok) throw new Error(`${resp.status}`);
            window.location.href = '/monitor';
        } catch (e) { alert('Could not start: ' + e.message); }
    });


    try {
        const response = await fetch('/default-config');
        if (!response.ok) throw Error(response.status);
        await loadProtocol(await response.json());
    } catch (error) { alert('Check the local protocol: ' + error.message); }

}
