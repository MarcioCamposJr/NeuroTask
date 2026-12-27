import { fetchAndPopulateDropdown, handleDeviceConnection, checkDeviceStatus } from '/utils/updateStates.js';

function selectPreferredPort(select, port) {
    if (!port) return;
    // Arduino options contain descriptions such as "USB Serial (COM12)".
    const match = Array.from(select.options).find(option =>
        option.value === port || option.value.match(/\bCOM\d+\b/)?.[0] === port
    );
    if (match) {
        select.value = match.value;
    } else {
        const missing = new Option(port + ' (unavailable)', '', false, true);
        missing.disabled = true;
        select.add(missing);
    }
}

export async function initializeHardware() {
    let isTmsActive = false;
    // Navigation modal ref
    const navModalOverlay = document.getElementById('nav-modal-overlay');

    const tmsToggleButton = document.getElementById('tms-toggle-button');

    // Hardware status refs (new card structure)
    const triggerIndicator = document.querySelector('#trigger-hw .hw-card-status .status-indicator');
    const triggerText = document.querySelector('#trigger-hw .hw-card-status .status-text');
    const tmsIndicator = document.querySelector('#tms-hw .hw-card-status .status-indicator');
    const tmsText = document.querySelector('#tms-hw .hw-card-status .status-text');

    // Navigation status — in TMS card row AND in modal
    const navIndicator = document.querySelector('#nav-hw .status-indicator');
    const navText = document.querySelector('#nav-hw .status-text');
    const navModalIndicator = document.getElementById('nav-modal-indicator');
    const navModalText = document.getElementById('nav-modal-text');

    // ===== NAVIGATION MODAL =====
    function openNavModal() { navModalOverlay.classList.add('active'); }
    function closeNavModal() { navModalOverlay.classList.remove('active'); }

    document.getElementById('nav-config-btn').addEventListener('click', openNavModal);
    document.getElementById('nav-modal-close').addEventListener('click', closeNavModal);
    document.getElementById('nav-modal-done').addEventListener('click', closeNavModal);

    document.getElementById('connect-buttom-navigation').addEventListener('click', async () => {
        const val = document.getElementById('nav-system-link').value;
        const [addr, port] = val.replace('http://', '').split(':');
        await handleDeviceConnection('/connect-navigation', {
            address: addr, port: parseInt(port)
        }, navModalIndicator, navModalText, 'Conectado', 'Desconectado');
        // Sync to card
        const isConn = navModalIndicator.classList.contains('connected');
        navIndicator.classList.toggle('connected', isConn);
        navText.textContent = 'Nav: ' + (isConn ? 'Conectado' : 'Desconectado');
    });

    // ===== HARDWARE =====
    document.getElementById('connect-buttom-trigger').addEventListener('click', async () => {
        if (!document.getElementById('arduino-port').value) return;
        await handleDeviceConnection('/connect-trigger', {
            port: document.getElementById('arduino-port').value,
            boudrate: parseInt(document.getElementById('arduino-baudrate').value || 115200)
        }, triggerIndicator, triggerText, 'Conectado', 'Desconectado');
    });

    document.getElementById('connect-buttom-tms').addEventListener('click', async () => {
        const sel = document.getElementById('tms-port');
        if (!sel.value) return;
        await handleDeviceConnection('/connect-tms', {
            port: sel.value, port_name: sel.options[sel.selectedIndex]?.textContent || ''
        }, tmsIndicator, tmsText, 'Conectado', 'Desconectado');
    });

    tmsToggleButton.addEventListener('click', async () => {
        isTmsActive = !isTmsActive;
        try {
            const resp = await fetch('/enable-tms', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ enable: isTmsActive })
            });
            if (!resp.ok) { isTmsActive = !isTmsActive; return; }
            tmsToggleButton.textContent = isTmsActive ? 'Desativar TMS' : 'Ativar TMS';
            tmsToggleButton.classList.toggle('active', isTmsActive);
        } catch (e) { isTmsActive = !isTmsActive; console.error(e); }
    });

    document.getElementById('tms-intensity-btn').addEventListener('click', async () => {
        const intensity = Number(document.getElementById('tms-intensity').value);
        try {
            await fetch('/set-tms-intensity', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ intensity })
            });
        } catch (e) { console.error('Erro ao setar intensidade:', e); }
    });

    let defaults = {};
    try {
        const response = await fetch('/hardware-defaults');
        if (!response.ok) throw new Error('HTTP ' + response.status);
        defaults = await response.json();
        document.getElementById('arduino-baudrate').value = defaults.trigger_baudrate;
        if (defaults.navigation_host) {
            document.getElementById('nav-system-link').value =
                `http://${defaults.navigation_host}:${defaults.navigation_port}`;
        }
    } catch (error) {
        console.warn('Could not load hardware defaults', error);
    }

    try {
        const tmsPort = document.getElementById('tms-port');
        await fetchAndPopulateDropdown('/ports-tms', tmsPort, 'name', 'description');
        selectPreferredPort(tmsPort, defaults.tms_port);
        await checkDeviceStatus('/get-connection-tms', tmsIndicator, tmsText, 'Conectado', 'Desconectado', { 'tms-port': 'port' });
        const triggerPort = document.getElementById('arduino-port');
        await fetchAndPopulateDropdown('/ports-trigger', triggerPort);
        selectPreferredPort(triggerPort, defaults.trigger_port);
        await checkDeviceStatus('/get-connection-trigger', triggerIndicator, triggerText, 'Conectado', 'Desconectado', { 'arduino-port': 'port_name', 'arduino-baudrate': 'boudrate' });
        // Navigation — update both inline + modal status
        await checkDeviceStatus('/get-navigation-status', navModalIndicator, navModalText, 'Conectado', 'Desconectado', { 'nav-system-link': (s) => `http://${s.address}:${s.port}` });
        const navConn = navModalIndicator.classList.contains('connected');
        navIndicator.classList.toggle('connected', navConn);
        navText.textContent = 'Nav: ' + (navConn ? 'Conectado' : 'Desconectado');

        const tmsResp = await fetch('/get-tms-status');
        if (tmsResp.ok) {
            const data = await tmsResp.json();
            isTmsActive = data.is_active;
            tmsToggleButton.textContent = isTmsActive ? 'Desativar TMS' : 'Ativar TMS';
            tmsToggleButton.classList.toggle('active', isTmsActive);
        }
    } catch (e) { console.error("Erro na carga inicial:", e); }


}
