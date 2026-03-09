# 🚀 CodeSaathi Platform - Start Here

**Welcome!** This guide will help you navigate the project quickly.

---

## 📍 You Are Here

```
CodeSaathi/
├── 📄 README.md               ← Project overview
├── 📂 docs/                   ← ALL DOCUMENTATION
│   ├── START_HERE.md         ← You are here!
│   ├── DOCUMENTATION_GUIDE.md ← Explains every doc file
│   ├── DOCUMENTATION_INDEX.md ← Complete file index
│   ├── QUICK_START.md        ← Fast setup
│   ├── SETUP_GUIDE.md        ← Detailed setup
│   ├── COMPLETE_DEPLOYMENT_GUIDE.md ← Full deploy guide
│   ├── DEVELOPER_GUIDE.md    ← Development guide
│   └── TROUBLESHOOTING.md
└── ...
```

---

## ⚡ Quick Navigation

### 🎯 What do you want to do?

#### 0️⃣ Confused About Documentation?
→ Read **[DOCUMENTATION_GUIDE.md](DOCUMENTATION_GUIDE.md)** - Explains every doc file!

#### 1️⃣ Understand the Project
→ Read **[../README.md](../README.md)** (5 min read)

#### 2️⃣ Set Up Development Environment
→ Follow **[QUICK_START.md](QUICK_START.md)** (10 min setup)

#### 3️⃣ Start Developing
→ Read **[DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md)** (30 min read)

#### 4️⃣ Find a Specific File
→ Check **[DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)** (complete index)

#### 5️⃣ Run Tests
```bash
pytest tests/                    # All tests
pytest tests/test_bedrock_properties.py  # Specific test
```

#### 6️⃣ Deploy to AWS
→ Follow **[COMPLETE_DEPLOYMENT_GUIDE.md](COMPLETE_DEPLOYMENT_GUIDE.md)**

#### 7️⃣ Fix Issues
→ Check **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)**

---

## 📂 Key Directories

| Directory | What's Inside | When to Use |
|-----------|---------------|-------------|
| **`lambda/`** | Backend Python services | Backend development |
| **`frontend/`** | React web app | Frontend development |
| **`tests/`** | All test files | Writing/running tests |
| **`infrastructure/`** | AWS configs | Deployment |
| **`demo_data/`** | Sample data | Demos/presentations |
| **`chrome-extension/`** | Browser extension | Extension development |
| **`docs/`** | Consolidated documentation | Reference docs |
| **`archive/`** | Historical documents | Reference only |

---

## 🎓 Learning Path

### For New Developers

1. **Day 1: Understanding**
   - [ ] Read README.md
   - [ ] Review project structure
   - [ ] Understand architecture (DEVELOPER_GUIDE.md)

2. **Day 2: Setup**
   - [ ] Follow QUICK_START.md
   - [ ] Set up development environment
   - [ ] Run tests to verify setup

3. **Day 3: First Contribution**
   - [ ] Pick a task from `.kiro/specs/codesaathi-platform/tasks.md`
   - [ ] Make changes
   - [ ] Write tests
   - [ ] Submit PR

### For Reviewers

1. Check **[../README.md](../README.md)** for current implementation status
2. Review test suite: `pytest tests/ -v`
3. Run tests: `pytest tests/`
4. Review code changes

---

## 🔍 Finding Things

### "Where is the code for...?"

| Feature | Location |
|---------|----------|
| Code explanation | `lambda/code_explainer_service.py` |
| Debugging assistant | `lambda/debug_assistant_service.py` |
| Query parsing | `lambda/hinglish_query_parser.py` |
| Translation | `lambda/translate_client.py` |
| Doc translation | `lambda/handler_translate_docs.py` |
| Authentication | `lambda/authentication_service.py` |
| Web UI | `frontend/src/` |
| Browser extension | `chrome-extension/` |

### "Where is the documentation for...?"

| Topic | Location |
|-------|----------|
| All docs explained | docs/DOCUMENTATION_GUIDE.md |
| Architecture | docs/ARCHITECTURE.md |
| API documentation | docs/API_REFERENCE.md |
| Testing guide | docs/TESTING_GUIDE.md |
| Tests directory | tests/README.md |
| Setup | docs/QUICK_START.md, docs/SETUP_GUIDE.md |
| Development | docs/DEVELOPER_GUIDE.md |
| Deployment | docs/COMPLETE_DEPLOYMENT_GUIDE.md, infrastructure/README.md |
| Troubleshooting | docs/TROUBLESHOOTING.md |

---

## 🆘 Common Questions

### Q: There are too many .md files. Which ones matter?
**A:** Read **[DOCUMENTATION_GUIDE.md](DOCUMENTATION_GUIDE.md)** - it explains EVERY doc file!

Essential docs:
1. ../README.md - Project overview
2. DOCUMENTATION_GUIDE.md - Explains all docs (READ THIS!)
3. QUICK_START.md - Fast setup
4. DEVELOPER_GUIDE.md - Development guide
5. DOCUMENTATION_INDEX.md - Complete file index

