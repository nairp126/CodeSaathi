# Contributing to CodeSaathi Platform

First off, thank you for considering contributing to CodeSaathi! It's people like you who make CodeSaathi a great tool for Indian engineering students.

## 🌟 Code of Conduct

This project and everyone participating in it is governed by our Code of Conduct. By participating, you are expected to uphold this code. Please report unacceptable behavior to [project-email@example.com].

### Our Pledge

We are committed to making participation in this project a harassment-free experience for everyone, regardless of:
- Age, body size, disability, ethnicity, gender identity and expression
- Level of experience, education, socio-economic status
- Nationality, personal appearance, race, religion
- Sexual identity and orientation

## 🤝 How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check the existing issues to avoid duplicates.

**When creating a bug report, include:**
- **Clear title** and description
- **Steps to reproduce** the behavior
- **Expected behavior** vs actual behavior
- **Screenshots** if applicable
- **Environment details** (OS, Python version, Node version, etc.)
- **Error messages** and stack traces

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues.

**When suggesting an enhancement:**
- **Use a clear title** describing the enhancement
- **Provide detailed description** of the suggested enhancement
- **Explain why** this enhancement would be useful
- **List examples** of how it would be used

### Pull Requests

1. **Fork** the repository
2. **Create a branch** from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes** following our coding standards
4. **Write tests** for your changes
5. **Update documentation** as needed
6. **Commit your changes** with clear messages
7. **Push** to your fork
8. **Submit a pull request**

## 📝 Development Process

### Branch Naming Convention

- `feature/feature-name` - New features
- `bugfix/bug-description` - Bug fixes
- `hotfix/critical-fix` - Critical production fixes
- `docs/documentation-update` - Documentation changes
- `refactor/code-improvement` - Code refactoring
- `test/test-addition` - Test additions

### Commit Message Format

Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```
feat(translate): add support for Kannada language

Add Kannada (kn) to the list of supported languages for translation.
Includes translation client updates and test coverage.

Closes #123
```

```
fix(bedrock): handle rate limiting errors gracefully

Add exponential backoff retry logic for Bedrock API rate limits.
Improves reliability under high load.

Fixes #456
```

## 🎨 Coding Standards

### Python Code Style

