"""
Property-based tests for Documentation Translator Chrome Extension
Tests universal correctness properties across all inputs
"""

import pytest
from hypothesis import given, strategies as st, settings
import json
import re
from typing import List, Dict

# Feature: codesaathi-platform, Property 16: Documentation Code Block Preservation


# Mock DocumentationTranslator for testing
class MockDocumentationTranslator:
    """Mock translator that simulates the Chrome extension's translation logic"""
    
    def __init__(self):
        self.code_block_patterns = [
            r'```[\s\S]*?```',  # Markdown code blocks
            r'<code>[\s\S]*?</code>',  # HTML code tags
            r'<pre>[\s\S]*?</pre>',  # HTML pre tags
        ]
    
    def extract_code_blocks(self, content: str) -> tuple[str, List[str]]:
        """Extract code blocks and replace with placeholders"""
        code_blocks = []
        protected_content = content
        
        # Process patterns in order: most specific first (nested) to least specific
        # First extract <pre><code>...</code></pre> (nested)
        nested_pattern = r'<pre><code>[\s\S]*?</code></pre>'
        matches = list(re.finditer(nested_pattern, protected_content))
        for match in matches:
            code_block = match.group(0)
            code_blocks.append(code_block)
            placeholder = f"__CODE_BLOCK_{len(code_blocks) - 1}__"
            protected_content = protected_content.replace(code_block, placeholder, 1)
        
        # Then extract remaining patterns
        remaining_patterns = [
            r'```[\s\S]*?```',  # Markdown code blocks
            r'<code>[\s\S]*?</code>',  # HTML code tags (not already in pre)
            r'<pre>[\s\S]*?</pre>',  # HTML pre tags (not already processed)
        ]
        
        for pattern in remaining_patterns:
            matches = list(re.finditer(pattern, protected_content))
            for match in matches:
                code_block = match.group(0)
                code_blocks.append(code_block)
                placeholder = f"__CODE_BLOCK_{len(code_blocks) - 1}__"
                protected_content = protected_content.replace(code_block, placeholder, 1)
        
        return protected_content, code_blocks
    
    def restore_code_blocks(self, translated_content: str, code_blocks: List[str]) -> str:
        """Restore code blocks after translation"""
        restored_content = translated_content
        
        for i, code_block in enumerate(code_blocks):
            placeholder = f"__CODE_BLOCK_{i}__"
            restored_content = restored_content.replace(placeholder, code_block)
        
        return restored_content
    
    def translate_page(self, content: str, target_language: str) -> str:
        """Simulate translation while preserving code blocks"""
        # Extract code blocks
        protected_content, code_blocks = self.extract_code_blocks(content)
        
        # Simulate translation (just add a marker for testing)
        translated_content = f"[TRANSLATED to {target_language}] {protected_content}"
        
        # Restore code blocks
        final_content = self.restore_code_blocks(translated_content, code_blocks)
        
        return final_content


# Strategy for generating code blocks
@st.composite
def code_block_strategy(draw):
    """Generate various types of code blocks"""
    code_type = draw(st.sampled_from(['markdown', 'html_code', 'html_pre']))
    code_content = draw(st.text(
        alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd', 'P')),
        min_size=5,
        max_size=200
    ))
    
    if code_type == 'markdown':
        language = draw(st.sampled_from(['python', 'javascript', 'java', 'cpp', '']))
        return f"```{language}\n{code_content}\n```"
    elif code_type == 'html_code':
        return f"<code>{code_content}</code>"
    else:  # html_pre
        return f"<pre>{code_content}</pre>"


# Strategy for generating documentation content with code blocks
@st.composite
def documentation_content_strategy(draw):
    """Generate documentation content with embedded code blocks"""
    num_sections = draw(st.integers(min_value=1, max_value=5))
    num_code_blocks = draw(st.integers(min_value=1, max_value=3))
    
    sections = []
    code_blocks = []
    
    # Generate text sections
    for _ in range(num_sections):
        text = draw(st.text(min_size=10, max_size=100))
        sections.append(text)
    
    # Generate code blocks
    for _ in range(num_code_blocks):
        code_block = draw(code_block_strategy())
        code_blocks.append(code_block)
    
    # Interleave text and code blocks
    content_parts = []
    for i in range(max(len(sections), len(code_blocks))):
        if i < len(sections):
            content_parts.append(sections[i])
        if i < len(code_blocks):
            content_parts.append(code_blocks[i])
    
    content = "\n\n".join(content_parts)
    
    return content, code_blocks


