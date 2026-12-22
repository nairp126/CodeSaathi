# CodeSaathi Platform - Documentation Index

**Last Updated:** March 9, 2026

This document provides a complete index of all documentation and scripts in the project, organized by purpose and importance.

---

---

## 🚀 START HERE

### Essential Documents (Read These First)

1. **[README.md](README.md)** - Project overview, features, and quick links
2. **[QUICK_START.md](QUICK_START.md)** - Get the project running in 5 minutes
3. **[SETUP_GUIDE.md](SETUP_GUIDE.md)** - Detailed setup instructions for development

### For Developers

4. **[DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md)** - Complete development guide, architecture, and best practices

---

## 📁 Project Structure

```
CodeSaathi/
├── 📄 Core Documentation (Root Level)
├── 📂 lambda/              # Backend services (Python)
├── 📂 frontend/            # Web application (React)
├── 📂 chrome-extension/    # Browser extension
├── 📂 tests/               # All test files
├── 📂 infrastructure/      # AWS deployment configs
├── 📂 demo_data/           # Demo and sample data
├── 📂 docs/                # Consolidated documentation
└── 📂 .kiro/specs/         # Feature specifications
```

---

## 📄 Root Level Documentation

### Getting Started
| File | Purpose | When to Use |
|------|---------|-------------|
| **README.md** ⭐ | Project overview and quick links | First time viewing project |
| **CONTRIBUTING.md** ⭐ NEW | Contributing guidelines and code of conduct | Before contributing code |
| **LICENSE** ⭐ NEW | MIT + NO CLAUDE | Understanding usage rights |
| **CHANGELOG.md** ⭐ NEW | Version history and release notes | Tracking changes and versions |

### Configuration
| File | Purpose | When to Use |
|------|---------|-------------|
| **.env.example** | Environment variable template | Setting up environment |
| **script/setup.sh** | Linux/Mac setup script | Automated setup on Unix |
| **script/setup.bat** | Windows setup script | Automated setup on Windows |
| **pytest.ini** | Test configuration | Running tests |
| **requirements.txt** | Python dependencies | Installing packages |

### Proposals and Planning
| File | Purpose | When to Use |
|------|---------|-------------|
| **codesaathi_proposal.md** | Original project proposal | Understanding project goals |
| **DOCUMENTATION_REORGANIZATION_COMPLETE.md** | Documentation reorganization summary | Understanding doc structure changes |
| **DOCUMENTATION_COMPLETE.md** | Documentation completion summary | Overview of all documentation work |

**Archived Files** (in `archive/20260303/`):
- **CHECKPOINT_11_SUMMARY.md** - Historical milestone 11 summary
- **CHECKPOINT_17_SUMMARY.md** - Historical checkpoint 17 status  
- **TASK_20_COMPLETION_SUMMARY.md** - Task 20 completion details
- **STATUS_SUMMARY.md** - Historical status report
- **CHECKPOINT_17_GUIDE.md** - Historical checkpoint guide
- **PROPERTY_TESTS_SUMMARY.md** - Property tests overview
- **PROPERTY_TEST_RESULTS.md** - Test execution results
- **INTERVIEW_BOT_SUMMARY.md** - Interview bot implementation
- **IMPLEMENTATION_SUMMARY.md** - Historical implementation summary

---

## 📂 Lambda Directory (`/lambda`)

### Purpose
Contains all backend Python services (AWS Lambda functions)

### Key Files
| File | Purpose |
|------|---------|
| **README.md** | Lambda services overview |
| **bedrock_client.py** | AWS Bedrock AI client |
| **translate_client.py** | Amazon Translate client |
| **dynamodb_client.py** | DynamoDB database client |
| **cache_service.py** | Redis caching service |
| **code_explainer_service.py** | Code explanation service |
| **debug_assistant_service.py** | Debugging assistance |
| **hinglish_query_parser.py** | Query parsing service |
| **code_review_service.py** | Code review service |
| **interview_bot_service.py** | Interview preparation bot |
| **learning_path_engine.py** | Learning path generator |
| **model_selector.py** | AI model selection logic |
| **service_factory.py** | Service initialization |
| **handler_translate_docs.py** | Lambda handler for /translate-docs |
| **handler_*.py** | Lambda function handlers |

