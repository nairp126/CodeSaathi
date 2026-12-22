# CodeSaathi Platform - Complete Documentation Guide

**Last Updated:** March 9, 2026

This guide explains EVERY documentation file in the project, what it's for, when to use it, and how they all fit together.

---

## 🎯 Quick Start - Which File Do I Need?

### I'm brand new to this project
→ Start with **[README.md](../README.md)** (5 min read)  
→ Then read **[docs/START_HERE.md](START_HERE.md)** (10 min read)

### I want to set up my development environment
→ Follow **[docs/QUICK_START.md](QUICK_START.md)** (fast setup)  
→ Or **[docs/SETUP_GUIDE.md](SETUP_GUIDE.md)** (detailed setup)

### I want to start coding
→ Read **[docs/DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md)** (complete dev guide)  
→ Check **[.kiro/specs/codesaathi-platform/tasks.md](../.kiro/specs/codesaathi-platform/tasks.md)** (task list)

### I want to deploy to AWS
→ Follow **[docs/COMPLETE_DEPLOYMENT_GUIDE.md](COMPLETE_DEPLOYMENT_GUIDE.md)**  
→ Read **[infrastructure/README.md](../infrastructure/README.md)**

### I'm having problems
→ Check **[docs/TROUBLESHOOTING.md](TROUBLESHOOTING.md)**

### I can't find a specific file
→ Use **[docs/DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)** (complete file index)

---

## 📁 Documentation Structure Overview

```
CodeSaathi/
├── README.md                    # PROJECT OVERVIEW - Start here!
├── .env.example                 # Environment variables template
├── script/setup.sh / script/setup.bat         # Setup scripts
├── requirements.txt             # Python dependencies
│
├── docs/                        # 📚 ALL MAIN DOCUMENTATION
│   ├── START_HERE.md           # Navigation guide for new developers
│   ├── DOCUMENTATION_INDEX.md  # Complete file index
│   ├── DOCUMENTATION_GUIDE.md  # This file - explains all docs
│   ├── README.md               # Docs directory overview
│   ├── QUICK_START.md          # Fast setup (10 minutes)
│   ├── SETUP_GUIDE.md          # Detailed setup instructions
│   ├── DEVELOPER_GUIDE.md      # Complete development guide
│   ├── ARCHITECTURE.md         # Architecture with Mermaid diagrams
│   ├── API_REFERENCE.md        # Complete API documentation
│   ├── TESTING_GUIDE.md        # Testing philosophy and guide
│   ├── COMPLETE_DEPLOYMENT_GUIDE.md # End-to-end deployment guide
│   └── TROUBLESHOOTING.md      # Common issues and solutions
│
├── .kiro/specs/codesaathi-platform/  # 📋 FEATURE SPECIFICATIONS
│   ├── requirements.md         # What we're building
│   ├── design.md              # How we're building it
│   └── tasks.md               # Implementation checklist
│
├── lambda/                      # 🐍 BACKEND CODE
│   ├── README.md              # Lambda services overview
│   └── *.py                   # Python service files
│
├── frontend/                    # ⚛️ FRONTEND CODE
│   ├── README.md              # Frontend setup and dev
│   └── src/                   # React application
│
├── chrome-extension/            # 🔌 BROWSER EXTENSION
│   ├── README.md              # Extension setup guide
│   └── *.js, *.html           # Extension files
│
├── tests/                       # 🧪 ALL TESTS
│   └── test_*.py              # Test files
│
├── infrastructure/              # ☁️ AWS DEPLOYMENT
│   ├── README.md              # Infrastructure overview
│   ├── template.yaml          # AWS SAM template
│   ├── deploy.bat             # Deployment script
│   └── Docs/                  # Infrastructure-specific docs
│       ├── AWS_CONFIGURATION.md
│       ├── SECURITY_CONFIGURATION.md
│       ├── DEPLOYMENT_TESTING_GUIDE.md
│       ├── AMPLIFY_*.md       # Amplify deployment guides
│       ├── MONITORING_GUIDE.md
│       └── CLOUDFRONT_WAF_SETUP.md
│
├── demo_data/                   # 🎬 DEMO & SAMPLE DATA
│   ├── README.md              # Demo data overview
│   ├── demo_script/           # Presentation guides
│   └── */                     # Sample data files
│
└── archive/20260303/            # 🗄️ HISTORICAL DOCUMENTS
    └── *.md                    # Old summaries and checkpoints
```

---

## 📄 Root Level Files - Detailed Explanation

