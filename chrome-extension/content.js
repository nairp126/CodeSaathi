// Content script for CodeSaathi Documentation Translator
// Runs on documentation pages to extract and translate content

let isTranslated = false;
let originalContent = null;
let translatedContent = null;
let toggleButton = null;

// Initialize when page loads
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initialize);
} else {
  initialize();
}

function initialize() {
  console.log('CodeSaathi Documentation Translator initialized');
  
  // Get settings and check if auto-translate is enabled
  chrome.runtime.sendMessage(
    { action: 'getSettings' },
    (response) => {
      if (response.success && response.settings.autoTranslate) {
        createToggleButton();
        // Auto-translate if enabled
        translatePage(response.settings.targetLanguage);
      } else {
        createToggleButton();
      }
    }
  );
}

// Create floating toggle button
function createToggleButton() {
  if (toggleButton) return; // Already created
  
  toggleButton = document.createElement('div');
  toggleButton.id = 'codesaathi-toggle';
  toggleButton.innerHTML = `
    <button id="codesaathi-translate-btn" title="Translate documentation">
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor">
        <path d="M5 8h14M5 8a2 2 0 110-4h14a2 2 0 110 4M5 8v10a2 2 0 002 2h10a2 2 0 002-2V8m-9 4h4"/>
      </svg>
      <span id="codesaathi-btn-text">Translate</span>
    </button>
    <div id="codesaathi-loading" style="display: none;">
      <div class="spinner"></div>
    </div>
  `;
  
  document.body.appendChild(toggleButton);
  
  const button = document.getElementById('codesaathi-translate-btn');
  button.addEventListener('click', handleToggleClick);
}

// Handle toggle button click
async function handleToggleClick() {
  if (isTranslated) {
    // Restore original content
    restoreOriginalContent();
  } else {
    // Get target language from settings
    chrome.runtime.sendMessage(
      { action: 'getSettings' },
      (response) => {
        if (response.success) {
          const targetLanguage = response.settings.targetLanguage || 'hi';
          translatePage(targetLanguage);
        }
      }
    );
  }
}

// Extract content sections from page
function extractContentSections() {
  const sections = [];
  
  // Find main content area (common selectors for documentation sites)
  const contentSelectors = [
    'main',
    'article',
    '.content',
    '.main-content',
    '#content',
    '.documentation',
    '.doc-content'
  ];
  
  let mainContent = null;
  for (const selector of contentSelectors) {
    mainContent = document.querySelector(selector);
    if (mainContent) break;
  }
  
  if (!mainContent) {
    mainContent = document.body;
  }
  
  // Extract text nodes, excluding code blocks
  const walker = document.createTreeWalker(
    mainContent,
    NodeFilter.SHOW_TEXT,
    {
      acceptNode: (node) => {
        // Skip if parent is a code element
        const parent = node.parentElement;
        if (!parent) return NodeFilter.FILTER_REJECT;
        
        const tagName = parent.tagName.toLowerCase();
        if (['code', 'pre', 'script', 'style'].includes(tagName)) {
          return NodeFilter.FILTER_REJECT;
        }
        
        // Skip empty or whitespace-only text
        const text = node.textContent.trim();
        if (text.length === 0) {
          return NodeFilter.FILTER_REJECT;
        }
        
        return NodeFilter.FILTER_ACCEPT;
      }
    }
  );
  
  const textNodes = [];
  let node;
  while (node = walker.nextNode()) {
    textNodes.push(node);
  }
  
  // Group text nodes into sections
  for (const textNode of textNodes) {
    const text = textNode.textContent.trim();
    if (text.length > 0) {
      sections.push({
        text: text,
        node: textNode,
        parent: textNode.parentElement
      });
    }
  }
  
  return sections;
}