Historical documents have been archived to `archive/20260303/`.

### Q: I'm confused about which doc to read
**A:** Read **[DOCUMENTATION_GUIDE.md](DOCUMENTATION_GUIDE.md)** - it has a decision tree and explains the purpose of every single documentation file!

### Q: What's the difference between all these guides?
**A:** See [DOCUMENTATION_GUIDE.md](DOCUMENTATION_GUIDE.md) for detailed explanations. Quick summary:
- **README.md** = Project overview (what is this?)
- **CONTRIBUTING.md** ⭐ NEW = How to contribute (code style, PR process)
- **DOCUMENTATION_GUIDE.md** = Explains all docs (which doc to read?)
- **QUICK_START.md** = Fast setup (get running in 10 min)
- **SETUP_GUIDE.md** = Detailed setup (step-by-step)
- **DEVELOPER_GUIDE.md** = Development guide (how to build features)
- **ARCHITECTURE.md** ⭐ NEW = System architecture (how it's designed)
- **API_REFERENCE.md** ⭐ NEW = API documentation (endpoints, examples)
- **TESTING_GUIDE.md** ⭐ NEW = Testing guide (how to test)
- **DOCUMENTATION_INDEX.md** = File index (where is everything?)
- **IMPLEMENTATION_SUMMARIES.md** = What's been built
- **DEPLOYMENT_CHECKLIST.md** = Pre-deployment checklist
- **TROUBLESHOOTING.md** = Common issues and fixes
- **CHANGELOG.md** ⭐ NEW = Version history
- **LICENSE** ⭐ NEW = MIT License

### Q: Where are the requirements and design docs?
**A:** In `.kiro/specs/codesaathi-platform/`:
- `requirements.md` - What we're building
- `design.md` - How we're building it
- `tasks.md` - Implementation checklist

### Q: How do I check project status?
**A:** Check these files:
- **[../README.md](../README.md)** - Root README has current implementation status
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture overview

---

## 🎯 Next Steps

Choose your path:

### 👨‍💻 Developer
1. Read [DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md)
2. Set up environment: [QUICK_START.md](QUICK_START.md)
3. Pick a task: `.kiro/specs/codesaathi-platform/tasks.md`

### 🧪 Tester
1. Review [IMPLEMENTATION_SUMMARIES.md](IMPLEMENTATION_SUMMARIES.md)
2. Run tests: `pytest tests/`
3. Check coverage: `pytest --cov=lambda`

### 🚀 DevOps
1. Review [../infrastructure/README.md](../infrastructure/README.md)
2. Follow [COMPLETE_DEPLOYMENT_GUIDE.md](COMPLETE_DEPLOYMENT_GUIDE.md)
3. Configure AWS: see [SETUP_GUIDE.md](SETUP_GUIDE.md)

### 📊 Project Manager
1. Check **[../README.md](../README.md)** for implementation status
2. View architecture: [ARCHITECTURE.md](ARCHITECTURE.md)

---

## 📞 Need More Help?

1. **Confused about which doc to read?**
   → Read [DOCUMENTATION_GUIDE.md](DOCUMENTATION_GUIDE.md) - explains EVERYTHING!

2. **Can't find something?**
   → Check [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)

3. **Having issues?**
   → Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

4. **Want to understand architecture?**
   → Read [ARCHITECTURE.md](ARCHITECTURE.md) ⭐ NEW

5. **Need API documentation?**
   → Read [API_REFERENCE.md](API_REFERENCE.md) ⭐ NEW

6. **Want to contribute?**
   → Read [CONTRIBUTING.md](../CONTRIBUTING.md) ⭐ NEW

7. **Need testing guidance?**
   → Read [TESTING_GUIDE.md](TESTING_GUIDE.md) ⭐ NEW

8. **Need to deploy?**
   → Follow [COMPLETE_DEPLOYMENT_GUIDE.md](COMPLETE_DEPLOYMENT_GUIDE.md)

---

## ✨ Pro Tips

- 💡 **Confused about docs?** Read [DOCUMENTATION_GUIDE.md](DOCUMENTATION_GUIDE.md) first!
- 🏗️ **Need architecture info?** Check [ARCHITECTURE.md](ARCHITECTURE.md)
- 🔌 **Working with APIs?** See [API_REFERENCE.md](API_REFERENCE.md)
- 🧪 **Writing tests?** Read [TESTING_GUIDE.md](TESTING_GUIDE.md)
- 🤝 **Contributing code?** Follow [CONTRIBUTING.md](../CONTRIBUTING.md)
- 🔍 Use `Ctrl+F` in DOCUMENTATION_INDEX.md to find any file
- 🧪 All test files are in `../tests/` — see [tests/README.md](../tests/README.md)

---

**Happy Coding! 🎉**

*Last Updated: March 9, 2026*