### README.md
**Purpose:** Project overview and main entry point  
**When to use:** First time viewing the project, need quick overview  
**Contains:**
- Project description and features
- Technology stack
- Quick links to other documentation
- Basic setup instructions
- Architecture diagram
- API examples
- Badges and shields

**Read this:** When you first clone the repo

---

### CONTRIBUTING.md ⭐ NEW
**Purpose:** Contributing guidelines and code of conduct  
**When to use:** Before contributing code, submitting PRs  
**Contains:**
- Code of conduct
- How to contribute
- Development workflow
- Branch naming conventions
- Commit message format
- Code style guidelines
- Testing requirements
- Pull request process
- Issue reporting guidelines

**Read this:** Before making your first contribution

---

### LICENSE ⭐ NEW
**Purpose:** License for the project (MIT + NO CLAUDE)  
**When to use:** Understanding usage rights and restrictions  
**Contains:**
- MIT + NO CLAUDE license text
- Copyright information
- Usage permissions

**Read this:** When using or distributing the code

---

### CHANGELOG.md ⭐ NEW
**Purpose:** Version history and release notes  
**When to use:** Tracking changes between versions  
**Contains:**
- Version history
- Release notes
- Breaking changes
- New features
- Bug fixes
- Semantic versioning

**Read this:** When upgrading versions or tracking changes

---

### .env.example
**Purpose:** Template for environment variables  
**When to use:** Setting up your local development environment  
**How to use:**
1. Copy to `.env`: `cp .env.example .env`
2. Fill in your AWS credentials and API keys
3. Never commit `.env` to git

---

### script/setup.sh / script/setup.bat
**Purpose:** Automated setup scripts  
**When to use:** First time setup  
**What they do:**
- Create Python virtual environment
- Install dependencies from requirements.txt
- Set up development environment

**Run:** `./script/setup.sh` (Linux/Mac) or `script/setup.bat` (Windows)

---

### requirements.txt
**Purpose:** Python package dependencies  
**When to use:** Installing Python packages  
**How to use:** `pip install -r requirements.txt`

---

## 📚 docs/ Directory - Main Documentation Hub

### docs/START_HERE.md
**Purpose:** Navigation guide for new developers  
**When to use:** You're new and don't know where to start  
**Contains:**
- Quick navigation to all docs
- Common questions and answers
- Learning path for new developers
- Directory structure explanation
- Pro tips

**Read this:** After README.md, before diving into code

---

### docs/DOCUMENTATION_INDEX.md
**Purpose:** Complete index of ALL files in the project  
**When to use:** Looking for a specific file or document  
**Contains:**
- Every documentation file organized by category
- Purpose of each file
- When to use each file
- Quick reference tables

**Use this:** When you can't find something (Ctrl+F to search)

---

### docs/DOCUMENTATION_GUIDE.md (This File)
**Purpose:** Explains what each documentation file is for  
**When to use:** Confused about which doc to read  
**Contains:**
- Detailed explanation of every doc file
- How files relate to each other
- When to use each file
- Documentation structure

**Read this:** When you're overwhelmed by too many .md files

---

### docs/QUICK_START.md
**Purpose:** Get the project running in 10 minutes  
**When to use:** Want to start quickly without reading everything  
**Contains:**
- Minimal setup steps
- Quick commands to get running
- Links to detailed guides if needed

**Use this:** When you want to start fast

---

### docs/SETUP_GUIDE.md
**Purpose:** Detailed, step-by-step setup instructions  
**When to use:** Need comprehensive setup guidance  
**Contains:**
- Prerequisites with installation links
- Detailed setup steps
- Troubleshooting common setup issues
- Environment configuration
- Verification steps

**Use this:** When QUICK_START.md isn't enough

---

### docs/DEVELOPER_GUIDE.md
**Purpose:** Complete guide for developers  
**When to use:** Starting development work  
**Contains:**
- Architecture overview
- Code organization
- Development workflow
- Best practices
- Testing guidelines
- API documentation
- Common patterns

**Read this:** Before writing any code

---

### docs/DEPLOYMENT_CHECKLIST.md
**Purpose:** Pre-deployment checklist  
**When to use:** Before deploying to AWS  
**Contains:**
- Pre-deployment verification steps
- Configuration checklist
- Security checks
- Testing requirements
- Deployment steps
- Post-deployment validation

**Use this:** Every time before deploying

---

### docs/TROUBLESHOOTING.md
**Purpose:** Common issues and solutions  
**When to use:** Something isn't working  
**Contains:**
- Common errors and fixes
- Setup issues
- Deployment problems
- Runtime errors
- Performance issues

