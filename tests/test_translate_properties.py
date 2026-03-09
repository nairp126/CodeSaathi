"""
Property-based tests for Translation client.

# Feature: codesaathi-platform
# Properties tested:
# - Property 1: Code Block Preservation During Translation
# - Property 16: Documentation Code Block Preservation
# - Property 3: Technical Term Preservation

Tests universal properties that should hold for all inputs using Hypothesis.
"""

import pytest
from hypothesis import given, strategies as st, settings, assume
from unittest.mock import Mock, patch
import re

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from translate_client import TranslateClient, TranslateClientError


# Strategies for generating test data
code_snippets = st.sampled_from([
    "def hello():\n    print('world')",
    "function test() { return 42; }",
    "class MyClass:\n    pass",
    "const x = [1, 2, 3];",
    "for i in range(10):\n    print(i)",
    "if (x > 0) { console.log(x); }",
    "import numpy as np",
    "SELECT * FROM users WHERE id = 1;",
])

inline_code = st.sampled_from([
    "`print('hello')`",
    "`function()`",
    "`variable_name`",
    "`array[0]`",
    "`x + y`",
])

markdown_code_blocks = st.sampled_from([
    "```python\ndef test():\n    pass\n```",
    "```javascript\nconst x = 10;\n```",
    "```java\npublic class Test {}\n```",
    "```sql\nSELECT * FROM table;\n```",
])

technical_terms = st.sampled_from([
    "array", "function", "variable", "loop", "class",
    "API", "HTTP", "JSON", "database", "query",
    "string", "integer", "boolean", "async", "error"
])

target_languages = st.sampled_from(['hi', 'ta', 'te', 'bn', 'mr', 'gu'])


class TestCodeBlockPreservationProperties:
    """
    Property-based tests for code block preservation during translation.
    
    **Property 1: Code Block Preservation During Translation**
    **Property 16: Documentation Code Block Preservation**
    **Validates: Requirements 1.6, 4.1**
    """
    
    @given(
        code=code_snippets,
        surrounding_text=st.text(min_size=10, max_size=100, alphabet=st.characters(blacklist_characters='`'))
    )
    @settings(max_examples=100)
    def test_code_blocks_unchanged_after_extraction_and_restoration(
        self, code, surrounding_text
    ):
        """
        Property 1: Code blocks remain unchanged after extraction and restoration.
        
        For any code snippet embedded in text, extracting and restoring
        should return the original code unchanged.
        """
        assume('`' not in surrounding_text)  # Avoid backticks in surrounding text
        
        client = TranslateClient()
        
        # Create text with code block
        text = f"{surrounding_text}\n```python\n{code}\n```\n{surrounding_text}"
        
        # Extract code blocks
        text_without_code, blocks = client._extract_code_blocks(text)
        
        # Restore code blocks
        restored = client._restore_code_blocks(text_without_code, blocks)
        
        # Code should be present and unchanged in restored text
        assert code in restored
        assert "```python" in restored
    
    @given(
        code=markdown_code_blocks,
        text_before=st.text(min_size=5, max_size=50, alphabet=st.characters(blacklist_characters='`')),
        text_after=st.text(min_size=5, max_size=50, alphabet=st.characters(blacklist_characters='`'))
    )
    @settings(max_examples=100)
    def test_markdown_code_blocks_preserved_in_full_text(
        self, code, text_before, text_after
    ):
        """
        Property 1: Markdown code blocks are preserved in full text.
        
        For any markdown code block with surrounding text,
        the code block should remain unchanged after processing.
        """
        assume('`' not in text_before and '`' not in text_after)
        
        client = TranslateClient()
        
        full_text = f"{text_before} {code} {text_after}"
        
        # Extract and restore
        text_without_code, blocks = client._extract_code_blocks(full_text)
        restored = client._restore_code_blocks(text_without_code, blocks)
        
        # Original code block should be in restored text
        assert code in restored
    
    @given(
        inline=inline_code,
        sentence=st.text(min_size=10, max_size=100, alphabet=st.characters(blacklist_characters='`'))
    )
    @settings(max_examples=100)
    def test_inline_code_preserved(self, inline, sentence):
        """
        Property 1: Inline code is preserved during extraction.
        
        For any inline code in text, it should be extracted and
        restored unchanged.
        """
        assume('`' not in sentence)
        
        client = TranslateClient()
        
        text = f"{sentence} {inline} {sentence}"
        
        # Extract and restore
        text_without_code, blocks = client._extract_code_blocks(text)
        restored = client._restore_code_blocks(text_without_code, blocks)
        
        # Inline code should be preserved
        assert inline in restored
    
    @given(
        code1=code_snippets,
        code2=code_snippets,
        text=st.text(min_size=10, max_size=50, alphabet=st.characters(blacklist_characters='`'))
    )
    @settings(max_examples=50)
    def test_multiple_code_blocks_all_preserved(self, code1, code2, text):
        """
        Property 1: Multiple code blocks are all preserved.
        
        For any text with multiple code blocks, all should be
        extracted and restored unchanged.
        """
        assume('`' not in text)
        
        client = TranslateClient()
        
        full_text = f"{text}\n```\n{code1}\n```\n{text}\n```\n{code2}\n```"
        
        # Extract and restore
        text_without_code, blocks = client._extract_code_blocks(full_text)
        restored = client._restore_code_blocks(text_without_code, blocks)
        
        # Both code blocks should be present
        assert code1 in restored
        assert code2 in restored
    
    @given(
        code=code_snippets,
        target_lang=target_languages
    )
    @settings(max_examples=50)
    @patch('translate_client.boto3.client')
    def test_code_preserved_through_full_translation(
        self, mock_boto_client, code, target_lang
    ):
        """
        Property 1: Code is preserved through full translation pipeline.
        
        For any code snippet and target language, the code should
        appear unchanged in the translated output.
        """
        # Mock translate response
        mock_translate = Mock()
        mock_translate.translate_text.return_value = {
            'TranslatedText': 'यह एक परीक्षण है __CODEBLOCK_0__'
        }
        mock_boto_client.return_value = mock_translate
        
        client = TranslateClient()
        
        text = f"This is a test ```python\n{code}\n``` with code"
        translated = client.translate(text, target_lang, "en")
        
        # Code should be in translated text
        assert code in translated
    
    @given(
        code=markdown_code_blocks,
        target_lang=target_languages
    )
    @settings(max_examples=50)
    @patch('translate_client.boto3.client')
    def test_documentation_code_blocks_identical_after_translation(
        self, mock_boto_client, code, target_lang
    ):
        """
        Property 16: Documentation code blocks are identical after translation.
        
        For any documentation page with code blocks, after translation
        all code blocks should be byte-for-byte identical to originals.
        """
        # Mock translate response - simulate translated text
        mock_translate = Mock()
        
        def mock_translate_text(**kwargs):
            # Return text with placeholders preserved
            return {'TranslatedText': kwargs['Text']}
        
        mock_translate.translate_text.side_effect = mock_translate_text
        mock_boto_client.return_value = mock_translate
        
        client = TranslateClient()
        
        # Simulate documentation with code
        doc_text = f"Here is an example:\n\n{code}\n\nThis shows the usage."
        
        translated = client.translate(doc_text, target_lang, "en")
        
        # Extract code from original and translated
        original_code_match = re.search(r'```[\w]*\n(.*?)\n```', doc_text, re.DOTALL)
        translated_code_match = re.search(r'```[\w]*\n(.*?)\n```', translated, re.DOTALL)
        
        if original_code_match and translated_code_match:
            # Code blocks should be identical
            assert original_code_match.group(0) == translated_code_match.group(0)