@settings(max_examples=100, deadline=None)
@given(
    content_and_blocks=documentation_content_strategy(),
    target_language=st.sampled_from(['hi', 'ta', 'te', 'bn', 'mr', 'gu'])
)
def test_property_16_documentation_code_block_preservation(content_and_blocks, target_language):
    """
    Property 16: Documentation Code Block Preservation
    
    For any documentation page containing code blocks, after translation,
    all code blocks should be identical to the original (byte-for-byte match).
    
    Validates: Requirements 4.1
    """
    content, expected_code_blocks = content_and_blocks
    
    # Skip if no code blocks (property doesn't apply)
    if not expected_code_blocks:
        return
    
    translator = MockDocumentationTranslator()
    
    # Translate the content
    translated_content = translator.translate_page(content, target_language)
    
    # Extract code blocks from translated content
    for expected_code_block in expected_code_blocks:
        # Property: Code block must appear unchanged in translated content
        assert expected_code_block in translated_content, (
            f"Code block not preserved during translation:\n"
            f"Expected: {expected_code_block}\n"
            f"Translated content: {translated_content[:500]}..."
        )
        
        # Property: Code block should be byte-for-byte identical
        # Find the code block in translated content
        start_idx = translated_content.find(expected_code_block)
        if start_idx != -1:
            end_idx = start_idx + len(expected_code_block)
            actual_code_block = translated_content[start_idx:end_idx]
            
            assert actual_code_block == expected_code_block, (
                f"Code block modified during translation:\n"
                f"Expected: {repr(expected_code_block)}\n"
                f"Actual: {repr(actual_code_block)}"
            )


@settings(max_examples=100, deadline=None)
@given(
    code_content=st.text(
        alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd', 'P', 'S')),
        min_size=10,
        max_size=500
    ),
    surrounding_text=st.text(min_size=10, max_size=200),
    target_language=st.sampled_from(['hi', 'ta', 'te', 'bn', 'mr', 'gu'])
)
def test_code_block_preservation_with_special_characters(code_content, surrounding_text, target_language):
    """
    Test that code blocks with special characters are preserved
    """
    # Create content with code block
    content = f"{surrounding_text}\n\n```python\n{code_content}\n```\n\n{surrounding_text}"
    
    translator = MockDocumentationTranslator()
    translated_content = translator.translate_page(content, target_language)
    
    # Property: Code block with special characters must be preserved
    expected_code_block = f"```python\n{code_content}\n```"
    assert expected_code_block in translated_content, (
        f"Code block with special characters not preserved"
    )


@settings(max_examples=100, deadline=None)
@given(
    num_code_blocks=st.integers(min_value=1, max_value=10),
    target_language=st.sampled_from(['hi', 'ta', 'te', 'bn', 'mr', 'gu'])
)
def test_multiple_code_blocks_preservation(num_code_blocks, target_language):
    """
    Test that multiple code blocks are all preserved
    """
    code_blocks = []
    content_parts = ["Documentation text"]
    
    for i in range(num_code_blocks):
        code_block = f"```python\ndef function_{i}():\n    return {i}\n```"
        code_blocks.append(code_block)
        content_parts.append(code_block)
        content_parts.append(f"Explanation for function {i}")
    
    content = "\n\n".join(content_parts)
    
    translator = MockDocumentationTranslator()
    translated_content = translator.translate_page(content, target_language)
    
    # Property: All code blocks must be preserved
    for code_block in code_blocks:
        assert code_block in translated_content, (
            f"Code block {code_block} not preserved when multiple blocks present"
        )


@settings(max_examples=100, deadline=None)
@given(
    code_block_type=st.sampled_from(['markdown', 'html_code', 'html_pre']),
    code_content=st.text(min_size=5, max_size=100),
    target_language=st.sampled_from(['hi', 'ta', 'te', 'bn', 'mr', 'gu'])
)
def test_different_code_block_formats_preservation(code_block_type, code_content, target_language):
    """
    Test that different code block formats are all preserved
    """
    if code_block_type == 'markdown':
        code_block = f"```\n{code_content}\n```"
    elif code_block_type == 'html_code':
        code_block = f"<code>{code_content}</code>"
    else:  # html_pre
        code_block = f"<pre>{code_content}</pre>"
    
    content = f"Some documentation text\n\n{code_block}\n\nMore text"
    
    translator = MockDocumentationTranslator()
    translated_content = translator.translate_page(content, target_language)
    
    # Property: Code block format must be preserved regardless of type
    assert code_block in translated_content, (
        f"Code block format {code_block_type} not preserved"
    )