**Check this:** When you encounter an error

---

### docs/IMPLEMENTATION_SUMMARIES.md
**Purpose:** Consolidated implementation details  
**When to use:** Need to understand what's been built  
**Contains:**
- Frontend implementation summary
- Chrome extension implementation
- Interview bot implementation
- Testing results
- Architecture decisions

**Read this:** To understand completed features

---

### docs/ARCHITECTURE.md ⭐ NEW
**Purpose:** Comprehensive architecture documentation with Mermaid diagrams  
**When to use:** Understanding system design, architecture decisions, component interactions  
**Contains:**
- High-level architecture overview
- System components and their responsibilities
- Data flow diagrams
- Service architecture
- Infrastructure architecture
- DynamoDB schema design
- Security architecture
- Scalability and performance considerations
- Monitoring and observability
- Disaster recovery
- Architecture Decision Records (ADRs)

**Read this:** Before implementing features, when making architectural decisions

---

### docs/API_REFERENCE.md ⭐ NEW
**Purpose:** Complete API documentation for all endpoints  
**When to use:** Working with APIs, integrating frontend with backend  
**Contains:**
- Authentication endpoints
- Code explanation endpoints
- Debug assistant endpoints
- Query parsing endpoints
- Translation endpoints
- Request/response examples
- Error codes and handling
- Rate limiting information
- SDK examples in multiple languages

**Read this:** When working with APIs or integrating services

---

### docs/TESTING_GUIDE.md ⭐ NEW
**Purpose:** Complete testing philosophy and guide  
**When to use:** Writing tests, running tests, understanding test strategy  
**Contains:**
- Testing philosophy
- Testing stack and tools
- Unit testing guide
- Property-based testing guide
- Integration testing guide
- End-to-end testing guide
- Performance testing guide
- Security testing guide
- Test coverage requirements
- Best practices
- CI/CD integration

**Read this:** Before writing any tests, when setting up CI/CD

---

### docs/MISSING_DOCUMENTATION_ANALYSIS.md
**Purpose:** Documentation gap analysis  
**When to use:** Planning documentation work  
**Contains:**
- Identified documentation gaps
- Priority levels
- Recommendations

**Read this:** When planning documentation improvements

---

### docs/CLEANUP_SUMMARY.md
**Purpose:** Log of documentation reorganization  
**When to use:** Want to know what changed in docs  
**Contains:**
- What files were moved
- What was archived
- New documentation structure
- Rationale for changes

**Read this:** If you're confused about missing files

---

## 📋 .kiro/specs/ Directory - Feature Specifications

### .kiro/specs/codesaathi-platform/requirements.md
**Purpose:** Feature requirements and user stories  
**When to use:** Understanding WHAT we're building  
**Contains:**
- User stories
- Acceptance criteria
- Functional requirements
- Non-functional requirements

**Read this:** Before implementing any feature

---

### .kiro/specs/codesaathi-platform/design.md
**Purpose:** Technical design and architecture  
**When to use:** Understanding HOW we're building it  
**Contains:**
- System architecture
- Component design
- Data models
- API specifications
- Technology choices
- Correctness properties

**Read this:** Before implementing, to understand the design

---

### .kiro/specs/codesaathi-platform/tasks.md
**Purpose:** Implementation task checklist  
**When to use:** Tracking what needs to be done  
**Contains:**
- Ordered list of implementation tasks
- Task status (completed/pending)
- Sub-tasks
- Dependencies

**Use this:** Daily, to track progress and pick next task

---

## 🐍 lambda/ Directory - Backend Services

### lambda/README.md
**Purpose:** Lambda services overview and API documentation  
**When to use:** Working on backend services  
**Contains:**
- Service descriptions
- API documentation
- Usage examples
- Dependencies
- Testing instructions

**Read this:** Before working on Lambda functions

---

## ⚛️ frontend/ Directory - React Application

### frontend/README.md
**Purpose:** Frontend setup and development guide  
**When to use:** Working on the React app  
**Contains:**
- Setup instructions
- Development workflow
- Component structure
- Available scripts
- Testing

**Read this:** Before working on frontend

---

## 🔌 chrome-extension/ Directory - Browser Extension

### chrome-extension/README.md
**Purpose:** Extension setup and development guide  
**When to use:** Working on the Chrome extension  
**Contains:**
- Extension architecture
- Setup instructions
- Development workflow
- Testing
- Publishing guide