class TestTechnicalTermPreservationProperties:
    """
    Property-based tests for technical term preservation.
    
    **Property 3: Technical Term Preservation**
    **Validates: Requirements 1.2**
    """
    
    @given(
        term=technical_terms,
        sentence=st.text(min_size=10, max_size=100)
    )
    @settings(max_examples=100)
    def test_technical_terms_protected_and_restored(self, term, sentence):
        """
        Property 3: Technical terms are protected and restored unchanged.
        
        For any technical term in text, it should be protected during
        translation and restored in its original form.
        """
        client = TranslateClient()
        
        text = f"{sentence} {term} {sentence}"
        
        # Protect and restore
        protected, mapping = client._protect_technical_terms(text)
        restored = client._restore_technical_terms(protected, mapping)
        
        # Term should be in restored text (case-insensitive check)
        # Note: Some terms like "API" may be case-sensitive
        if term.isupper():
            # For all-caps terms, check exact match
            assert term in restored
        else:
            assert term in restored.lower()
    
    @given(
        term=technical_terms,
        target_lang=target_languages
    )
    @settings(max_examples=50)
    @patch('translate_client.boto3.client')
    def test_technical_terms_appear_in_english_after_translation(
        self, mock_boto_client, term, target_lang
    ):
        """
        Property 3: Technical terms appear in English even in translated text.
        
        For any explanation with technical terms, terms should appear
        in English even when surrounding text is translated.
        """
        # Mock translate response
        mock_translate = Mock()
        mock_translate.translate_text.return_value = {
            'TranslatedText': f'यह एक __TECH_0__ है'
        }
        mock_boto_client.return_value = mock_translate
        
        client = TranslateClient()
        
        text = f"This is a {term} example"
        translated = client.translate(text, target_lang, "en")
        
        # Technical term should be preserved (case-insensitive for most, exact for all-caps)
        if term.isupper():
            assert term in translated
        else:
            assert term in translated.lower()
    
    @given(
        terms=st.lists(technical_terms, min_size=2, max_size=5, unique=True),
        text=st.text(min_size=10, max_size=50)
    )
    @settings(max_examples=50)
    def test_multiple_technical_terms_all_preserved(self, terms, text):
        """
        Property 3: Multiple technical terms are all preserved.
        
        For any text with multiple technical terms, all should be
        protected and restored.
        """
        client = TranslateClient()
        
        # Create text with multiple terms
        full_text = text + " " + " ".join(terms)
        
        # Protect and restore
        protected, mapping = client._protect_technical_terms(full_text)
        restored = client._restore_technical_terms(protected, mapping)
        
        # All terms should be present (handle case sensitivity)
        restored_lower = restored.lower()
        for term in terms:
            if term.isupper():
                # For all-caps terms, check exact match
                assert term in restored
            else:
                assert term in restored_lower


