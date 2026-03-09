<div align="center">

# 🎓 CodeSaathi Platform

### *Your AI-Powered Multilingual Coding Companion*

**Empowering 60M+ Indian Engineering Students to Learn, Debug, and Excel in Programming**

[![AWS](https://img.shields.io/badge/AWS-Cloud%20Native-FF9900?style=for-the-badge&logo=amazon-aws&logoColor=white)](https://aws.amazon.com/)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://reactjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![License](https://img.shields.io/badge/License-Apache%202.0-green?style=for-the-badge)](LICENSE.md)

[🚀 Quick Start](#-quick-start) • [📚 Documentation](#-documentation) • [✨ Features](#-features) • [🏗️ Architecture](#️-architecture) • [🤝 Contributing](#-contributing)

---

### 📍 **New to CodeSaathi?**

**Start Here:** [docs/START_HERE.md](docs/START_HERE.md) | **Find Anything:** [docs/DOCUMENTATION_INDEX.md](docs/DOCUMENTATION_INDEX.md)

---

</div>

## 🌟 What is CodeSaathi?

CodeSaathi (meaning "Coding Companion" in Hindi) is a **serverless, cloud-native AI platform** that breaks down language barriers in programming education. Built specifically for Indian engineering students, it provides:

- 🌐 **Code explanations in 6+ Indian languages** (Hindi, Tamil, Telugu, Bengali, Marathi, Gujarati)
- 🐛 **Interactive debugging assistance** with native language support
- 💬 **Hinglish query support** for code-switched conversations
- 📚 **Real-time documentation translation** via Chrome extension
- 🎓 **Personalized learning paths** powered by AI
- 🎤 **Mock interview preparation** with progressive difficulty
- 🔍 **Code review assistance** with best practices

<div align="center">

### 🎯 **Mission**

*Making programming education accessible to every Indian student, regardless of their English proficiency*

</div>

---

## ✨ Features

<table>
<tr>
<td width="50%">

### 🌐 Multilingual Code Explanations
Get complex code explained in your native language with:
- Line-by-line breakdowns
- Complexity analysis
- Best practice suggestions
- Interactive examples

</td>
<td width="50%">

### 🐛 Smart Debugging Assistant
Debug errors faster with:
- Error explanation in native language
- Step-by-step solutions
- Code correction suggestions
- Prevention tips

</td>
</tr>
<tr>
<td width="50%">

### 💬 Hinglish Query Support
Ask questions naturally:
- "Array me duplicate kaise remove kare?"
- Code-switched language understanding
- Intent extraction
- Contextual code generation

</td>
<td width="50%">

### 📚 Documentation Translator
Chrome extension that:
- Translates technical docs in real-time
- Preserves code blocks perfectly
- Works on MDN, W3Schools, Stack Overflow
- 24-hour smart caching

</td>
</tr>
<tr>
<td width="50%">

### 🎓 Personalized Learning Paths
AI-generated curriculum based on:
- Your skill level
- Learning goals
- Progress tracking
- Adaptive difficulty

</td>
<td width="50%">

### 🎤 Interview Preparation Bot
Practice technical interviews with:
- Progressive difficulty (easy → hard)
- Contextual hints
- Detailed performance feedback
- Company-specific scenarios

</td>
</tr>
</table>

---

## 🏗️ Architecture

<div align="center">

```mermaid
graph TB
    A["Client: Web App / Chrome Extension"] --> B[CloudFront CDN + WAF]
    B --> C[API Gateway]
    C --> D[Lambda Functions]
    D --> E[AWS Bedrock<br/>Claude 3.5 Sonnet]
    D --> F[Amazon Translate<br/>6+ Languages]
    D --> G[ElastiCache Redis<br/>Smart Caching]
    D --> H[DynamoDB<br/>3 Tables]
    D --> I[S3 Buckets<br/>Code Samples]
    
    style A fill:#61DAFB,stroke:#333,stroke-width:2px,color:#000
    style B fill:#FF9900,stroke:#333,stroke-width:2px,color:#fff
    style C fill:#FF9900,stroke:#333,stroke-width:2px,color:#fff
    style D fill:#FF9900,stroke:#333,stroke-width:2px,color:#fff
    style E fill:#8B5CF6,stroke:#333,stroke-width:2px,color:#fff
    style F fill:#3B82F6,stroke:#333,stroke-width:2px,color:#fff
    style G fill:#DC2626,stroke:#333,stroke-width:2px,color:#fff
    style H fill:#2563EB,stroke:#333,stroke-width:2px,color:#fff
    style I fill:#10B981,stroke:#333,stroke-width:2px,color:#fff
```

</div>

### 🛠️ Technology Stack

<table>
<tr>
<td width="33%" align="center">

#### **Backend**
![AWS Lambda](https://img.shields.io/badge/AWS_Lambda-Python_3.11-FF9900?style=flat-square&logo=aws-lambda)  
![Bedrock](https://img.shields.io/badge/AWS_Bedrock-Claude_3.5-8B5CF6?style=flat-square)  
![DynamoDB](https://img.shields.io/badge/DynamoDB-NoSQL-2563EB?style=flat-square&logo=amazon-dynamodb)  
![Redis](https://img.shields.io/badge/ElastiCache-Redis-DC2626?style=flat-square&logo=redis)

</td>
<td width="33%" align="center">

#### **Frontend**
![React](https://img.shields.io/badge/React-18-61DAFB?style=flat-square&logo=react)  
![TypeScript](https://img.shields.io/badge/TypeScript-5.0-3178C6?style=flat-square&logo=typescript)  
![Vite](https://img.shields.io/badge/Vite-Build-646CFF?style=flat-square&logo=vite)  
![Amplify](https://img.shields.io/badge/AWS_Amplify-Hosting-FF9900?style=flat-square)

</td>
<td width="33%" align="center">

#### **Infrastructure**
![SAM](https://img.shields.io/badge/AWS_SAM-IaC-FF9900?style=flat-square)  
![CloudWatch](https://img.shields.io/badge/CloudWatch-Monitoring-FF9900?style=flat-square)  
![X-Ray](https://img.shields.io/badge/X--Ray-Tracing-FF9900?style=flat-square)  
![WAF](https://img.shields.io/badge/AWS_WAF-Security-FF9900?style=flat-square)

</td>
</tr>
</table>

---

## 🚀 Quick Start

<details open>
<summary><b>📦 Prerequisites</b></summary>

- **Python 3.11+** - [Download](https://www.python.org/downloads/)
- **Node.js 18+** - [Download](https://nodejs.org/)
- **AWS Account** - [Sign Up](https://aws.amazon.com/)
- **AWS CLI** - [Install Guide](https://aws.amazon.com/cli/)
- **AWS SAM CLI** - [Install Guide](https://docs.aws.amazon.com/serverless-application-model/)

</details>

<details>
<summary><b>⚡ Fast Setup (10 minutes)</b></summary>

### Windows
```cmd
# 1. Clone the repository
git clone https://github.com/yourusername/codesaathi-platform.git
cd codesaathi-platform

# 2. Run setup script
script/setup.bat

# 3. Configure AWS credentials
aws configure

# 4. Deploy infrastructure
cd infrastructure/script
deploy.bat dev us-east-1
```

### Linux/macOS
```bash
# 1. Clone the repository
git clone https://github.com/yourusername/codesaathi-platform.git
cd codesaathi-platform

# 2. Run setup script
chmod +x script/setup.sh
./script/setup.sh

# 3. Configure AWS credentials
aws configure

# 4. Deploy infrastructure
cd infrastructure/script
chmod +x deploy.sh
./deploy.sh dev us-east-1
```

**📖 Detailed Setup:** See [docs/QUICK_START.md](docs/QUICK_START.md) or [docs/SETUP_GUIDE.md](docs/SETUP_GUIDE.md)

</details>

---

## 📚 Documentation

<div align="center">

### 📖 **Complete Documentation Hub**

All documentation is organized in the [`docs/`](docs/) directory

</div>

<table>
<tr>
<td width="50%">

### 🚀 **Getting Started**
- [📍 START HERE](docs/START_HERE.md) - Navigation guide
- [🚀 Complete Deployment](docs/COMPLETE_DEPLOYMENT_GUIDE.md) - Day 0 to live ⭐
- [⚡ Quick Start](docs/QUICK_START.md) - 10-minute setup
- [📝 Setup Guide](docs/SETUP_GUIDE.md) - Detailed instructions
- [🤝 Contributing](CONTRIBUTING.md) - How to contribute ⭐

</td>
<td width="50%">

### 👨‍💻 **Development**
- [💻 Developer Guide](docs/DEVELOPER_GUIDE.md) - Complete dev guide
- [🏗️ Architecture](docs/ARCHITECTURE.md) - System design ⭐
- [📋 API Reference](docs/API_REFERENCE.md) - API docs ⭐
- [🧪 Testing Guide](docs/TESTING_GUIDE.md) - Testing standards ⭐

</td>
</tr>
<tr>
<td width="50%">

### 🚀 **Deployment & Operations**
- [✅ Complete Deployment Guide](docs/COMPLETE_DEPLOYMENT_GUIDE.md)
- [🏗️ Infrastructure Guide](infrastructure/README.md)
- [🔧 Troubleshooting](docs/TROUBLESHOOTING.md)

</td>
<td width="50%">

### 📊 **Reference**
- [📇 Documentation Index](docs/DOCUMENTATION_INDEX.md) - Find anything
- [📜 Changelog](CHANGELOG.md) - Version history ⭐
- [📄 License](LICENSE.md) - Apache 2.0 License ⭐
- [📋 Requirements](.kiro/specs/codesaathi-platform/requirements.md)
- [✅ Tasks](.kiro/specs/codesaathi-platform/tasks.md)

</td>
</tr>
</table>

---

## 💰 Cost Optimization

<div align="center">

### 📊 **Expected Monthly Costs (Dev Environment)**

| Service | Cost | Notes |
|---------|------|-------|
| DynamoDB | $5-10 | On-demand pricing |
| ElastiCache | $12 | t3.micro instance |
| Lambda | $5-20 | Based on usage |
| S3 | $1-5 | Storage + requests |
| Bedrock | Variable | Token-based |
| **Total** | **$25-50** | Scales with usage |

</div>

**💡 Optimization Strategies:**
- Smart model routing (Claude Haiku for simple queries, Sonnet for complex)
- 40-50% cache hit rate with Redis
- Efficient prompt engineering
- Request batching

---

## 🔒 Security

- ✅ **Encryption** at rest (DynamoDB, S3) and in transit (TLS/HTTPS)
- ✅ **VPC isolation** for Lambda and Redis
- ✅ **IAM roles** with least privilege
- ✅ **Cognito JWT** authentication
- ✅ **AWS WAF** protection with rate limiting
- ✅ **CloudWatch** logging and monitoring

**📖 Security Details:** [infrastructure/Docs/SECURITY_CONFIGURATION.md](infrastructure/Docs/SECURITY_CONFIGURATION.md)

---

## 📊 Project Status

<div align="center">

### 🎯 **Current Phase: Core Services Complete — Pending Production Deployment**

![Progress](https://img.shields.io/badge/Progress-All_Core_Services_Implemented-success?style=for-the-badge)
![Tests](https://img.shields.io/badge/Tests-28+_Test_Files-brightgreen?style=for-the-badge)
![Properties](https://img.shields.io/badge/Properties-46_Validated-blue?style=for-the-badge)

</div>

<table>
<tr>
<td width="50%">

### ✅ **Completed**
- ✅ Infrastructure setup (AWS SAM)
- ✅ Core service clients (Bedrock, Translate, DynamoDB, Cache)
- ✅ Property-based testing framework (46 properties)
- ✅ Frontend React application
- ✅ Chrome extension for docs translation
- ✅ Interview preparation bot
- ✅ Code review service
- ✅ Learning path engine
- ✅ API Gateway integration
- ✅ Authentication service (Cognito)
- ✅ `/translate-docs` endpoint implemented

</td>
<td width="50%">

### ⏳ **In Progress**
- ⏳ Production deployment
- ⏳ Monitoring and alerting setup
- ⏳ Performance optimization
- ⏳ Interview Bot frontend UI
- ⏳ VS Code extension (planned)

</td>
</tr>
</table>



## 🌍 Supported Languages

<div align="center">

| Language | Code | Native Name | Speakers |
|----------|------|-------------|----------|
| Hindi | `hi` | हिन्दी | 600M+ |
| Tamil | `ta` | தமிழ் | 80M+ |
| Telugu | `te` | తెలుగు | 80M+ |
| Bengali | `bn` | বাংলা | 265M+ |
| Marathi | `mr` | मराठी | 83M+ |
| Gujarati | `gu` | ગુજરાતી | 60M+ |
| English | `en` | English | Universal |

**Total Reach Expected:** 1.1B+ speakers across India

</div>

---

## 🤝 Contributing

We welcome contributions! CodeSaathi is built for Indian students, by developers who care about education accessibility.

### 🌟 **How to Contribute**

1. Read [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines
2. Fork the repository
3. Create a feature branch (`git checkout -b feature/amazing-feature`)
4. Write tests for new features ([Testing Guide](docs/TESTING_GUIDE.md))
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

### 🐛 **Found a Bug?**

- Check [existing issues](https://github.com/yourusername/codesaathi-platform/issues)
- Create a [new issue](https://github.com/yourusername/codesaathi-platform/issues/new) with details

### 💡 **Have an Idea?**

- Open a [feature request](https://github.com/yourusername/codesaathi-platform/issues/new)
- Join our discussions

---

## 📜 License

This project is licensed under the **Apache License 2.0** - see the [LICENSE.md](LICENSE.md) file for details.

### 🙏 **Acknowledgments**

- Built with ❤️ for Indian engineering students
- Powered by AWS and Anthropic Claude
- Inspired by the need for accessible programming education
- Part of the AI for Bharat Hackathon

---

## 📞 Support & Community

<div align="center">

[![Documentation](https://img.shields.io/badge/📚-Documentation-blue?style=for-the-badge)](docs/)
[![Issues](https://img.shields.io/badge/🐛-Report_Bug-red?style=for-the-badge)](https://github.com/yourusername/codesaathi-platform/issues)
[![Discussions](https://img.shields.io/badge/💬-Discussions-green?style=for-the-badge)](https://github.com/yourusername/codesaathi-platform/discussions)

**If CodeSaathi helps you or your students, please ⭐ star this repository!**

</div>

---

## 🗺️ Roadmap

<details>
<summary><b>🔮 Future Enhancements</b></summary>

### Phase 1: MVP (Current)
- ✅ Core multilingual features
- ✅ Property-based testing
- ✅ Chrome extension
- ⏳ Production deployment

### Phase 2: Enhancement
- 📱 Mobile applications (iOS/Android)
- ✅ VS Code extension
- 🎥 Video tutorials in Indian languages
- 🏆 Gamification and achievements
- 👥 Peer learning features

### Phase 3: Scale
- 🌐 More Indian languages (Kannada, Malayalam, Punjabi)
- 🎓 University partnerships
- 📊 Advanced analytics
- 🤖 AI tutor improvements
- 🌍 International expansion

### Phase 4: Ecosystem
- 🏢 Enterprise features
- 📚 Course marketplace
- 👨‍🏫 Mentor matching
- 🏅 Certification programs
- 🤝 Industry partnerships

</details>

---

<div align="center">

## 🎓 Built for Students, By Developers Who Care

### *Making Programming Education Accessible to Every Indian Student*

---

**CodeSaathi** • Empowering the next generation of Indian developers

[⬆ Back to Top](#-codesaathi-platform)

---

**Last Updated:** March 9, 2026 | **Version:** 1.0.0 | **Status:** Active Development

</div>