Follow [PEP 8](https://pep8.org/) with these specifics:

- **Line length:** 100 characters max
- **Indentation:** 4 spaces
- **Imports:** Organized (standard library, third-party, local)
- **Docstrings:** Google style
- **Type hints:** Required for function signatures

**Example:**
```python
from typing import Dict, List, Optional

def translate_code_explanation(
    code: str,
    language: str,
    target_language: str = "hi"
) -> Dict[str, str]:
    """
    Translate code explanation to target language.
    
    Args:
        code: The code to explain
        language: Programming language of the code
        target_language: Target human language (default: Hindi)
    
    Returns:
        Dictionary containing translated explanation
    
    Raises:
        ValueError: If target_language is not supported
    """
    # Implementation
    pass
```

### TypeScript/React Code Style

- **Use TypeScript** for all new code
- **Functional components** with hooks
- **Props interfaces** for all components
- **ESLint** configuration must pass
- **Prettier** for formatting

**Example:**
```typescript
interface CodeEditorProps {
  code: string;
  language: string;
  onChange: (code: string) => void;
  readOnly?: boolean;
}

export const CodeEditor: React.FC<CodeEditorProps> = ({
  code,
  language,
  onChange,
  readOnly = false
}) => {
  // Implementation
};
```

### File Organization

```
lambda/
├── service_name.py          # Main service implementation
├── handler_service_name.py  # Lambda handler
└── __init__.py

tests/
├── test_service_name.py           # Unit tests
└── test_service_name_properties.py # Property-based tests

frontend/src/
├── components/
│   ├── ComponentName.tsx
│   ├── ComponentName.css
│   └── ComponentName.test.tsx
└── pages/
    └── PageName.tsx
```

## 🧪 Testing Requirements

### All Code Must Have Tests

- **Unit tests** for all functions/classes
- **Property-based tests** for core logic
- **Integration tests** for API endpoints
- **Minimum 80% code coverage**

### Running Tests

```bash
# Python tests
pytest                              # All tests
pytest tests/test_specific.py      # Specific test
pytest --cov=lambda --cov-report=html  # With coverage

# Frontend tests
cd frontend
npm test                            # All tests
npm test -- ComponentName.test.tsx # Specific test
```

### Writing Property-Based Tests

Use Hypothesis for property-based testing:

```python
from hypothesis import given, strategies as st

@given(
    code=st.text(min_size=1, max_size=1000),
    language=st.sampled_from(['hi', 'ta', 'te', 'bn', 'mr', 'gu'])
)
def test_translation_preserves_code_blocks(code, language):
    """
    Property: Code blocks must remain unchanged after translation.
    
    For any code and target language, code blocks in the translated
    output must be byte-for-byte identical to the input.
    """
    result = translate_with_code_preservation(code, language)
    assert extract_code_blocks(result) == extract_code_blocks(code)
```

## 📚 Documentation Requirements

### Code Documentation

- **All public functions** must have docstrings
- **Complex logic** must have inline comments
- **Type hints** for all function parameters and returns

### README Updates

Update relevant READMEs when:
- Adding new features
- Changing APIs
- Modifying setup procedures
- Adding dependencies

### Documentation Files

Update these when applicable:
- `docs/API_REFERENCE.md` - For API changes
- `docs/DEVELOPER_GUIDE.md` - For architecture changes
- `docs/DEPLOYMENT_CHECKLIST.md` - For deployment changes
- Component READMEs - For component-specific changes

## 🔍 Code Review Process

### Before Requesting Review

- [ ] All tests pass locally
- [ ] Code follows style guidelines
- [ ] Documentation is updated
- [ ] Commit messages are clear
- [ ] Branch is up to date with main

### Review Criteria

Reviewers will check for:
- **Correctness:** Does it work as intended?
- **Tests:** Are there adequate tests?
- **Code quality:** Is it readable and maintainable?
- **Performance:** Are there any performance concerns?
- **Security:** Are there any security issues?
- **Documentation:** Is it well-documented?

### Addressing Feedback

- Respond to all comments
- Make requested changes
- Push updates to the same branch
- Request re-review when ready

## 🚀 Release Process

### Versioning

We use [Semantic Versioning](https://semver.org/):
- **MAJOR:** Breaking changes
- **MINOR:** New features (backward compatible)
- **PATCH:** Bug fixes (backward compatible)

### Changelog

Update `CHANGELOG.md` with:
- New features
- Bug fixes
- Breaking changes
- Deprecations

## 🎯 Priority Areas for Contribution

### High Priority

- 🐛 Bug fixes
- 📚 Documentation improvements
- 🧪 Test coverage improvements
- ♿ Accessibility enhancements
- 🌐 New language support

### Medium Priority

- ✨ New features (from roadmap)
- ⚡ Performance optimizations
- 🎨 UI/UX improvements
- 🔒 Security enhancements

### Low Priority

- 🧹 Code refactoring
- 📝 Code comments
- 🎭 Visual polish

## 💡 Tips for Contributors

### First Time Contributors

- Start with issues labeled `good-first-issue`
- Read the [Developer Guide](docs/DEVELOPER_GUIDE.md)
- Ask questions in discussions
- Don't hesitate to ask for help

### Best Practices

- **Keep PRs focused:** One feature/fix per PR
- **Write clear descriptions:** Explain what and why
- **Test thoroughly:** Include edge cases
- **Update docs:** Keep documentation current
- **Be responsive:** Reply to review comments promptly

### Getting Help

- 💬 [GitHub Discussions](https://github.com/yourusername/codesaathi-platform/discussions)
- 📧 Email: [project-email@example.com]
- 📖 [Documentation](docs/)
- 🐛 [Issue Tracker](https://github.com/yourusername/codesaathi-platform/issues)

## 🏆 Recognition

Contributors will be:
- Listed in `CONTRIBUTORS.md`
- Mentioned in release notes
- Credited in documentation
- Invited to contributor discussions

## 📜 License

By contributing, you agree that your contributions will be licensed under MIT + NO CLAUDE (MITNC-1.0), see LICENSE.md.

---

## 🙏 Thank You!

Your contributions make CodeSaathi better for millions of Indian engineering students. Every bug fix, feature, and documentation improvement helps make programming education more accessible.

**Happy Coding! 🎉**

---

**Questions?** Open a [discussion](https://github.com/yourusername/codesaathi-platform/discussions) or reach out to the maintainers.
