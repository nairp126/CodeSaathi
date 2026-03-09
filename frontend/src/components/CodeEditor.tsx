import { useState } from 'react';
import Editor from '@monaco-editor/react';
import type { ProgrammingLanguage } from '../types';
import './CodeEditor.css';

const PROGRAMMING_LANGUAGES = [
  { id: 'python' as ProgrammingLanguage, name: 'Python', monacoId: 'python' },
  { id: 'javascript' as ProgrammingLanguage, name: 'JavaScript', monacoId: 'javascript' },
  { id: 'java' as ProgrammingLanguage, name: 'Java', monacoId: 'java' },
  { id: 'cpp' as ProgrammingLanguage, name: 'C++', monacoId: 'cpp' },
  { id: 'c' as ProgrammingLanguage, name: 'C', monacoId: 'c' },
  { id: 'go' as ProgrammingLanguage, name: 'Go', monacoId: 'go' },
  { id: 'rust' as ProgrammingLanguage, name: 'Rust', monacoId: 'rust' },
];

interface CodeEditorProps {
  value: string;
  onChange: (value: string) => void;
  language?: ProgrammingLanguage;
  onLanguageChange?: (language: ProgrammingLanguage) => void;
  height?: string;
  readOnly?: boolean;
}

export default function CodeEditor({
  value,
  onChange,
  language = 'python',
  onLanguageChange,
  height = '400px',
  readOnly = false,
}: CodeEditorProps) {
  const [theme, setTheme] = useState<'light' | 'vs-dark'>('vs-dark');

  const handleEditorChange = (value: string | undefined) => {
    onChange(value || '');
  };

  const toggleTheme = () => {
    setTheme(theme === 'light' ? 'vs-dark' : 'light');
  };

  const handleLanguageChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const newLanguage = e.target.value as ProgrammingLanguage;
    if (onLanguageChange) {
      onLanguageChange(newLanguage);
    }
  };

  const selectedLanguage = PROGRAMMING_LANGUAGES.find(lang => lang.id === language);

  return (
    <div className="code-editor-container">
      <div className="code-editor-toolbar">
        <div className="toolbar-left">
          <label htmlFor="language-select" className="toolbar-label">
            Language:
          </label>
          <select
            id="language-select"
            value={language}
            onChange={handleLanguageChange}
            className="language-selector"
            disabled={!onLanguageChange}
          >
            {PROGRAMMING_LANGUAGES.map((lang) => (
              <option key={lang.id} value={lang.id}>
                {lang.name}
              </option>
            ))}
          </select>
        </div>

        <div className="toolbar-right">
          <button
            onClick={toggleTheme}
            className="theme-toggle-btn"
            aria-label={`Switch to ${theme === 'light' ? 'dark' : 'light'} theme`}
            title={`Switch to ${theme === 'light' ? 'dark' : 'light'} theme`}
          >
            {theme === 'light' ? (
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
            ) : (
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <circle cx="12" cy="12" r="5" strokeWidth="2"/>
                <line x1="12" y1="1" x2="12" y2="3" strokeWidth="2" strokeLinecap="round"/>
                <line x1="12" y1="21" x2="12" y2="23" strokeWidth="2" strokeLinecap="round"/>
                <line x1="4.22" y1="4.22" x2="5.64" y2="5.64" strokeWidth="2" strokeLinecap="round"/>
                <line x1="18.36" y1="18.36" x2="19.78" y2="19.78" strokeWidth="2" strokeLinecap="round"/>
                <line x1="1" y1="12" x2="3" y2="12" strokeWidth="2" strokeLinecap="round"/>
                <line x1="21" y1="12" x2="23" y2="12" strokeWidth="2" strokeLinecap="round"/>
                <line x1="4.22" y1="19.78" x2="5.64" y2="18.36" strokeWidth="2" strokeLinecap="round"/>
                <line x1="18.36" y1="5.64" x2="19.78" y2="4.22" strokeWidth="2" strokeLinecap="round"/>
              </svg>
            )}
          </button>
        </div>
      </div>

      <div className="code-editor-wrapper">
        <Editor
          height={height}
          language={selectedLanguage?.monacoId || 'python'}
          value={value}
          onChange={handleEditorChange}
          theme={theme}
          options={{
            minimap: { enabled: false },
            fontSize: 14,
            lineNumbers: 'on',
            roundedSelection: true,
            scrollBeyondLastLine: false,
            readOnly,
            automaticLayout: true,
            tabSize: 4,
            wordWrap: 'on',
          }}
        />
      </div>
    </div>
  );
}