class TestTranslationRoundTripProperties:
    """Property-based tests for translation round-trip behavior."""
    
    @given(
        text=st.text(min_size=1, max_size=100),
        target_lang=target_languages
    )
    @settings(max_examples=50)
    def test_same_language_returns_original(self, text, target_lang):
        """
        Property: Translating to same language returns original text.
        
        For any text and language, translating from language to itself
        should return the original text unchanged.
        """
        assume(len(text.strip()) > 0)
        
        client = TranslateClient()
        result = client.translate(text, target_lang, target_lang)
        
        assert result == text
    
    @given(text=st.text(max_size=0))
    @settings(max_examples=20)
    def test_empty_text_returns_empty(self, text):
        """
        Property: Empty text returns empty after translation.
        
        For any empty or whitespace-only text, translation should
        return it unchanged.
        """
        client = TranslateClient()
        result = client.translate(text, 'hi', 'en')
        
        assert result == text
    
    @given(
        code=code_snippets,
        target_lang=target_languages
    )
    @settings(max_examples=50)
    @patch('translate_client.boto3.client')
    def test_code_only_text_preserves_code(self, mock_boto_client, code, target_lang):
        """
        Property: Text containing only code preserves the code.
        
        For any text that is purely code, translation should preserve
        the code exactly.
        """
        # Mock translate response
        mock_translate = Mock()
        mock_translate.translate_text.return_value = {
            'TranslatedText': '__CODEBLOCK_0__'
        }
        mock_boto_client.return_value = mock_translate
        
        client = TranslateClient()
        
        text = f"```python\n{code}\n```"
        translated = client.translate(text, target_lang, "en")
        
        # Code should be preserved
        assert code in translated


class TestTranslationErrorHandlingProperties:
    """Property-based tests for translation error handling."""
    
    @given(invalid_lang=st.text(min_size=1, max_size=5))
    @settings(max_examples=50)
    def test_unsupported_language_raises_error(self, invalid_lang):
        """
        Property: Unsupported language codes raise TranslateClientError.
        
        For any invalid language code, attempting translation should
        raise an appropriate error.
        """
        assume(invalid_lang not in ['hi', 'ta', 'te', 'bn', 'mr', 'gu', 'en'])
        
        client = TranslateClient()
        
        with pytest.raises(TranslateClientError):
            client.translate("Test", invalid_lang, "en")
    
    @given(lang_code=st.text(min_size=1, max_size=5))
    @settings(max_examples=50)
    def test_is_language_supported_consistent(self, lang_code):
        """
        Property: is_language_supported is consistent with SUPPORTED_LANGUAGES.
        
        For any language code, is_language_supported should return True
        if and only if the code is in SUPPORTED_LANGUAGES.
        """
        client = TranslateClient()
        
        is_supported = client.is_language_supported(lang_code)
        in_supported_list = lang_code in client.SUPPORTED_LANGUAGES
        
        assert is_supported == in_supported_list


class TestBatchTranslationProperties:
    """Property-based tests for batch translation."""
    
    @given(
        texts=st.lists(st.text(min_size=1, max_size=50), min_size=1, max_size=10),
        target_lang=target_languages
    )
    @settings(max_examples=30)
    @patch('translate_client.boto3.client')
    def test_batch_translation_preserves_count(
        self, mock_boto_client, texts, target_lang
    ):
        """
        Property: Batch translation returns same number of texts.
        
        For any list of texts, batch translation should return
        a list of the same length.
        """
        # Mock translate response
        mock_translate = Mock()
        mock_translate.translate_text.return_value = {
            'TranslatedText': 'अनुवादित पाठ'
        }
        mock_boto_client.return_value = mock_translate
        
        client = TranslateClient()
        translated = client.translate_batch(texts, target_lang, "en")
        
        assert len(translated) == len(texts)
    
    @given(
        texts=st.lists(
            st.text(min_size=1, max_size=50),
            min_size=1,
            max_size=5
        ),
        code=code_snippets,
        target_lang=target_languages
    )
    @settings(max_examples=30)
    @patch('translate_client.boto3.client')
    def test_batch_translation_preserves_code_in_all_texts(
        self, mock_boto_client, texts, code, target_lang
    ):
        """
        Property: Batch translation preserves code in all texts.
        
        For any batch of texts containing code, all code blocks
        should be preserved in the translated batch.
        """
        # Mock translate response
        mock_translate = Mock()
        
        def mock_translate_text(**kwargs):
            return {'TranslatedText': kwargs['Text']}
        
        mock_translate.translate_text.side_effect = mock_translate_text
        mock_boto_client.return_value = mock_translate
        
        client = TranslateClient()
        
        # Add code to each text
        texts_with_code = [f"{text} ```\n{code}\n```" for text in texts]
        
        translated = client.translate_batch(texts_with_code, target_lang, "en")
        
        # Code should be in all translated texts
        for trans_text in translated:
            assert code in trans_text


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
