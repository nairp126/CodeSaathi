// Popup script for CodeSaathi Documentation Translator

document.addEventListener('DOMContentLoaded', async () => {
  // Load settings
  await loadSettings();
  
  // Set up event listeners
  setupEventListeners();
  
  // Check current page translation status
  await checkTranslationStatus();
});

// Load settings from storage
async function loadSettings() {
  try {
    const settings = await chrome.storage.sync.get([
      'apiKey',
      'targetLanguage',
      'autoTranslate',
      'preserveCodeBlocks'
    ]);
    
    // Check if API key is configured
    if (!settings.apiKey) {
      updateStatus('API key not set', 'error');
      document.getElementById('translate-btn').disabled = true;
      
      // Show a message to configure API key
      const infoSection = document.querySelector('.info-section');
      const warningDiv = document.createElement('div');
      warningDiv.style.cssText = 'background: #fff3cd; border: 1px solid #ffc107; padding: 10px; border-radius: 4px; margin-top: 10px;';
      warningDiv.innerHTML = '<strong>⚠️ Setup Required:</strong><br>Please configure your API key in <a href="#" id="setup-link" style="color: #0066cc;">Settings</a>';
      infoSection.appendChild(warningDiv);
      
      document.getElementById('setup-link').addEventListener('click', (e) => {
        e.preventDefault();
        chrome.runtime.openOptionsPage();
      });
      
      return;
    }
    
    // Set language selector
    const languageSelect = document.getElementById('language-select');
    if (settings.targetLanguage) {
      languageSelect.value = settings.targetLanguage;
    }
    
    // Set checkboxes
    const autoTranslateCheckbox = document.getElementById('auto-translate');
    autoTranslateCheckbox.checked = settings.autoTranslate || false;
    
    const preserveCodeCheckbox = document.getElementById('preserve-code');
    preserveCodeCheckbox.checked = settings.preserveCodeBlocks !== false; // Default true
  } catch (error) {
    console.error('Error loading settings:', error);
  }
}

// Set up event listeners
function setupEventListeners() {
  // Translate button
  const translateBtn = document.getElementById('translate-btn');
  translateBtn.addEventListener('click', handleTranslate);
  
  // Toggle button
  const toggleBtn = document.getElementById('toggle-btn');
  toggleBtn.addEventListener('click', handleToggle);
  
  // Language selector
  const languageSelect = document.getElementById('language-select');
  languageSelect.addEventListener('change', async (e) => {
    await chrome.storage.sync.set({ targetLanguage: e.target.value });
  });
  
  // Auto-translate checkbox
  const autoTranslateCheckbox = document.getElementById('auto-translate');
  autoTranslateCheckbox.addEventListener('change', async (e) => {
    await chrome.storage.sync.set({ autoTranslate: e.target.checked });
  });
  
  // Settings button
  const settingsBtn = document.getElementById('settings-btn');
  settingsBtn.addEventListener('click', () => {
    chrome.runtime.openOptionsPage();
  });
  
  // Help button
  const helpBtn = document.getElementById('help-btn');
  helpBtn.addEventListener('click', () => {
    chrome.tabs.create({ 
      url: 'https://codesaathi.com/help/documentation-translator' 
    });
  });
}

// Check if current page is translated
async function checkTranslationStatus() {
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    
    if (!tab || !tab.id) {
      updateStatus('No active tab', 'error');
      return;
    }
    
    // Check if content script is loaded
    chrome.tabs.sendMessage(
      tab.id,
      { action: 'getTranslationStatus' },
      (response) => {
        if (chrome.runtime.lastError) {
          updateStatus('Not on supported site', 'error');
          document.getElementById('translate-btn').disabled = true;
          return;
        }
        
        if (response && response.success) {
          if (response.isTranslated) {
            updateStatus('Page translated', 'success');
            showToggleButton(true);
          } else {
            updateStatus('Ready to translate', 'ready');
            showToggleButton(false);
          }
        }
      }
    );
  } catch (error) {
    console.error('Error checking translation status:', error);
    updateStatus('Error', 'error');
  }
}

// Handle translate button click
async function handleTranslate() {
  try {
    updateStatus('Translating...', 'translating');
    document.getElementById('translate-btn').disabled = true;
    
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    
    if (!tab || !tab.id) {
      throw new Error('No active tab');
    }
    
    chrome.tabs.sendMessage(
      tab.id,
      { action: 'toggleTranslation' },
      (response) => {
        if (chrome.runtime.lastError) {
          updateStatus('Translation failed', 'error');
          document.getElementById('translate-btn').disabled = false;
          return;
        }
        
        if (response && response.success) {
          updateStatus('Page translated', 'success');
          showToggleButton(true);
        } else {
          updateStatus('Translation failed', 'error');
        }
        
        document.getElementById('translate-btn').disabled = false;
      }
    );
  } catch (error) {
    console.error('Translation error:', error);
    updateStatus('Translation failed', 'error');
    document.getElementById('translate-btn').disabled = false;
  }
}

// Handle toggle button click
async function handleToggle() {
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    
    if (!tab || !tab.id) {
      throw new Error('No active tab');
    }
    
    chrome.tabs.sendMessage(
      tab.id,
      { action: 'toggleTranslation' },
      (response) => {
        if (chrome.runtime.lastError) {
          console.error('Toggle error:', chrome.runtime.lastError);
          return;
        }
        
        // Check status again
        checkTranslationStatus();
      }
    );
  } catch (error) {
    console.error('Toggle error:', error);
  }
}

// Update status indicator
function updateStatus(text, type = 'ready') {
  const statusText = document.getElementById('status-text');
  const statusIndicator = document.getElementById('status-indicator');
  
  statusText.textContent = text;
  
  // Remove all status classes
  statusIndicator.classList.remove('translating', 'error', 'success');
  
  // Add appropriate class
  if (type === 'translating') {
    statusIndicator.classList.add('translating');
  } else if (type === 'error') {
    statusIndicator.classList.add('error');
  }
}

// Show/hide toggle button
function showToggleButton(show) {
  const translateBtn = document.getElementById('translate-btn');
  const toggleBtn = document.getElementById('toggle-btn');
  
  if (show) {
    translateBtn.style.display = 'none';
    toggleBtn.style.display = 'block';
  } else {
    translateBtn.style.display = 'flex';
    toggleBtn.style.display = 'none';
  }
}
