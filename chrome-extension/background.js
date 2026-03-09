// Background service worker for CodeSaathi Documentation Translator
console.log('CodeSaathi Extension: Service worker started');

// Configuration
const API_BASE_URL = 'https://oav1isj4cb.execute-api.ap-south-1.amazonaws.com/dev';

// Listen for messages from content scripts
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  console.log('Message received:', request.action);
  
  if (request.action === 'getSettings') {
    getExtensionSettings()
      .then(result => sendResponse(result))
      .catch(error => sendResponse({ success: false, error: error.message }));
    return true;
  }
  
  if (request.action === 'checkCache') {
    checkTranslationCache(request.data)
      .then(result => sendResponse(result))
      .catch(error => sendResponse({ success: false, error: error.message }));
    return true;
  }
  
  if (request.action === 'saveCache') {
    cacheTranslation(request.data.url, request.data.targetLanguage, request.data.translation)
      .then(() => sendResponse({ success: true }))
      .catch(error => sendResponse({ success: false, error: error.message }));
    return true;
  }
  
  if (request.action === 'translateContent') {
    translateContent(request.data)
      .then(result => sendResponse(result))
      .catch(error => sendResponse({ success: false, error: error.message }));
    return true;
  }
  
  return false;
});

// Check if translation is cached
async function checkTranslationCache(data) {
  const { url, targetLanguage } = data;
  const cacheKey = `translation_${url}_${targetLanguage}`;
  
  const cached = await chrome.storage.local.get(cacheKey);
  
  if (cached[cacheKey]) {
    const cacheData = cached[cacheKey];
    const now = Date.now();
    const cacheAge = now - cacheData.timestamp;
    const TTL = 24 * 60 * 60 * 1000; // 24 hours
    
    if (cacheAge < TTL) {
      return { 
        success: true, 
        cached: true, 
        data: cacheData.translation 
      };
    } else {
      // Cache expired
      await chrome.storage.local.remove(cacheKey);
    }
  }
  
  return { success: true, cached: false };
}

// Cache translation
async function cacheTranslation(url, targetLanguage, translation) {
  const cacheKey = `translation_${url}_${targetLanguage}`;
  const cacheData = {
    translation: translation,
    timestamp: Date.now()
  };
  
  await chrome.storage.local.set({ [cacheKey]: cacheData });
  console.log('Translation cached');
}

// Get extension settings
async function getExtensionSettings() {
  const settings = await chrome.storage.sync.get([
    'apiKey',
    'userId',
    'targetLanguage',
    'autoTranslate',
    'preserveCodeBlocks'
  ]);
  
  return { 
    success: true, 
    settings: {
      targetLanguage: 'hi',
      autoTranslate: false,
      preserveCodeBlocks: true,
      ...settings
    }
  };
}

// Translate content via API
async function translateContent(data) {
  const { url, sections, targetLanguage, apiKey, userId } = data;
  
  try {
    console.log('Making API request to translate content');
    
    const response = await fetch(`${API_BASE_URL}/translate-docs`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${apiKey}`
      },
      body: JSON.stringify({
        url: url,
        content_sections: sections,
        target_language: targetLanguage,
        user_id: userId || 'anonymous'
      })
    });
    
    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(`API error: ${response.status} - ${errorText}`);
    }
    
    const result = await response.json();
    console.log('Translation successful');
    
    return {
      success: true,
      data: result
    };
    
  } catch (error) {
    console.error('Translation API error:', error);
    return {
      success: false,
      error: error.message
    };
  }
}

// Installation handler
chrome.runtime.onInstalled.addListener((details) => {
  console.log('Extension installed/updated:', details.reason);
  
  if (details.reason === 'install') {
    // Set default settings
    chrome.storage.sync.set({
      targetLanguage: 'hi',
      autoTranslate: false,
      preserveCodeBlocks: true
    });
  }
});

// Cleanup expired cache
if (chrome.alarms) {
  chrome.alarms.create('cleanupCache', { periodInMinutes: 60 });

  chrome.alarms.onAlarm.addListener((alarm) => {
    if (alarm.name === 'cleanupCache') {
      cleanupExpiredCache();
    }
  });
} else {
  console.warn('Alarms API not available');
}

async function cleanupExpiredCache() {
  const allData = await chrome.storage.local.get(null);
  const now = Date.now();
  const TTL = 24 * 60 * 60 * 1000;
  const keysToRemove = [];
  
  for (const [key, value] of Object.entries(allData)) {
    if (key.startsWith('translation_') && value.timestamp) {
      if (now - value.timestamp >= TTL) {
        keysToRemove.push(key);
      }
    }
  }
  
  if (keysToRemove.length > 0) {
    await chrome.storage.local.remove(keysToRemove);
    console.log(`Cleaned up ${keysToRemove.length} expired entries`);
  }
}

console.log('CodeSaathi Extension: Service worker initialized');
