"""
Amazon Translate client wrapper with code block preservation.

This module provides a client for Amazon Translate with special handling for
code blocks and technical terms to ensure they remain unchanged during translation.
"""

import re
import logging
from typing import Dict, List, Tuple, Optional

import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)


class TranslateClientError(Exception):
    """Base exception for Translate client errors."""
    pass


class TranslateClient:
    """
    Amazon Translate client wrapper with code block preservation.
    
    This client translates text while preserving code blocks and technical terms.
    Supports 6 Indian languages: Hindi, Tamil, Telugu, Bengali, Marathi, Gujarati.
    """
    
    # Supported language codes
    SUPPORTED_LANGUAGES = {
        'hi': 'Hindi',
        'ta': 'Tamil',
        'te': 'Telugu',
        'bn': 'Bengali',
        'mr': 'Marathi',
        'gu': 'Gujarati',
        'en': 'English'
    }
    
    # Code block patterns to protect
    CODE_BLOCK_PATTERNS = [
        # Markdown code blocks with language
        (r'```[\w]*\n(.*?)\n```', 'CODEBLOCK'),
        # Inline code
        (r'`([^`]+)`', 'INLINECODE'),
        # Python/JavaScript function definitions
        (r'\b(def|function|class|const|let|var)\s+\w+\s*\([^)]*\)\s*[:{]', 'FUNCDEF'),
        # Common code patterns
        (r'\b[\w_]+\([^)]*\)', 'FUNCCALL'),
    ]
    
    # Technical terms to preserve (common programming terms)
    TECHNICAL_TERMS = [
        'array', 'list', 'dict', 'dictionary', 'tuple', 'set',
        'function', 'method', 'class', 'object', 'variable',
        'loop', 'if', 'else', 'for', 'while', 'return',
        'import', 'export', 'module', 'package',
        'API', 'HTTP', 'JSON', 'XML', 'SQL',
        'database', 'query', 'index', 'key', 'value',
        'string', 'integer', 'float', 'boolean', 'null',
        'async', 'await', 'promise', 'callback',
        'error', 'exception', 'try', 'catch', 'finally'
    ]
    
    def __init__(self, region_name: str = "ap-south-1"):  # Changed from us-east-1 to ap-south-1 for VPC endpoint compatibility
        """
        Initialize Translate client.
        
        Args:
            region_name: AWS region for Translate service
        """
        self.region_name = region_name
        self.translate_client = boto3.client(
            service_name='translate',
            region_name=region_name
        )
        
        logger.info(f"Initialized TranslateClient in region {region_name}")
    
    def _extract_code_blocks(self, text: str) -> Tuple[str, List[Tuple[str, str]]]:
        """
        Extract code blocks from text and replace with placeholders.
        
        Args:
            text: Input text containing code blocks
            
        Returns:
            Tuple of (text_with_placeholders, list of (placeholder, original_code))
        """
        protected_blocks = []
        modified_text = text
        
        for pattern, prefix in self.CODE_BLOCK_PATTERNS:
            matches = list(re.finditer(pattern, modified_text, re.DOTALL))
            
            for i, match in enumerate(matches):
                placeholder = f"__{prefix}_{len(protected_blocks)}__"
                protected_blocks.append((placeholder, match.group(0)))
                modified_text = modified_text.replace(match.group(0), placeholder, 1)
        
        logger.debug(f"Extracted {len(protected_blocks)} code blocks")
        return modified_text, protected_blocks
    
    def _restore_code_blocks(
        self,
        text: str,
        protected_blocks: List[Tuple[str, str]]
    ) -> str:
        """
        Restore code blocks from placeholders.
        
        Args:
            text: Text with placeholders
            protected_blocks: List of (placeholder, original_code) tuples
            
        Returns:
            Text with code blocks restored
        """
        restored_text = text
        
        for placeholder, original_code in protected_blocks:
            restored_text = restored_text.replace(placeholder, original_code)
        
        logger.debug(f"Restored {len(protected_blocks)} code blocks")
        return restored_text
    
    def _protect_technical_terms(self, text: str) -> Tuple[str, Dict[str, str]]:
        """
        Protect technical terms by wrapping them in markers.
        
        Args:
            text: Input text
            
        Returns:
            Tuple of (protected_text, term_mapping)
        """
        term_mapping = {}
        protected_text = text
        
        for term in self.TECHNICAL_TERMS:
            # Case-insensitive matching for whole words
            pattern = r'\b' + re.escape(term) + r'\b'
            matches = re.finditer(pattern, protected_text, re.IGNORECASE)
            
            for match in matches:
                original = match.group(0)
                placeholder = f"__TECH_{len(term_mapping)}__"
                term_mapping[placeholder] = original
                protected_text = protected_text.replace(original, placeholder, 1)
        
        return protected_text, term_mapping
    
    def _restore_technical_terms(
        self,
        text: str,
        term_mapping: Dict[str, str]
    ) -> str:
        """
        Restore technical terms from placeholders.
        
        Args:
            text: Text with placeholders
            term_mapping: Mapping of placeholders to original terms
            
        Returns:
            Text with technical terms restored
        """
        restored_text = text
        
        for placeholder, original_term in term_mapping.items():
            restored_text = restored_text.replace(placeholder, original_term)
        
        return restored_text
    
    def translate(
        self,
        text: str,
        target_language: str,
        source_language: str = "en"
    ) -> str:
        """
        Translate text while preserving code blocks and technical terms.
        
        Args:
            text: Text to translate
            target_language: Target language code (hi, ta, te, bn, mr, gu)
            source_language: Source language code (default: en)
            
        Returns:
            Translated text with code blocks and technical terms preserved
            
        Raises:
            TranslateClientError: If translation fails or language unsupported
        """
        # Validate language codes
        if target_language not in self.SUPPORTED_LANGUAGES:
            raise TranslateClientError(
                f"Unsupported target language: {target_language}. "
                f"Supported: {', '.join(self.SUPPORTED_LANGUAGES.keys())}"
            )
        
        if source_language not in self.SUPPORTED_LANGUAGES:
            raise TranslateClientError(
                f"Unsupported source language: {source_language}"
            )
        
        # If source and target are the same, return original
        if source_language == target_language:
            logger.debug("Source and target languages are the same, skipping translation")
            return text
        
        # If text is empty, return as-is
        if not text or not text.strip():
            return text
        
        try:
            # Step 1: Extract and protect code blocks
            text_without_code, code_blocks = self._extract_code_blocks(text)
            
            # Step 2: Protect technical terms
            text_protected, term_mapping = self._protect_technical_terms(text_without_code)
            
            # Step 3: Translate
            logger.debug(
                f"Translating from {source_language} to {target_language} "
                f"({len(text_protected)} chars)"
            )
            
            response = self.translate_client.translate_text(
                Text=text_protected,
                SourceLanguageCode=source_language,
                TargetLanguageCode=target_language
            )
            
            translated_text = response['TranslatedText']
            
            # Step 4: Restore technical terms
            text_with_terms = self._restore_technical_terms(translated_text, term_mapping)
            
            # Step 5: Restore code blocks
            final_text = self._restore_code_blocks(text_with_terms, code_blocks)
            
            logger.info(
                f"Translation completed: {source_language} -> {target_language}"
            )
            
            return final_text
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            logger.error(f"Translation failed: {error_code} - {error_message}")
            raise TranslateClientError(
                f"Translation failed: {error_code} - {error_message}"
            )
        except Exception as e:
            logger.error(f"Unexpected translation error: {e}")
            raise TranslateClientError(f"Unexpected error: {str(e)}")
    
    def translate_batch(
        self,
        texts: List[str],
        target_language: str,
        source_language: str = "en"
    ) -> List[str]:
        """
        Translate multiple texts in batch.
        
        Args:
            texts: List of texts to translate
            target_language: Target language code
            source_language: Source language code (default: en)
            
        Returns:
            List of translated texts
            
        Raises:
            TranslateClientError: If translation fails
        """
        translated_texts = []
        
        for i, text in enumerate(texts):
            try:
                translated = self.translate(text, target_language, source_language)
                translated_texts.append(translated)
                logger.debug(f"Translated batch item {i + 1}/{len(texts)}")
            except TranslateClientError as e:
                logger.error(f"Failed to translate batch item {i + 1}: {e}")
                # Return original text on failure
                translated_texts.append(text)
        
        return translated_texts
    
    def is_language_supported(self, language_code: str) -> bool:
        """
        Check if a language code is supported.
        
        Args:
            language_code: Language code to check
            
        Returns:
            True if supported, False otherwise
        """
        return language_code in self.SUPPORTED_LANGUAGES
    
    def get_supported_languages(self) -> Dict[str, str]:
        """
        Get dictionary of supported language codes and names.
        
        Returns:
            Dictionary mapping language codes to language names
        """
        return self.SUPPORTED_LANGUAGES.copy()