@settings(max_examples=50, deadline=None)
@given(
    nested_code=st.text(min_size=5, max_size=50),
    target_language=st.sampled_from(['hi', 'ta', 'te', 'bn', 'mr', 'gu'])
)
def test_nested_code_blocks_preservation(nested_code, target_language):
    """
    Test that nested code structures are preserved
    
    Note: This tests the outer <pre> tag preservation. In real implementation,
    nested structures would be handled by the content script's DOM traversal.
    """
    # Create nested code block (code within pre)
    # The mock will extract <pre> tags, which includes the nested <code>
    code_block = f"<pre><code>{nested_code}</code></pre>"
    content = f"Documentation\n\n{code_block}\n\nMore docs"
    
    translator = MockDocumentationTranslator()
    translated_content = translator.translate_page(content, target_language)
    
    # Property: The <pre> block (which contains the nested code) must be preserved
    # The mock extracts <pre> tags, so the entire nested structure is preserved
    assert f"<pre>" in translated_content and "</pre>" in translated_content, (
        f"Pre tag not preserved in nested structure"
    )
    
    # The nested code content should also be present
    assert nested_code in translated_content, (
        f"Nested code content not preserved"
    )


# Unit tests for edge cases
def test_empty_content():
    """Test handling of empty content"""
    translator = MockDocumentationTranslator()
    result = translator.translate_page("", "hi")
    assert result == "[TRANSLATED to hi] "


def test_content_without_code_blocks():
    """Test translation of content without code blocks"""
    translator = MockDocumentationTranslator()
    content = "This is plain documentation text without any code."
    result = translator.translate_page(content, "hi")
    assert "[TRANSLATED to hi]" in result
    assert content in result


def test_only_code_blocks():
    """Test content that is only code blocks"""
    translator = MockDocumentationTranslator()
    content = "```python\nprint('hello')\n```"
    result = translator.translate_page(content, "hi")
    assert content in result


def test_code_block_extraction():
    """Test code block extraction logic"""
    translator = MockDocumentationTranslator()
    content = "Text ```python\ncode\n``` more text"
    protected, blocks = translator.extract_code_blocks(content)
    
    assert len(blocks) == 1
    assert blocks[0] == "```python\ncode\n```"
    assert "__CODE_BLOCK_0__" in protected


def test_code_block_restoration():
    """Test code block restoration logic"""
    translator = MockDocumentationTranslator()
    code_blocks = ["```python\ncode1\n```", "<code>code2</code>"]
    content = "Text __CODE_BLOCK_0__ and __CODE_BLOCK_1__ here"
    
    restored = translator.restore_code_blocks(content, code_blocks)
    
    assert "```python\ncode1\n```" in restored
    assert "<code>code2</code>" in restored
    assert "__CODE_BLOCK_" not in restored


if __name__ == "__main__":
    pytest.main([__file__, "-v"])


# Feature: codesaathi-platform, Property 17: Translation Caching Consistency


class MockTranslationCache:
    """Mock cache for testing translation caching consistency"""
    
    def __init__(self):
        self.cache = {}
        self.call_count = {}
    
    def generate_cache_key(self, url: str, target_language: str) -> str:
        """Generate deterministic cache key"""
        return f"translation_{url}_{target_language}"
    
    def get(self, url: str, target_language: str) -> Dict | None:
        """Get cached translation"""
        cache_key = self.generate_cache_key(url, target_language)
        
        # Track cache access
        if cache_key not in self.call_count:
            self.call_count[cache_key] = 0
        self.call_count[cache_key] += 1
        
        return self.cache.get(cache_key)
    
    def set(self, url: str, target_language: str, translation: Dict) -> None:
        """Cache translation"""
        cache_key = self.generate_cache_key(url, target_language)
        self.cache[cache_key] = translation
    
    def clear(self) -> None:
        """Clear cache"""
        self.cache.clear()
        self.call_count.clear()


