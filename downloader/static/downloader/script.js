const themeToggle = document.getElementById('theme-toggle');
const urlInput = document.getElementById('url');
const downloadForm = document.getElementById('download-form');
const progressContainer = document.getElementById('progress-container');
const progressStatus = document.getElementById('progress-status');
const progressFill = document.getElementById('progress-fill');
const downloadResult = document.getElementById('download-result');

function setTheme(isDark) {
    if (isDark) {
        document.body.classList.add('dark-mode');
    } else {
        document.body.classList.remove('dark-mode');
    }
    updateToggleIcon(isDark);
    localStorage.setItem('downloadTheme', isDark ? 'dark' : 'light');
}

function updateToggleIcon(isDark) {
    const icon = themeToggle.querySelector('.toggle-icon');
    if (!icon) return;
    if (isDark) {
        icon.classList.remove('bi-sun-fill');
        icon.classList.add('bi-moon-fill');
    } else {
        icon.classList.remove('bi-moon-fill');
        icon.classList.add('bi-sun-fill');
    }
}

function playSuccessSound() {
    const AudioContext = window.AudioContext || window.webkitAudioContext;
    if (!AudioContext) {
        return;
    }
    const audioCtx = new AudioContext();
    const oscillator = audioCtx.createOscillator();
    const gainNode = audioCtx.createGain();
    oscillator.type = 'sine';
    oscillator.frequency.value = 880;
    gainNode.gain.value = 0.15;
    oscillator.connect(gainNode);
    gainNode.connect(audioCtx.destination);
    oscillator.start();
    oscillator.stop(audioCtx.currentTime + 0.2);
    oscillator.onended = () => audioCtx.close();
}

function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return parts.pop().split(';').shift();
}

function setProgress(percent, message) {
    progressContainer.classList.remove('hidden');
    progressStatus.textContent = message;
    progressFill.style.width = `${percent}%`;
}

let toastTimeout = null;

function setResult(message, isError = false, autoHide = true) {
    downloadResult.classList.remove('hidden');
    downloadResult.textContent = message;
    downloadResult.classList.toggle('error', isError);
    downloadResult.classList.toggle('success', !isError);

    if (toastTimeout) {
        clearTimeout(toastTimeout);
    }

    if (autoHide) {
        toastTimeout = setTimeout(() => {
            clearResult();
        }, 4500);
    }
}

function clearResult() {
    downloadResult.classList.add('hidden');
    downloadResult.textContent = '';
    downloadResult.classList.remove('error', 'success');
    if (toastTimeout) {
        clearTimeout(toastTimeout);
        toastTimeout = null;
    }
}

async function pollProgress(taskId) {
    let finished = false;
    while (!finished) {
        const response = await fetch(`/api/progress/${taskId}/`);
        const data = await response.json();
        if (response.ok) {
            setProgress(data.percent, data.message);
            finished = data.finished;
            if (finished) {
                if (data.success) {
                    setResult('Download finalizado com sucesso!', false);
                    playSuccessSound();
                    urlInput.value = '';
                    setTimeout(() => {
                        window.location.reload();
                    }, 1000);
                } else {
                    setResult(`Erro: ${data.message}`, true);
                }
            }
        } else {
            setResult(`Erro ao consultar progresso: ${data.error || response.statusText}`, true);
            finished = true;
        }
        if (!finished) {
            await new Promise(resolve => setTimeout(resolve, 1000));
        }
    }
}

themeToggle.addEventListener('click', () => {
    const isDark = document.body.classList.toggle('dark-mode');
    setTheme(isDark);
});

const savedTheme = localStorage.getItem('downloadTheme');
setTheme(savedTheme === 'dark');

if (downloadForm) {
    downloadForm.addEventListener('submit', async event => {
        event.preventDefault();
        clearResult();

        const url = urlInput.value.trim();
        if (!url) {
            setResult('Por favor, informe uma URL do YouTube.', true);
            return;
        }

        const csrfToken = getCookie('csrftoken');
        const formData = new URLSearchParams();
        formData.append('url', url);

        downloadForm.querySelector('button[type="submit"]').disabled = true;
        setProgress(0, 'Enviando pedido de download...');

        const response = await fetch('/api/download/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'X-CSRFToken': csrfToken,
            },
            body: formData,
        });

        if (!response.ok) {
            const data = await response.json();
            setResult(`Erro ao iniciar o download: ${data.error || response.statusText}`, true);
            downloadForm.querySelector('button[type="submit"]').disabled = false;
            return;
        }

        const data = await response.json();
        pollProgress(data.task_id).finally(() => {
            downloadForm.querySelector('button[type="submit"]').disabled = false;
        });
    });
}