**Read this:** Before working on the extension

---

## ☁️ infrastructure/ Directory - AWS Deployment

### infrastructure/README.md
**Purpose:** Infrastructure overview  
**When to use:** Deploying or modifying AWS infrastructure  
**Contains:**
- Infrastructure architecture
- Deployment instructions
- Resource descriptions
- Cost estimates

**Read this:** Before deploying to AWS

---

### infrastructure/template.yaml
**Purpose:** AWS SAM CloudFormation template  
**When to use:** Defining AWS resources  
**Contains:**
- Lambda function definitions
- DynamoDB tables
- S3 buckets
- API Gateway
- IAM roles
- All AWS resources

**Edit this:** When adding/modifying AWS resources

---

### infrastructure/Docs/ - Infrastructure-Specific Documentation

#### AWS_CONFIGURATION.md
**Purpose:** AWS account setup and configuration  
**When to use:** Setting up AWS for the first time  
**Contains:**
- AWS account setup
- IAM user creation
- Credentials configuration
- Region selection

---

#### SECURITY_CONFIGURATION.md
**Purpose:** Security settings and best practices  
**When to use:** Configuring security  
**Contains:**
- Security groups
- IAM policies
- Encryption settings
- WAF rules
- Best practices

---

#### DEPLOYMENT_TESTING_GUIDE.md
**Purpose:** Testing deployment  
**When to use:** After deploying to AWS  
**Contains:**
- Deployment verification steps
- Integration testing
- Smoke tests
- Performance testing

---

#### AMPLIFY_*.md Files
**Purpose:** AWS Amplify deployment guides  
**When to use:** Deploying frontend to Amplify  
**Files:**
- AMPLIFY_DEPLOYMENT_GUIDE.md - Complete deployment guide
- AMPLIFY_DEPLOYMENT_SUMMARY.md - Quick summary
- AMPLIFY_DEPLOYMENT_CHECKLIST.md - Pre-deployment checklist
- AMPLIFY_CICD_GUIDE.md - CI/CD setup
- AMPLIFY_README.md - Amplify overview

---

#### MONITORING_GUIDE.md
**Purpose:** Setting up monitoring and alerts  
**When to use:** Configuring CloudWatch monitoring  
**Contains:**
- CloudWatch setup
- Metrics to monitor
- Alert configuration
- Dashboard setup

---

#### CLOUDFRONT_WAF_SETUP.md
**Purpose:** CDN and security setup  
**When to use:** Setting up CloudFront and WAF  
**Contains:**
- CloudFront distribution setup
- WAF rule configuration
- Security best practices

---

## 🎬 demo_data/ Directory - Demo and Sample Data

### demo_data/README.md
**Purpose:** Demo data overview  
**When to use:** Preparing for demos or testing  
**Contains:**
- Demo data structure
- How to use demo data
- Upload instructions

---

### demo_data/demo_script/ - Presentation Guides

#### presentation_guide.md
**Purpose:** Complete presentation guide  
**When to use:** Preparing for a demo or presentation

#### quick_reference.md
**Purpose:** Quick reference during presentation  
**When to use:** During the actual presentation

#### technical_faq.md
**Purpose:** Technical questions and answers  
**When to use:** Answering technical questions during demo

---

## 🗄️ archive/20260303/ - Historical Documents

**Purpose:** Old documentation that's no longer actively used  
**When to use:** Historical reference only  
**Contains:**
- Old checkpoint summaries
- Old implementation summaries
- Old status reports
- Old roadmaps

**Note:** These files are kept for historical reference but are not maintained

---

## 🔄 How Documentation Files Relate to Each Other

### For New Developers:
```
README.md
    ↓
docs/START_HERE.md
    ↓
docs/QUICK_START.md or docs/SETUP_GUIDE.md
    ↓
docs/DEVELOPER_GUIDE.md
    ↓
Start coding!
```

### For Understanding Features:
```
.kiro/specs/requirements.md (WHAT to build)
    ↓
.kiro/specs/design.md (HOW to build)
    ↓
.kiro/specs/tasks.md (Implementation steps)
    ↓
docs/IMPLEMENTATION_SUMMARIES.md (What was built)
```

### For Deployment:
```
docs/DEPLOYMENT_CHECKLIST.md
    ↓
infrastructure/README.md
    ↓
infrastructure/Docs/AWS_CONFIGURATION.md
    ↓
infrastructure/Docs/DEPLOYMENT_TESTING_GUIDE.md
```