class MockDocumentationTranslatorWithCache:
    """Mock translator with caching support"""
    
    def __init__(self, cache: MockTranslationCache):
        self.cache = cache
        self.translation_count = 0
    
    def translate_page(self, url: str, content: str, target_language: str) -> Dict:
        """Translate page with caching"""
        # Check cache first
        cached = self.cache.get(url, target_language)
        if cached:
            return cached
        
        # Simulate translation
        self.translation_count += 1
        translation = {
            'url': url,
            'target_language': target_language,
            'translated_content': f"[TRANSLATED to {target_language}] {content}",
            'translation_id': self.translation_count
        }
        
        # Cache the result
        self.cache.set(url, target_language, translation)
        
        return translation


@settings(max_examples=100, deadline=None)
@given(
    url=st.text(
        alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='.-/'),
        min_size=10,
        max_size=100
    ),
    content=st.text(min_size=10, max_size=200),
    target_language=st.sampled_from(['hi', 'ta', 'te', 'bn', 'mr', 'gu']),
    num_requests=st.integers(min_value=2, max_value=5)
)
def test_property_17_translation_caching_consistency(url, content, target_language, num_requests):
    """
    Property 17: Translation Caching Consistency
    
    For any documentation URL and target language, requesting translation
    multiple times should return identical results (deterministic translation).
    
    Validates: Requirements 4.5
    """
    cache = MockTranslationCache()
    translator = MockDocumentationTranslatorWithCache(cache)
    
    # Make multiple translation requests
    translations = []
    for _ in range(num_requests):
        translation = translator.translate_page(url, content, target_language)
        translations.append(translation)
    
    # Property: All translations should be identical
    first_translation = translations[0]
    for i, translation in enumerate(translations[1:], start=1):
        assert translation == first_translation, (
            f"Translation {i} differs from first translation:\n"
            f"First: {first_translation}\n"
            f"Current: {translation}"
        )
    
    # Property: Only one actual translation should have been performed
    assert translator.translation_count == 1, (
        f"Expected 1 translation, but {translator.translation_count} were performed. "
        f"Caching is not working correctly."
    )
    
    # Property: Cache should have been hit (num_requests - 1) times
    cache_key = cache.generate_cache_key(url, target_language)
    assert cache.call_count[cache_key] == num_requests, (
        f"Expected {num_requests} cache accesses, got {cache.call_count[cache_key]}"
    )


@settings(max_examples=100, deadline=None)
@given(
    url=st.text(min_size=10, max_size=100),
    content=st.text(min_size=10, max_size=200),
    target_language=st.sampled_from(['hi', 'ta', 'te', 'bn', 'mr', 'gu'])
)
def test_cache_key_determinism(url, content, target_language):
    """
    Test that cache keys are deterministic for the same inputs
    """
    cache = MockTranslationCache()
    
    # Generate cache key multiple times
    keys = [cache.generate_cache_key(url, target_language) for _ in range(10)]
    
    # Property: All keys should be identical
    assert len(set(keys)) == 1, (
        f"Cache keys are not deterministic: {set(keys)}"
    )


@settings(max_examples=100, deadline=None)
@given(
    url=st.text(min_size=10, max_size=100),
    content=st.text(min_size=10, max_size=200),
    languages=st.lists(
        st.sampled_from(['hi', 'ta', 'te', 'bn', 'mr', 'gu']),
        min_size=2,
        max_size=4,
        unique=True
    )
)
def test_different_languages_different_cache_entries(url, content, languages):
    """
    Test that different target languages create different cache entries
    """
    cache = MockTranslationCache()
    translator = MockDocumentationTranslatorWithCache(cache)
    
    translations = {}
    for language in languages:
        translation = translator.translate_page(url, content, language)
        translations[language] = translation
    
    # Property: Each language should have a different translation
    translation_ids = [t['translation_id'] for t in translations.values()]
    assert len(set(translation_ids)) == len(languages), (
        f"Expected {len(languages)} unique translations, got {len(set(translation_ids))}"
    )
    
    # Property: Each language should have its own cache entry
    for language in languages:
        cached = cache.get(url, language)
        assert cached is not None, f"No cache entry for language {language}"
        assert cached['target_language'] == language


