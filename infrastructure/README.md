# CodeSaathi Infrastructure

This directory contains all AWS infrastructure configuration and deployment scripts for the CodeSaathi platform.

## 📁 Directory Structure

```
infrastructure/
├── 📂 Docs/                        # Infrastructure documentation
│   ├── AWS_CONFIGURATION.md        # AWS setup guide
│   ├── SECURITY_CONFIGURATION.md   # Security settings
│   ├── DEPLOYMENT_TESTING_GUIDE.md # Testing deployed infrastructure
│   ├── AMPLIFY_DEPLOYMENT_SUMMARY.md # Frontend deployment
│   └── CLOUDFRONT_WAF_SETUP.md     # CDN and WAF configuration
│
├── 📂 script/                      # Deployment and utility scripts
│   ├── deploy.bat / deploy.sh      # Main deployment scripts
│   ├── validate_deployment.*       # Deployment validation
│   ├── test_deployment.bat         # Infrastructure testing
│   ├── test_api_endpoints.bat      # API endpoint testing
│   ├── checkpoint_17_validation.*  # Security validation
│   ├── configure_amplify_cicd.*    # CI/CD configuration
│   ├── deploy_cloudfront.bat       # CloudFront deployment
│   ├── deploy_frontend.bat         # Frontend deployment
│   └── get_amplify_env_vars.*      # Environment variable extraction
│
├── template.yaml                   # AWS SAM template (main IaC)
├── samconfig.toml                  # SAM CLI configuration
├── api-spec.yaml                   # OpenAPI specification
├── checkpoint_17_validation.py     # Python validation script
└── CodeSaathi_API_Tests.postman_collection.json # API tests
```

## 🚀 Quick Start

### Prerequisites

- AWS CLI configured with credentials
- AWS SAM CLI installed
- Python 3.11+ (for validation scripts)
- Node.js 18+ (for frontend deployment)

### Deploy Infrastructure

**Windows:**
```cmd
cd infrastructure\script
deploy.bat dev us-east-1
```

**Linux/macOS:**
```bash
cd infrastructure/script
chmod +x deploy.sh
./deploy.sh dev us-east-1
```

### Validate Deployment

```bash
cd infrastructure/script
./validate_deployment.sh https://your-deployment-url.amplifyapp.com
```

## 📚 Documentation

### Essential Guides

1. **[AWS Configuration](Docs/AWS_CONFIGURATION.md)** - Complete AWS setup guide
2. **[Security Configuration](Docs/SECURITY_CONFIGURATION.md)** - Security best practices
3. **[Deployment Testing](Docs/DEPLOYMENT_TESTING_GUIDE.md)** - How to test your deployment
4. **[Amplify Deployment](Docs/AMPLIFY_DEPLOYMENT_SUMMARY.md)** - Frontend deployment guide

### Infrastructure Components

The CodeSaathi platform uses the following AWS services:

#### Compute
- **AWS Lambda** - Serverless functions for all backend logic
- **API Gateway** - RESTful API endpoints with rate limiting

#### AI/ML
- **AWS Bedrock** - Claude 3.5 Sonnet for code explanations
- **Amazon Translate** - Multi-language translation (6+ Indian languages)

#### Storage
- **DynamoDB** - NoSQL database (3 tables: users, context, queries)
- **S3** - Object storage for code samples and translations
- **ElastiCache Redis** - Caching layer for performance

#### Security & Networking
- **Cognito** - User authentication and authorization
- **VPC** - Network isolation for Lambda and Redis
- **WAF** - Web Application Firewall with rate limiting
- **CloudFront** - CDN for frontend distribution

#### Monitoring
- **CloudWatch** - Logs and metrics
- **X-Ray** - Distributed tracing

## 🛠️ Available Scripts

### Deployment Scripts

| Script | Purpose | Usage |
|--------|---------|-------|
| `deploy.bat/sh` | Deploy infrastructure | `./deploy.sh dev us-east-1` |
| `deploy_cloudfront.bat` | Deploy CloudFront + WAF | `deploy_cloudfront.bat dev` |
| `deploy_frontend.bat` | Build and deploy frontend | `deploy_frontend.bat dev` |

### Validation Scripts

| Script | Purpose | Usage |
|--------|---------|-------|
| `validate_deployment.*` | Validate Amplify deployment | `./validate_deployment.sh <url>` |
| `test_deployment.bat` | Test infrastructure components | `test_deployment.bat dev` |
| `test_api_endpoints.bat` | Test API endpoints | `test_api_endpoints.bat dev` |
| `checkpoint_17_validation.*` | Security validation | `./checkpoint_17_validation.sh <stack> <env>` |

### Configuration Scripts