### For Troubleshooting:
```
docs/TROUBLESHOOTING.md (Common issues)
    ↓
Component-specific README (lambda/, frontend/, etc.)
    ↓
.kiro/specs/design.md (Architecture understanding)
```

---

## 📊 Documentation Priority Levels

### 🔴 CRITICAL - Must Read
1. README.md
2. docs/START_HERE.md
3. docs/DEVELOPER_GUIDE.md
4. CONTRIBUTING.md ⭐ NEW
5. .kiro/specs/tasks.md

### 🟡 IMPORTANT - Read When Needed
6. docs/ARCHITECTURE.md ⭐ NEW
7. docs/API_REFERENCE.md ⭐ NEW
8. docs/TESTING_GUIDE.md ⭐ NEW
9. docs/SETUP_GUIDE.md
10. docs/DEPLOYMENT_CHECKLIST.md
11. .kiro/specs/requirements.md
12. .kiro/specs/design.md
13. infrastructure/README.md

### 🟢 REFERENCE - Use As Needed
14. CHANGELOG.md ⭐ NEW
15. LICENSE ⭐ NEW
16. docs/DOCUMENTATION_INDEX.md
17. docs/TROUBLESHOOTING.md
18. Component READMEs (lambda/, frontend/, etc.)
19. infrastructure/Docs/*.md
20. docs/IMPLEMENTATION_SUMMARIES.md

### ⚪ OPTIONAL - Historical Reference
21. archive/20260303/*.md

---

## 🎯 Common Scenarios - Which Docs to Use

### Scenario: I just joined the project
1. Read README.md (5 min)
2. Read docs/START_HERE.md (10 min)
3. Follow docs/QUICK_START.md (10 min)
4. Read docs/DEVELOPER_GUIDE.md (30 min)
5. Check .kiro/specs/tasks.md for available tasks

### Scenario: I need to implement a feature
1. Read .kiro/specs/requirements.md (understand requirements)
2. Read .kiro/specs/design.md (understand design)
3. Check .kiro/specs/tasks.md (find your task)
4. Read docs/DEVELOPER_GUIDE.md (development guidelines)
5. Read component README (lambda/, frontend/, etc.)

### Scenario: I need to deploy
1. Read docs/DEPLOYMENT_CHECKLIST.md
2. Read infrastructure/README.md
3. Read infrastructure/Docs/AWS_CONFIGURATION.md
4. Run deployment script
5. Follow infrastructure/Docs/DEPLOYMENT_TESTING_GUIDE.md

### Scenario: Something is broken
1. Check docs/TROUBLESHOOTING.md
2. Check component README
3. Check .kiro/specs/design.md for architecture
4. Check test files for examples

### Scenario: I can't find a file
1. Use docs/DOCUMENTATION_INDEX.md
2. Use Ctrl+F to search for keywords
3. Check archive/20260303/ for old files

---

## 💡 Pro Tips

1. **Bookmark these 3 files:**
   - docs/START_HERE.md
   - docs/DOCUMENTATION_INDEX.md
   - .kiro/specs/tasks.md

2. **Use Ctrl+F in DOCUMENTATION_INDEX.md** to find any file quickly

3. **Component READMEs are your friends** - Always check the README in the directory you're working in

4. **Don't read everything** - Use this guide to find exactly what you need

5. **Archive is for reference only** - Don't use archived docs for current work

6. **When in doubt, ask** - But check docs first!

---

## 🔄 Keeping Documentation Updated

### When to Update:
- **README.md**: When features change
- **docs/DEVELOPER_GUIDE.md**: When architecture changes
- **.kiro/specs/tasks.md**: When completing tasks
- **docs/IMPLEMENTATION_SUMMARIES.md**: When completing major features
- **Component READMEs**: When component APIs change

### Who Updates:
- **Root docs**: Project lead
- **Lambda docs**: Backend team
- **Frontend docs**: Frontend team
- **Infrastructure docs**: DevOps team
- **Specs**: Product owner + tech lead

---

## 📞 Still Confused?

If you're still not sure which documentation to use:

1. **Start with docs/START_HERE.md** - It has a decision tree
2. **Check docs/DOCUMENTATION_INDEX.md** - Complete file index
3. **Read this file again** - docs/DOCUMENTATION_GUIDE.md
4. **Ask the team** - We're here to help!

---

**Remember:** Documentation is here to help you, not overwhelm you. Use this guide to find exactly what you need, when you need it.

**Last Updated:** March 3, 2026  
**Maintained by:** Project Team
