document.addEventListener('DOMContentLoaded', ()=>{
    const handleStimulus = (isRunning, instruction, phase, target, visual = 'hands') => {
        const cue = document.getElementById('cue');
        document.querySelector('.hands-container').hidden = visual !== 'hands';
        cue.hidden = visual === 'hands' || visual === 'blank';
        cue.className = visual;
        if (visual !== 'hands') return;
        const handLeft = document.getElementById('hand-left');
        const handRight = document.getElementById('hand-right');
        const cross = document.getElementById('focus-cross');

        // Logic to determine active hands based on target (1=Right, 2=Left, 3=Bilateral)
        let isLeftActive = (target === 2 || target === 3);
        let isRightActive = (target === 1 || target === 3);

        if (isRunning) {
            // Apply hands opacity based on active state (only active during prep and task)
            if (phase === 'prep' || phase === 'task') {
                handLeft.classList.toggle('active', isLeftActive);
                handRight.classList.toggle('active', isRightActive);
            } else {
                handLeft.classList.remove('active');
                handRight.classList.remove('active');
            }

            // Cross turns red only during task phase
            cross.classList.toggle('active', phase === 'task');
        } else {
            handLeft.classList.remove('active');
            handRight.classList.remove('active');
            cross.classList.remove('active');
        }
    };

    let revision = 0;
    const updateStimulus = async() => {
        try {
            const current = revision;
            const response = await fetch('/stimulus-exp');
            const data = await response.json();
            if (current !== revision) return;
            handleStimulus(data.is_running, data.instruction, data.phase, data.target, data.visual);
        } catch (error) {
            console.error("Failed to load stimulus:", error);
        }
    };

    function connect() {
        const proto = location.protocol === 'https:' ? 'wss' : 'ws';
        console.log(`${proto}://${location.host}/ws/stimulus`);
        const ws = new WebSocket(`${proto}://${location.host}/ws/stimulus`);
        ws.onopen = updateStimulus;
        ws.onmessage = (ev) => {
            revision++;
            const { r, i, p, t, v } = JSON.parse(ev.data);
            handleStimulus(r, i, p, t, v);
            ws.send(JSON.stringify({trigger: true}));
        };
        ws.onclose = () => setTimeout(connect, 500);
    }
    connect();
});