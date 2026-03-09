# CodeSaathi Documentation Translator - Chrome Extension

A Chrome extension that translates technical documentation into Indian languages while preserving code blocks and formatting.

> **Status: ✅ Fully Operational** — The backend `/translate-docs` endpoint is implemented and deployed (see `lambda/handler_translate_docs.py`). The extension is ready to configure and use.

## Features

- **Real-time Translation**: Translate documentation pages into 12 Indian languages
- **Code Preservation**: All code blocks remain unchanged during translation
- **Smart Caching**: Translations are cached for 24 hours for faster access
- **Toggle View**: Easily switch between original and translated content
- **Auto-translate**: Optional automatic translation on page load
- **Supported Sites**: MDN, W3Schools, React Docs, Python Docs, Java Docs, Stack Overflow, and more

## Supported Languages

- Hindi (हिंदी)
- Tamil (தமிழ்)
- Telugu (తెలుగు)
- Bengali (বাংলা)
- Marathi (मराठी)
- Gujarati (ગુજરાતી)
- Kannada (ಕನ್ನಡ)
- Malayalam (മലയാളം)
- Punjabi (ਪੰਜਾਬੀ)
- Odia (ଓଡ଼ିଆ)
- Assamese (অসমীয়া)
- Urdu (اردو)

## Installation

### For Development

1. Clone the repository and navigate to the `chrome-extension` directory
2. Open Chrome and go to `chrome://extensions/`
3. Enable "Developer mode" in the top right
4. Click "Load unpacked" and select the `chrome-extension` directory
5. The extension icon should appear in your toolbar

### For Production

The extension will be available on the Chrome Web Store after review.

## Configuration

1. Click the extension icon in your toolbar
2. Click "Settings" to configure:
   - API Key (required for translation)
   - User ID (optional, for personalized features)
   - Default target language
   - Auto-translate preference

## Usage

### Method 1: Using the Floating Button

1. Navigate to any supported documentation site
2. A floating "Translate" button will appear in the bottom-right corner
3. Click the button to translate the page
4. Click again to toggle back to the original content

### Method 2: Using the Extension Popup

1. Click the extension icon in your toolbar
2. Select your target language from the dropdown
3. Click "Translate Page"
4. Use "Show Original" to toggle back

## How It Works

1. **Content Extraction**: The extension identifies text content on documentation pages
2. **Code Protection**: Code blocks are identified and protected from translation
3. **Cache Check**: Checks if translation is already cached (24-hour TTL)
4. **API Call**: If not cached, sends content to CodeSaathi API for translation
5. **Application**: Translated content is applied to the page, preserving all code blocks
6. **Caching**: Translation is cached locally for future visits

## Architecture

```
┌─────────────────┐
│  Content Script │  ← Runs on documentation pages
│  (content.js)   │    Extracts and applies translations
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Background      │  ← Service worker
│ Service Worker  │    Handles API calls and caching
│ (background.js) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  CodeSaathi API │  ← Translation service
│  (AWS Lambda)   │    Bedrock + Amazon Translate
└─────────────────┘
```

## Files Structure

```
chrome-extension/
├── manifest.json          # Extension configuration (Manifest V3)
├── background.js          # Background service worker
├── content.js            # Content script for page manipulation
├── content.css           # Styles for injected UI elements
├── popup.html            # Extension popup UI
├── popup.css             # Popup styles
├── popup.js              # Popup logic
├── icons/                # Extension icons
│   ├── icon16.png
│   ├── icon48.png
│   └── icon128.png
└── README.md             # This file
```

## API Integration

The extension communicates with the CodeSaathi API Gateway:

**Endpoint**: `POST /translate-docs`

**Request**:
```json
{
  "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript",
  "content_sections": ["text1", "text2", ...],
  "target_language": "hi",
  "user_id": "user123"
}
```

**Response**:
```json
{
  "translated_sections": [
    {
      "section_id": "0",
      "original_text": "JavaScript is a programming language",
      "translated_text": "JavaScript एक प्रोग्रामिंग भाषा है",
      "translation_method": "bedrock"
    }
  ],
  "cache_hit": false,
  "translation_time_ms": 1234
}
```

## Caching Strategy

- **Local Storage**: Chrome's `chrome.storage.local` API
- **Cache Key Format**: `translation_{url}_{language}`
- **TTL**: 24 hours
- **Cleanup**: Automatic cleanup of expired entries every hour
- **Size Management**: Chrome's storage quota is managed automatically

## Privacy & Security

- **No Data Collection**: The extension does not collect or store personal data
- **Secure Communication**: All API calls use HTTPS
- **Local Caching**: Translations are cached locally on your device
- **API Key**: Your API key is stored securely in Chrome's sync storage
- **Permissions**: Only requests permissions necessary for functionality

## Permissions Explained

- `storage`: Store settings and cached translations
- `activeTab`: Access current tab for translation
- `scripting`: Inject content script for page manipulation
- `host_permissions`: Access specific documentation sites for translation

## Troubleshooting

### Extension Not Working

1. Check if you're on a supported documentation site
2. Verify your API key is configured in settings
3. Check browser console for errors (F12 → Console)
4. Try reloading the page

### Translation Failed

1. Check your internet connection
2. Verify API key is valid
3. Check if the API service is running
4. Try clearing the cache and translating again

### Code Blocks Modified

This should never happen. If you notice code blocks being modified:
1. Report the issue with the page URL
2. Include the specific code block that was modified
3. This is a critical bug that needs immediate attention

## Development

### Prerequisites

- Chrome browser (version 88 or higher)
- CodeSaathi API access (API key)
- Basic knowledge of JavaScript and Chrome Extension APIs

### Testing

1. Load the extension in developer mode
2. Navigate to a test documentation page
3. Open Chrome DevTools (F12)
4. Check Console for logs and errors
5. Test translation functionality
6. Verify code blocks are preserved

### Building for Production

1. Update version in `manifest.json`
2. Replace placeholder icons with production icons
3. Update API_BASE_URL in `background.js`
4. Test thoroughly on all supported sites
5. Create a ZIP file of the extension directory
6. Submit to Chrome Web Store

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

Copyright © 2026 CodeSaathi. All rights reserved.

## Support

For issues, questions, or feedback:
- Email: support@codesaathi.com
- GitHub Issues: [repository URL]
- Documentation: https://codesaathi.com/docs/extension

## Roadmap

- [x] Backend `/translate-docs` endpoint implemented
- [ ] Support for more documentation sites
- [ ] Offline translation for common pages
- [ ] Translation quality feedback mechanism
- [ ] Custom terminology support
- [ ] Firefox and Edge versions
- [ ] Mobile browser support