### Documentation
| File | Purpose |
|------|---------|
| **INTERVIEW_BOT_SUMMARY.md** | Interview bot implementation details (see consolidated version in docs/) |

---

## 📂 Frontend Directory (`/frontend`)

### Purpose
React web application with TypeScript

### Key Files
- **package.json** - Dependencies and scripts
- **src/** - Source code
  - **App.tsx** - Main application
  - **components/** - React components
  - **pages/** - Page components
  - **contexts/** - React contexts
  - **i18n/** - Internationalization

### Documentation
| File | Purpose |
|------|---------|
| **README.md** | Frontend setup and development |
| **IMPLEMENTATION_SUMMARY.md** | Implementation details (see consolidated version in docs/) |

---

## 📂 Chrome Extension (`/chrome-extension`)

### Purpose
Browser extension for documentation translation

### Key Files
| File | Purpose |
|------|---------|
| **manifest.json** | Extension configuration |
| **background.js** | Background service worker |
| **content.js** | Content script for pages |
| **popup.html/js/css** | Extension popup UI |

### Documentation
| File | Purpose |
|------|---------|
| **README.md** | Extension setup guide |
| **IMPLEMENTATION_SUMMARY.md** | Implementation details (see consolidated version in docs/) |
| **icons/README.md** | Icon requirements |
---

## 📂 Tests Directory (`/tests`)

### Purpose
All 28 test files (unit, property-based, integration, security)

### Documentation
| File | Purpose |
|------|---------|
| **README.md** | Full test directory overview, categories, and execution guide |

### Test Categories

#### Property-Based Tests (NEW)
| File | Tests |
|------|-------|
| **test_bedrock_properties.py** | Bedrock client properties |
| **test_translate_properties.py** | Translation properties |
| **test_storage_properties.py** | Storage properties |
| **test_service_properties.py** | Service properties |
| **test_api_properties.py** | API properties |
| **test_code_review_properties.py** | Code review properties |
| **test_interview_bot_properties.py** | Interview bot properties |
| **test_documentation_translator_properties.py** | Doc translator properties |
| **test_vscode_extension_properties.py** | VS Code extension properties |

#### Unit Tests
| File | Tests |
|------|-------|
| **test_service_clients.py** | AWS service clients |
| **test_model_selector.py** | Model selection |
| **test_code_explainer_service.py** | Code explainer |
| **test_debug_assistant_service.py** | Debug assistant |
| **test_hinglish_query_parser.py** | Query parser |
| **test_code_review_service.py** | Code review |
| **test_interview_bot_service.py** | Interview bot |
| **test_authentication_service.py** | Authentication |
| **test_lambda_handlers.py** | Lambda handlers |
| **test_learning_path_engine.py** | Learning paths |

#### Integration Tests
| File | Tests |
|------|-------|
| **test_e2e_integration.py** | End-to-end flows |
| **test_api_gateway_integration.py** | API Gateway |
| **test_cloudfront_integration.py** | CloudFront CDN |

#### Performance Tests
| File | Tests |
|------|-------|
| **test_cache_performance.py** | Cache performance |
| **test_lambda_cold_start.py** | Lambda cold starts |
| **test_bedrock_token_optimization.py** | Token usage |

#### Security Tests
| File | Tests |
|------|-------|
| **test_security_validation.py** | Security validation |
| **test_deployment_validation.py** | Deployment validation |

### Test Documentation
| File | Purpose |
|------|---------|
| **PROPERTY_TESTS_SUMMARY.md** | Property tests overview |
| **PROPERTY_TEST_RESULTS.md** | Test execution results |
| **PERFORMANCE_TESTING_SUMMARY.md** | Performance test results |

---

## 📂 Infrastructure Directory (`/infrastructure`)

### Purpose
AWS deployment configurations and scripts

### Key Files
| File | Purpose |
|------|---------|
| **template.yaml** | AWS SAM template |
| **deploy.bat** | Windows deployment script |
| **validate_deployment.bat/sh** | Deployment validation |
| **checkpoint_17_validation.py** | Security validation |

### Documentation
| File | Purpose |
|------|---------|
| **README.md** | Infrastructure overview |
| **AWS_CONFIGURATION.md** | AWS setup guide |
| **SECURITY_CONFIGURATION.md** | Security settings |
| **DEPLOYMENT_TESTING_GUIDE.md** | Deployment testing |
| **AMPLIFY_DEPLOYMENT_SUMMARY.md** | Amplify deployment |
| **CHECKPOINT_17_GUIDE.md** | Checkpoint 17 guide |

**Archived Files** (in `archive/20260303/`):
- **CHECKPOINT_17_SUMMARY.md** - Historical checkpoint status

---

## 📂 Demo Data Directory (`/demo_data`)

### Purpose
Sample data and demo scripts for presentations

### Structure
```
demo_data/
├── code_samples/          # Sample code in various languages
├── error_messages/        # Sample error messages
├── hinglish_queries/      # Sample Hinglish queries
├── user_accounts/         # Demo user accounts
└── demo_script/           # Presentation guides
```

### Key Files
| File | Purpose |
|------|---------|
| **upload_to_s3.py** | Upload samples to S3 |
| **validate_demo_data.py** | Validate demo data |
| **user_accounts/create_demo_users.py** | Create demo users |

### Documentation
| File | Purpose |
|------|---------|
| **README.md** | Demo data overview |
| **DEMO_DATA_SUMMARY.md** | Data summary |
| **demo_script/presentation_guide.md** | Presentation guide |
| **demo_script/quick_reference.md** | Quick reference |
| **demo_script/technical_faq.md** | Technical FAQ |
| **user_accounts/README.md** | User accounts guide |

**Archived Files** (in `archive/20260303/`):
- **TASK_20_COMPLETION_SUMMARY.md** - Task 20 completion details

---

## 📂 Spec Directory (`.kiro/specs/codesaathi-platform`)

### Purpose
Feature specifications following spec-driven development

### Files
| File | Purpose |
|------|---------|
| **requirements.md** | Feature requirements |
| **design.md** | Technical design |
| **tasks.md** | Implementation tasks |
| **.config.kiro** | Spec configuration |

---

## 📂 Docs Directory (`/docs`)

### Purpose
Consolidated documentation and guides

### Core Documentation
| File | Purpose | When to Use |
|------|---------|-------------|
| **START_HERE.md** | Navigation guide for new developers | First time in the project |
| **DOCUMENTATION_INDEX.md** | Complete file index (this file) | Finding specific files |
| **DOCUMENTATION_GUIDE.md** | Explains every doc file | Confused about which doc to read |
| **README.md** | Docs directory overview | Understanding docs structure |

### Setup and Development
| File | Purpose | When to Use |
|------|---------|-------------|
| **QUICK_START.md** | Fast setup guide (10 minutes) | Want to start quickly |
| **SETUP_GUIDE.md** | Detailed setup instructions | Need step-by-step setup |
| **DEVELOPER_GUIDE.md** | Complete development guide | Starting development work |
| **DEPLOYMENT_CHECKLIST.md** | Pre-deployment checklist | Before deploying |
| **TROUBLESHOOTING.md** | Common issues and solutions | Debugging problems |

### Architecture and API ⭐ NEW
| File | Purpose | When to Use |
|------|---------|-------------|
| **ARCHITECTURE.md** ⭐ NEW | Comprehensive architecture with Mermaid diagrams | Understanding system design |
| **API_REFERENCE.md** ⭐ NEW | Complete API documentation | Working with APIs |
| **TESTING_GUIDE.md** ⭐ NEW | Testing philosophy and guide | Writing or running tests |

### Implementation and Status
| File | Purpose | When to Use |
|------|---------|-------------|
| **IMPLEMENTATION_SUMMARIES.md** | Consolidated implementation summaries | Understanding what's been built |
| **MISSING_DOCUMENTATION_ANALYSIS.md** | Documentation gap analysis | Planning documentation work |
| **CLEANUP_SUMMARY.md** | Documentation reorganization log | Understanding doc structure changes |

---

## 🎯 Quick Reference by Task

### I want to...

#### Set up the project
1. Read **docs/QUICK_START.md**
2. Run **script/setup.bat** (Windows) or **script/setup.sh** (Linux/Mac)
3. Copy **.env.example** to **.env** and configure

#### Understand the architecture
1. Read **docs/ARCHITECTURE.md** ⭐ NEW - Comprehensive architecture with diagrams
2. Read **docs/DEVELOPER_GUIDE.md**
3. Review **lambda/README.md**
4. Check **.kiro/specs/codesaathi-platform/design.md**

#### Work with APIs
1. Read **docs/API_REFERENCE.md** ⭐ NEW - Complete API documentation
2. Check **lambda/README.md** for service details
3. Review **.kiro/specs/codesaathi-platform/design.md** for API design

#### Contribute to the project
1. Read **CONTRIBUTING.md** ⭐ NEW - Contributing guidelines
2. Follow code style and commit conventions
3. Write tests per **docs/TESTING_GUIDE.md** ⭐ NEW
4. Submit pull request

#### Run tests
1. Read **docs/TESTING_GUIDE.md** ⭐ NEW - Complete testing guide
2. Check **pytest.ini** for configuration
3. Run `pytest tests/` for all tests
4. See **archive/20260303/PROPERTY_TESTS_SUMMARY.md** for property test history

#### Deploy to AWS
1. Review **docs/DEPLOYMENT_CHECKLIST.md**
2. Configure **infrastructure/Docs/AWS_CONFIGURATION.md**
3. Run **infrastructure/script/deploy.bat**
4. Validate with **infrastructure/script/validate_deployment.bat**

#### Create demo presentation
1. Review **demo_data/demo_script/presentation_guide.md**
2. Use **demo_data/demo_script/quick_reference.md**
3. Check **demo_data/demo_script/technical_faq.md**

#### Debug issues
1. Check **TROUBLESHOOTING.md**
2. Review relevant service logs
3. Run validation scripts

#### Check project status
1. **docs/IMPLEMENTATION_SUMMARIES.md** - What's been built
2. **.kiro/specs/codesaathi-platform/tasks.md** - Task completion
3. **CHANGELOG.md** ⭐ NEW - Version history

---

## 🗑️ Files That Can Be Safely Ignored

These files are generated or have been archived:

- **.coverage** - Test coverage data (generated)
- **.hypothesis/** - Hypothesis test data (generated)
- **.pytest_cache/** - Pytest cache (generated)
- **node_modules/** - NPM dependencies (generated)
- **htmlcov/** - Coverage HTML reports (generated)
- **__pycache__/** - Python bytecode (generated)
- **archive/** - Archived historical documentation (CHECKPOINT summaries, TASK summaries)

---

## 📊 Documentation Priority

### Priority 1 (Must Read)
- README.md
- docs/START_HERE.md
- docs/QUICK_START.md
- docs/DEVELOPER_GUIDE.md
- CONTRIBUTING.md ⭐ NEW

### Priority 2 (Important)
- docs/ARCHITECTURE.md ⭐ NEW
- docs/API_REFERENCE.md ⭐ NEW
- docs/TESTING_GUIDE.md ⭐ NEW
- docs/SETUP_GUIDE.md
- docs/DEPLOYMENT_CHECKLIST.md
- docs/TROUBLESHOOTING.md
- .kiro/specs/codesaathi-platform/tasks.md

### Priority 3 (Reference)
- CHANGELOG.md ⭐ NEW
- LICENSE ⭐ NEW
- docs/IMPLEMENTATION_SUMMARIES.md
- Component-specific READMEs
- infrastructure/Docs/*.md

---

## 🔄 Keeping Documentation Updated

### When to Update
- **README.md**: When features change
- **DEVELOPER_GUIDE.md**: When architecture changes
- **tasks.md**: When completing tasks
- **IMPLEMENTATION_SUMMARIES.md**: When completing major features

### Documentation Owners
- **Root docs**: Project lead
- **Architecture docs**: Tech lead
- **API docs**: Backend team
- **Lambda docs**: Backend team
- **Frontend docs**: Frontend team
- **Test docs**: QA team
- **Infrastructure docs**: DevOps team

---

## 📞 Need Help?

1. Check **docs/TROUBLESHOOTING.md**
2. Review **docs/ARCHITECTURE.md** ⭐ NEW for architecture questions
3. Check **docs/API_REFERENCE.md** ⭐ NEW for API questions
4. Review **docs/TESTING_GUIDE.md** ⭐ NEW for testing questions
5. Read **CONTRIBUTING.md** ⭐ NEW for contribution guidelines
6. Review relevant README in the component directory
7. Check spec files in **.kiro/specs/** for feature details

---

**Note:** This index is maintained to help navigate the project. If you find documentation confusing or missing, please update this index or create an issue.