// Translate page content
async function translatePage(targetLanguage) {
  try {
    showLoading(true);
    updateButtonText('Translating...');
    
    const currentUrl = window.location.href;
    
    // Check cache first
    const cacheResponse = await new Promise((resolve) => {
      chrome.runtime.sendMessage(
        {
          action: 'checkCache',
          data: { url: currentUrl, targetLanguage: targetLanguage }
        },
        resolve
      );
    });
    
    if (cacheResponse.success && cacheResponse.cached) {
      console.log('Using cached translation');
      applyTranslation(cacheResponse.data);
      showLoading(false);
      return;
    }
    
    // Extract content sections
    const sections = extractContentSections();
    
    if (sections.length === 0) {
      alert('No translatable content found on this page');
      showLoading(false);
      updateButtonText('Translate');
      return;
    }
    
    // Store original content
    originalContent = sections.map(s => ({
      node: s.node,
      text: s.text
    }));
    
    // Prepare sections for API
    const sectionsForApi = sections.map(s => s.text);
    
    // Get settings (API key)
    const settingsResponse = await new Promise((resolve) => {
      chrome.runtime.sendMessage({ action: 'getSettings' }, resolve);
    });
    
    if (!settingsResponse.success || !settingsResponse.settings.apiKey) {
      throw new Error('API key not configured. Please set it in extension settings.');
    }
    
    const apiKey = settingsResponse.settings.apiKey;
    const userId = settingsResponse.settings.userId || 'anonymous';
    
    // Make API call via background script (avoids CORS issues)
    const translationResponse = await new Promise((resolve) => {
      chrome.runtime.sendMessage(
        {
          action: 'translateContent',
          data: {
            url: currentUrl,
            sections: sectionsForApi,
            targetLanguage: targetLanguage,
            apiKey: apiKey,
            userId: userId
          }
        },
        resolve
      );
    });
    
    if (!translationResponse.success) {
      throw new Error(translationResponse.error || 'Translation failed');
    }
    
    const result = translationResponse.data;
    
    // Cache the translation
    await new Promise((resolve) => {
      chrome.runtime.sendMessage(
        {
          action: 'saveCache',
          data: {
            url: currentUrl,
            targetLanguage: targetLanguage,
            translation: result
          }
        },
        resolve
      );
    });
    
    applyTranslation(result);
    showLoading(false);
    
  } catch (error) {
    console.error('Translation error:', error);
    alert(`Translation failed: ${error.message}`);
    showLoading(false);
    updateButtonText('Translate');
  }
}

// Apply translated content to page
function applyTranslation(translationData) {
  if (!originalContent || !translationData.translated_sections) {
    console.error('Invalid translation data');
    return;
  }
  
  const translations = translationData.translated_sections;
  
  // Apply translations to text nodes
  for (let i = 0; i < originalContent.length && i < translations.length; i++) {
    const original = originalContent[i];
    const translated = translations[i];
    
    if (original.node && translated.translated_text) {
      original.node.textContent = translated.translated_text;
    }
  }
  
  isTranslated = true;
  translatedContent = translationData;
  updateButtonText('Show Original');
}

// Restore original content
function restoreOriginalContent() {
  if (!originalContent) return;
  
  for (const item of originalContent) {
    if (item.node) {
      item.node.textContent = item.text;
    }
  }
  
  isTranslated = false;
  updateButtonText('Translate');
}

// Show/hide loading indicator
function showLoading(show) {
  const loading = document.getElementById('codesaathi-loading');
  const button = document.getElementById('codesaathi-translate-btn');
  
  if (loading && button) {
    loading.style.display = show ? 'block' : 'none';
    button.style.display = show ? 'none' : 'flex';
  }
}

// Update button text
function updateButtonText(text) {
  const btnText = document.getElementById('codesaathi-btn-text');
  if (btnText) {
    btnText.textContent = text;
  }
}

// Listen for messages from popup
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'toggleTranslation') {
    handleToggleClick();
    sendResponse({ success: true });
  } else if (request.action === 'getTranslationStatus') {
    sendResponse({ 
      success: true, 
      isTranslated: isTranslated 
    });
  }
});