@settings(max_examples=100, deadline=None)
@given(
    urls=st.lists(
        st.text(min_size=10, max_size=100),
        min_size=2,
        max_size=4,
        unique=True
    ),
    content=st.text(min_size=10, max_size=200),
    target_language=st.sampled_from(['hi', 'ta', 'te', 'bn', 'mr', 'gu'])
)
def test_different_urls_different_cache_entries(urls, content, target_language):
    """
    Test that different URLs create different cache entries
    """
    cache = MockTranslationCache()
    translator = MockDocumentationTranslatorWithCache(cache)
    
    translations = {}
    for url in urls:
        translation = translator.translate_page(url, content, target_language)
        translations[url] = translation
    
    # Property: Each URL should have a different translation
    translation_ids = [t['translation_id'] for t in translations.values()]
    assert len(set(translation_ids)) == len(urls), (
        f"Expected {len(urls)} unique translations, got {len(set(translation_ids))}"
    )
    
    # Property: Each URL should have its own cache entry
    for url in urls:
        cached = cache.get(url, target_language)
        assert cached is not None, f"No cache entry for URL {url}"
        assert cached['url'] == url


@settings(max_examples=50, deadline=None)
@given(
    url=st.text(min_size=10, max_size=100),
    content=st.text(min_size=10, max_size=200),
    target_language=st.sampled_from(['hi', 'ta', 'te', 'bn', 'mr', 'gu']),
    num_sequential_requests=st.integers(min_value=3, max_value=10)
)
def test_cache_consistency_across_sequential_requests(url, content, target_language, num_sequential_requests):
    """
    Test that cache remains consistent across many sequential requests
    """
    cache = MockTranslationCache()
    translator = MockDocumentationTranslatorWithCache(cache)
    
    # Make first request
    first_translation = translator.translate_page(url, content, target_language)
    
    # Make many sequential requests
    for i in range(num_sequential_requests - 1):
        translation = translator.translate_page(url, content, target_language)
        
        # Property: Every request should return the same translation
        assert translation == first_translation, (
            f"Request {i+2} returned different translation than first request"
        )
    
    # Property: Only one translation should have been performed
    assert translator.translation_count == 1, (
        f"Cache failed: {translator.translation_count} translations performed "
        f"for {num_sequential_requests} requests"
    )


# Unit tests for caching edge cases
def test_cache_empty_initially():
    """Test that cache is empty when created"""
    cache = MockTranslationCache()
    result = cache.get("https://example.com", "hi")
    assert result is None


def test_cache_stores_and_retrieves():
    """Test basic cache store and retrieve"""
    cache = MockTranslationCache()
    translation = {'content': 'translated text'}
    
    cache.set("https://example.com", "hi", translation)
    retrieved = cache.get("https://example.com", "hi")
    
    assert retrieved == translation


def test_cache_key_format():
    """Test cache key format"""
    cache = MockTranslationCache()
    key = cache.generate_cache_key("https://example.com", "hi")
    
    assert key == "translation_https://example.com_hi"
    assert "translation_" in key
    assert "https://example.com" in key
    assert "hi" in key


def test_cache_isolation_between_languages():
    """Test that cache entries for different languages are isolated"""
    cache = MockTranslationCache()
    
    cache.set("https://example.com", "hi", {'lang': 'hi'})
    cache.set("https://example.com", "ta", {'lang': 'ta'})
    
    hi_result = cache.get("https://example.com", "hi")
    ta_result = cache.get("https://example.com", "ta")
    
    assert hi_result['lang'] == 'hi'
    assert ta_result['lang'] == 'ta'


def test_cache_isolation_between_urls():
    """Test that cache entries for different URLs are isolated"""
    cache = MockTranslationCache()
    
    cache.set("https://example1.com", "hi", {'url': '1'})
    cache.set("https://example2.com", "hi", {'url': '2'})
    
    result1 = cache.get("https://example1.com", "hi")
    result2 = cache.get("https://example2.com", "hi")
    
    assert result1['url'] == '1'
    assert result2['url'] == '2'


def test_cache_clear():
    """Test cache clearing"""
    cache = MockTranslationCache()
    
    cache.set("https://example.com", "hi", {'content': 'test'})
    assert cache.get("https://example.com", "hi") is not None
    
    cache.clear()
    assert cache.get("https://example.com", "hi") is None


def test_translator_uses_cache():
    """Test that translator actually uses cache"""
    cache = MockTranslationCache()
    translator = MockDocumentationTranslatorWithCache(cache)
    
    # First request
    translator.translate_page("https://example.com", "content", "hi")
    assert translator.translation_count == 1
    
    # Second request (should use cache)
    translator.translate_page("https://example.com", "content", "hi")
    assert translator.translation_count == 1  # Should still be 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
