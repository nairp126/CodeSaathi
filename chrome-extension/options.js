// Options page script for CodeSaathi Extension

// Load saved settings when page opens
document.addEventListener('DOMContentLoaded', loadSettings);

// Save button click handler
document.getElementById('saveBtn').addEventListener('click', saveSettings);

// Reset button click handler
document.getElementById('resetBtn').addEventListener('click', resetSettings);

// Load settings from storage
async function loadSettings() {
    try {
        const settings = await chrome.storage.sync.get([
            'apiKey',
            'userId',
            'targetLanguage',
            'autoTranslate',
            'preserveCodeBlocks'
        ]);

        // Populate form fields
        document.getElementById('apiKey').value = settings.apiKey || '';
        document.getElementById('userId').value = settings.userId || '';
        document.getElementById('targetLanguage').value = settings.targetLanguage || 'hi';
        document.getElementById('autoTranslate').checked = settings.autoTranslate || false;
        document.getElementById('preserveCodeBlocks').checked = settings.preserveCodeBlocks !== false; // Default true

        console.log('Settings loaded successfully');
    } catch (error) {
        console.error('Error loading settings:', error);
        showStatus('Failed to load settings', 'error');
    }
}

// Save settings to storage
async function saveSettings() {
    try {
        const apiKey = document.getElementById('apiKey').value.trim();
        const userId = document.getElementById('userId').value.trim();
        const targetLanguage = document.getElementById('targetLanguage').value;
        const autoTranslate = document.getElementById('autoTranslate').checked;
        const preserveCodeBlocks = document.getElementById('preserveCodeBlocks').checked;

        // Validate API key
        if (!apiKey) {
            showStatus('Please enter an API key', 'error');
            document.getElementById('apiKey').focus();
            return;
        }

        // Save to storage
        await chrome.storage.sync.set({
            apiKey: apiKey,
            userId: userId,
            targetLanguage: targetLanguage,
            autoTranslate: autoTranslate,
            preserveCodeBlocks: preserveCodeBlocks
        });

        showStatus('Settings saved successfully! ✓', 'success');
        console.log('Settings saved:', { targetLanguage, autoTranslate, preserveCodeBlocks });

        // Notify content scripts that settings have changed
        notifyContentScripts();
    } catch (error) {
        console.error('Error saving settings:', error);
        showStatus('Failed to save settings: ' + error.message, 'error');
    }
}

// Reset to default settings
async function resetSettings() {
    if (!confirm('Are you sure you want to reset all settings to defaults?')) {
        return;
    }

    try {
        const defaultSettings = {
            apiKey: '',
            userId: '',
            targetLanguage: 'hi',
            autoTranslate: false,
            preserveCodeBlocks: true
        };

        await chrome.storage.sync.set(defaultSettings);

        // Reload form with defaults
        document.getElementById('apiKey').value = '';
        document.getElementById('userId').value = '';
        document.getElementById('targetLanguage').value = 'hi';
        document.getElementById('autoTranslate').checked = false;
        document.getElementById('preserveCodeBlocks').checked = true;

        showStatus('Settings reset to defaults', 'success');
        console.log('Settings reset to defaults');
    } catch (error) {
        console.error('Error resetting settings:', error);
        showStatus('Failed to reset settings', 'error');
    }
}

// Show status message
function showStatus(message, type) {
    const statusDiv = document.getElementById('statusMessage');
    statusDiv.textContent = message;
    statusDiv.className = `status-message ${type}`;
    statusDiv.style.display = 'block';

    // Auto-hide after 5 seconds
    setTimeout(() => {
        statusDiv.style.display = 'none';
    }, 5000);
}

// Notify content scripts about settings change
async function notifyContentScripts() {
    try {
        const tabs = await chrome.tabs.query({});
        
        for (const tab of tabs) {
            if (tab.id) {
                chrome.tabs.sendMessage(tab.id, {
                    action: 'settingsUpdated'
                }).catch(() => {
                    // Ignore errors for tabs that don't have content script
                });
            }
        }
    } catch (error) {
        console.error('Error notifying content scripts:', error);
    }
}

// Handle Enter key in input fields
document.querySelectorAll('input').forEach(input => {
    input.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            saveSettings();
        }
    });
});
