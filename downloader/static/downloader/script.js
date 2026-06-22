const themeToggle = document.getElementById('theme-toggle');
const urlInput = document.getElementById('url');
const downloadForm = document.getElementById('download-form');
const progressContainer = document.getElementById('progress-container');
const progressStatus = document.getElementById('progress-status');
const progressFill = document.getElementById('progress-fill');
const downloadResult = document.getElementById('download-result');

// Modal elements
const settingsBtn = document.getElementById('settings-btn');
const directoryModal = document.getElementById('directory-modal');
const directoryTextInput = document.getElementById('directory-text-input');
const pathValidateBtn = document.getElementById('path-validate-btn');
const pathValidationMsg = document.getElementById('path-validation-msg');
const currentDirectoryDisplay = document.getElementById('current-directory');
const modalCancel = document.getElementById('modal-cancel');
const modalSave = document.getElementById('modal-save');
const pathSuggestions = document.getElementById('path-suggestions');
const formatSelect = document.getElementById('format-select');

let validatedDirectory = null;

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
    console.log(message);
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
                    setResult(data.message || 'Download finalizado com sucesso!', false);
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

// Modal functions
async function openDirectoryModal() {
    directoryModal.classList.add('active');
    validatedDirectory = null;
    modalSave.disabled = true;
    directoryTextInput.value = '';
    resetValidationMsg();

    try {
        const response = await fetch('/api/directory/');
        const data = await response.json();
        currentDirectoryDisplay.innerHTML = `<i class="bi bi-folder-check"></i> ${data.directory}`;
    } catch {
        currentDirectoryDisplay.innerHTML = `<i class="bi bi-exclamation-triangle"></i> Erro ao carregar`;
    }
}

function closeDirectoryModal() {
    directoryModal.classList.remove('active');
    validatedDirectory = null;
    directoryTextInput.value = '';
    modalSave.disabled = true;
    resetValidationMsg();
}

function resetValidationMsg() {
    pathValidationMsg.className = 'path-validation-msg hidden';
    pathValidationMsg.textContent = '';
}

function setValidationMsg(message, type) {
    // type: 'success' | 'error' | 'loading'
    pathValidationMsg.className = `path-validation-msg ${type}`;
    pathValidationMsg.innerHTML = message;
}

async function validatePath(path) {
    if (!path.trim()) {
        resetValidationMsg();
        validatedDirectory = null;
        modalSave.disabled = true;
        return;
    }

    setValidationMsg('<i class="bi bi-hourglass-split"></i> Validando caminho...', 'loading');
    pathValidateBtn.disabled = true;

    const csrfToken = getCookie('csrftoken');
    const formData = new URLSearchParams();
    formData.append('directory', path.trim());
    formData.append('validate_only', '1');

    try {
        const response = await fetch('/api/directory/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'X-CSRFToken': csrfToken,
            },
            body: formData,
        });

        const data = await response.json();

        if (response.ok) {
            validatedDirectory = path.trim();
            modalSave.disabled = false;
            const exists = data.exists;
            if (exists) {
                setValidationMsg('<i class="bi bi-check-circle-fill"></i> Diretório válido e já existe.', 'success');
            } else {
                setValidationMsg('<i class="bi bi-folder-plus"></i> Caminho válido. A pasta será criada ao salvar.', 'success');
            }
        } else {
            validatedDirectory = null;
            modalSave.disabled = true;
            setValidationMsg(`<i class="bi bi-x-circle-fill"></i> ${data.error || 'Caminho inválido.'}`, 'error');
        }
    } catch (err) {
        validatedDirectory = null;
        modalSave.disabled = true;
        setValidationMsg(`<i class="bi bi-x-circle-fill"></i> Erro ao validar: ${err.message}`, 'error');
    } finally {
        pathValidateBtn.disabled = false;
    }
}

async function saveDirectory() {
    if (!validatedDirectory) {
        setValidationMsg('<i class="bi bi-exclamation-circle-fill"></i> Valide o caminho antes de salvar.', 'error');
        return;
    }

    const csrfToken = getCookie('csrftoken');
    const formData = new URLSearchParams();
    formData.append('directory', validatedDirectory);

    modalSave.disabled = true;
    modalSave.innerHTML = '<i class="bi bi-hourglass-split"></i> Salvando...';

    try {
        const response = await fetch('/api/directory/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'X-CSRFToken': csrfToken,
            },
            body: formData,
        });

        const data = await response.json();

        if (response.ok) {
            setResult('Diretório salvo com sucesso!', false);
            closeDirectoryModal();
        } else {
            setValidationMsg(`<i class="bi bi-x-circle-fill"></i> ${data.error || 'Erro ao salvar.'}`, 'error');
            modalSave.disabled = false;
        }
    } catch (err) {
        setValidationMsg(`<i class="bi bi-x-circle-fill"></i> Erro: ${err.message}`, 'error');
        modalSave.disabled = false;
    } finally {
        modalSave.innerHTML = '<i class="bi bi-floppy-fill"></i> Salvar';
    }
}

// Debounce helper
function debounce(fn, delay) {
    let timer;
    return (...args) => {
        clearTimeout(timer);
        timer = setTimeout(() => fn(...args), delay);
    };
}

const debouncedValidate = debounce((val) => validatePath(val), 600);

// Modal event listeners
settingsBtn.addEventListener('click', openDirectoryModal);
modalCancel.addEventListener('click', closeDirectoryModal);
modalSave.addEventListener('click', saveDirectory);
pathValidateBtn.addEventListener('click', () => validatePath(directoryTextInput.value));

directoryTextInput.addEventListener('input', (e) => {
    // Reset validated state on new input
    validatedDirectory = null;
    modalSave.disabled = true;
    debouncedValidate(e.target.value);
});

directoryTextInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
        e.preventDefault();
        validatePath(directoryTextInput.value);
    }
});

// Quick suggestion chips
pathSuggestions.addEventListener('click', (e) => {
    const chip = e.target.closest('.path-chip');
    if (!chip) return;
    const path = chip.dataset.path;
    directoryTextInput.value = path;
    // Highlight selected chip
    pathSuggestions.querySelectorAll('.path-chip').forEach(c => c.classList.remove('active'));
    chip.classList.add('active');
    validatedDirectory = null;
    modalSave.disabled = true;
    validatePath(path);
});

// Close modal when clicking outside
directoryModal.addEventListener('click', (event) => {
    if (event.target === directoryModal) {
        closeDirectoryModal();
    }
});

themeToggle.addEventListener('click', () => {
    const isDark = document.body.classList.toggle('dark-mode');
    setTheme(isDark);
});

const savedTheme = localStorage.getItem('downloadTheme');
setTheme(savedTheme === 'dark');

const savedFormat = localStorage.getItem('downloadFormat');
if (savedFormat && formatSelect) {
    formatSelect.value = savedFormat;
}

if (formatSelect) {
    formatSelect.addEventListener('change', () => {
        localStorage.setItem('downloadFormat', formatSelect.value);
    });
}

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
        if (formatSelect) {
            formData.append('format', formatSelect.value);
        }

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