| Script | Purpose | Usage |
|--------|---------|-------|
| `configure_amplify_cicd.*` | Setup CI/CD | `./configure_amplify_cicd.sh <app-id>` |
| `get_amplify_env_vars.*` | Extract env variables | `./get_amplify_env_vars.sh` |

## 📋 AWS SAM Template

The `template.yaml` file defines all infrastructure as code:

- Lambda functions (10 functions)
- DynamoDB tables (3 tables)
- S3 buckets (2 buckets)
- ElastiCache cluster
- API Gateway
- Cognito User Pool
- IAM roles and policies
- CloudWatch log groups

### Key Parameters

- `Environment` - Deployment environment (dev/staging/prod)
- `BedrockModelId` - AI model to use
- `CacheNodeType` - Redis instance type
- `EnableXRay` - Enable distributed tracing

## 🔒 Security

All infrastructure follows AWS security best practices:

- ✅ Encryption at rest (DynamoDB, S3)
- ✅ Encryption in transit (TLS/HTTPS)
- ✅ VPC isolation for Lambda and Redis
- ✅ IAM roles with least privilege
- ✅ WAF protection with rate limiting
- ✅ CloudWatch logging enabled

See [SECURITY_CONFIGURATION.md](Docs/SECURITY_CONFIGURATION.md) for details.

## 💰 Cost Estimation

### Development Environment

| Service | Monthly Cost | Notes |
|---------|--------------|-------|
| Lambda | $5-20 | Based on usage |
| DynamoDB | $5-10 | On-demand pricing |
| ElastiCache | $12 | t3.micro instance |
| S3 | $1-5 | Storage + requests |
| Bedrock | Variable | Token-based pricing |
| **Total** | **$25-50** | Scales with usage |

### Production Environment

Costs will scale based on:
- Number of users
- API request volume
- Bedrock token usage
- Cache hit rate

## 🧪 Testing

### Run All Tests

```bash
# Test infrastructure
cd infrastructure/script
./test_deployment.sh dev us-east-1

# Test API endpoints
./test_api_endpoints.sh dev us-east-1

# Validate security
./checkpoint_17_validation.sh codesaathi-platform-dev dev
```

### Integration Tests

```bash
# From project root
pytest tests/test_e2e_integration.py -v
pytest tests/test_deployment_validation.py -v
```

## 🔧 Troubleshooting

### Common Issues

1. **SAM build fails**
   - Ensure Python 3.11+ is installed
   - Check `requirements.txt` in lambda directory

2. **Deployment fails**
   - Verify AWS credentials: `aws sts get-caller-identity`
   - Check SAM CLI version: `sam --version`

3. **Lambda timeout**
   - Increase timeout in `template.yaml`
   - Check CloudWatch logs for errors

4. **Cache connection fails**
   - Verify VPC configuration
   - Check security group rules

### Get Help

- Check [Troubleshooting Guide](../docs/TROUBLESHOOTING.md)
- Review CloudWatch logs
- Run validation scripts

## 📊 Monitoring

### CloudWatch Dashboards

Monitor key metrics:
- Lambda invocations and errors
- API Gateway requests and latency
- DynamoDB read/write capacity
- Cache hit rate
- Bedrock token usage

### Alarms

Set up alarms for:
- Lambda errors > 5%
- API Gateway 5xx errors
- DynamoDB throttling
- High Bedrock costs

## 🔄 CI/CD

### Amplify CI/CD

Configure automatic deployments:

```bash
cd infrastructure/script
./configure_amplify_cicd.sh <app-id> main
```

This sets up:
- Automatic builds on git push
- Pull request previews
- Environment variables
- Build notifications

### GitHub Actions (Optional)

Add `.github/workflows/deploy.yml` for automated deployments on push.

## 📝 Environment Variables

### Required Variables

Extract from deployed stack:

```bash
cd infrastructure/script
./get_amplify_env_vars.sh codesaathi-platform-dev dev
```

This generates:
- `VITE_API_BASE_URL`
- `VITE_COGNITO_USER_POOL_ID`
- `VITE_COGNITO_CLIENT_ID`
- `VITE_COGNITO_REGION`

## 🚀 Deployment Workflow

1. **Setup** - Configure AWS credentials
2. **Build** - Run `sam build`
3. **Deploy** - Run deployment script
4. **Validate** - Run validation scripts
5. **Test** - Run integration tests
6. **Monitor** - Check CloudWatch dashboards

## 📞 Support

For infrastructure issues:
- Check [AWS Configuration Guide](Docs/AWS_CONFIGURATION.md)
- Review [Deployment Testing Guide](Docs/DEPLOYMENT_TESTING_GUIDE.md)
- See [Complete Deployment Guide](../docs/COMPLETE_DEPLOYMENT_GUIDE.md)

---

**Last Updated:** March 9, 2026  
**Maintained By:** CodeSaathi Team
