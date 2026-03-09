# CloudFront CDN and AWS WAF Setup Guide

This guide explains how to deploy and configure CloudFront CDN and AWS WAF for the CodeSaathi platform.

## Overview

The CloudFront distribution provides:
- Global content delivery with low latency
- HTTPS enforcement for all requests
- Caching for static assets and API responses
- DDoS protection via AWS WAF
- Protection against common web exploits (SQL injection, XSS)

## Architecture

```
User Request
    ↓
CloudFront CDN (with WAF)
    ↓
├── Static Assets → S3 Bucket (Frontend)
└── API Requests → API Gateway → Lambda Functions
```

## Prerequisites

1. AWS CLI configured with appropriate credentials
2. SAM CLI installed
3. Frontend application built and ready to deploy
4. API Gateway already deployed

## Deployment Steps

### 1. Deploy Infrastructure with CloudFront and WAF

```bash
cd infrastructure

# Deploy the stack (includes CloudFront and WAF)
sam deploy --guided

# Or use the deploy script
cd infrastructure/script
./deploy.bat dev  # Windows
./deploy.sh dev   # Linux/Mac
```

### 2. Upload Frontend Assets to S3

After deployment, upload your frontend build to the S3 bucket:

```bash
# Get the frontend bucket name from stack outputs
aws cloudformation describe-stacks \
  --stack-name codesaathi-platform-dev \
  --query 'Stacks[0].Outputs[?OutputKey==`FrontendBucketName`].OutputValue' \
  --output text

# Build the frontend
cd ../frontend
npm run build

# Upload to S3
aws s3 sync dist/ s3://YOUR-FRONTEND-BUCKET-NAME/ --delete
```

### 3. Invalidate CloudFront Cache

After uploading new files, invalidate the CloudFront cache:

```bash
# Get CloudFront distribution ID
aws cloudformation describe-stacks \
  --stack-name codesaathi-platform-dev \
  --query 'Stacks[0].Outputs[?OutputKey==`CloudFrontDistributionId`].OutputValue' \
  --output text

# Create invalidation
aws cloudfront create-invalidation \
  --distribution-id YOUR-DISTRIBUTION-ID \
  --paths "/*"
```

### 4. Get CloudFront URL

```bash
# Get the CloudFront URL
aws cloudformation describe-stacks \
  --stack-name codesaathi-platform-dev \
  --query 'Stacks[0].Outputs[?OutputKey==`CloudFrontDistributionUrl`].OutputValue' \
  --output text
```

## Configuration Details

### CloudFront Cache Behaviors

1. **Default Behavior (Static Assets)**
   - Origin: S3 bucket
   - Cache Policy: 1 day default, 1 year max
   - Compression: Enabled (gzip, brotli)
   - HTTPS: Redirect to HTTPS

2. **API Requests (/api/*)**
   - Origin: API Gateway
   - Cache Policy: No caching (dynamic content)
   - HTTPS: Required
   - Headers forwarded: Authorization, Content-Type

3. **Static Assets (/static/*, /assets/*)**
   - Origin: S3 bucket
   - Cache Policy: Long-term caching
   - Compression: Enabled

### WAF Rules

The Web ACL includes the following rules:

1. **AWS Managed Rules - Common Rule Set**
   - Protects against common web exploits
   - OWASP Top 10 vulnerabilities

2. **AWS Managed Rules - Known Bad Inputs**
   - Blocks requests with known malicious patterns

3. **AWS Managed Rules - SQL Injection**
   - Protects against SQL injection attacks

4. **Rate Limiting**
   - Limit: 2000 requests per 5 minutes per IP
   - Response: 429 (Too Many Requests)

5. **Suspicious User Agents**
   - Blocks common bot/crawler/scanner user agents

6. **Request Body Size Constraint**
   - Maximum: 10 MB
   - Response: 413 (Payload Too Large)

### Custom Domain Setup (Optional)

To use a custom domain with CloudFront:

1. **Request ACM Certificate** (must be in us-east-1 for CloudFront):
```bash
aws acm request-certificate \
  --domain-name yourdomain.com \
  --validation-method DNS \
  --region us-east-1
```

2. **Validate Certificate**:
   - Add DNS records provided by ACM to your domain

3. **Update CloudFront Distribution**:
   - Uncomment the `CloudFrontCertificate` resource in template.yaml
   - Add your domain to `Aliases` in CloudFront distribution
   - Redeploy the stack

4. **Update DNS**:
   - Create CNAME record pointing to CloudFront domain

## Testing

### Run Integration Tests

```bash
# Set environment variables
export CLOUDFRONT_URL=https://d1234567890.cloudfront.net
export API_GATEWAY_URL=https://api-id.execute-api.region.amazonaws.com/dev

# Run tests
cd tests
pytest test_cloudfront_integration.py -v
```

### Manual Testing Checklist

1. **Static Asset Delivery**
   ```bash
   curl -I https://YOUR-CLOUDFRONT-URL/
   # Check for: 200 OK, x-amz-cf-id header, Cache-Control header
   ```

2. **HTTPS Enforcement**
   ```bash
   curl -I http://YOUR-CLOUDFRONT-URL/
   # Should redirect to HTTPS or refuse connection
   ```

3. **API Routing**
   ```bash
   curl -I https://YOUR-CLOUDFRONT-URL/api/health
   # Should route to API Gateway
   ```

4. **WAF Protection**
   ```bash
   # Test SQL injection blocking
   curl "https://YOUR-CLOUDFRONT-URL/api/test?query=' OR '1'='1"
   # Should return 403 Forbidden
   ```

5. **Rate Limiting**
   ```bash
   # Make rapid requests
   for i in {1..100}; do curl -s -o /dev/null -w "%{http_code}\n" https://YOUR-CLOUDFRONT-URL/; done
   # Should eventually return 429 or 403
   ```

## Monitoring

### CloudWatch Metrics

Monitor CloudFront and WAF performance:

1. **CloudFront Metrics**:
   - Requests
   - BytesDownloaded
   - BytesUploaded
   - 4xxErrorRate
   - 5xxErrorRate

2. **WAF Metrics**:
   - AllowedRequests
   - BlockedRequests
   - CountedRequests

### CloudWatch Alarms

The following alarms are configured:

1. **WAF Blocked Requests**: Alerts when >100 requests blocked in 5 minutes
2. **WAF Rate Limit**: Alerts when rate limiting triggered >50 times in 5 minutes

### View WAF Logs

```bash
# View WAF logs in CloudWatch
aws logs tail /aws/wafv2/codesaathi-dev --follow
```

## Cost Optimization

### CloudFront Costs

- **Data Transfer**: ~$0.085/GB (first 10 TB)
- **Requests**: $0.0075 per 10,000 HTTPS requests
- **Price Class**: Using PriceClass_100 (North America + Europe only)

### WAF Costs

- **Web ACL**: $5/month
- **Rules**: $1/month per rule (7 rules = $7/month)
- **Requests**: $0.60 per 1 million requests

**Estimated Monthly Cost**: ~$15-30 for moderate traffic

## Troubleshooting

### Issue: CloudFront returns 403 Forbidden

**Solution**: Check S3 bucket policy allows CloudFront OAI access

```bash
aws s3api get-bucket-policy --bucket YOUR-FRONTEND-BUCKET
```

### Issue: API requests return 502 Bad Gateway

**Solution**: Verify API Gateway origin configuration

```bash
# Check API Gateway is accessible
curl https://YOUR-API-GATEWAY-URL/health
```

### Issue: Cache not working

**Solution**: Check cache policy and invalidate cache

```bash
# Create cache invalidation
aws cloudfront create-invalidation \
  --distribution-id YOUR-DISTRIBUTION-ID \
  --paths "/*"
```

### Issue: WAF blocking legitimate requests

**Solution**: Review WAF logs and adjust rules

```bash
# View blocked requests
aws wafv2 get-sampled-requests \
  --web-acl-arn YOUR-WEB-ACL-ARN \
  --rule-metric-name BlockedRequests \
  --scope CLOUDFRONT \
  --time-window StartTime=1234567890,EndTime=1234567900 \
  --max-items 100
```

## Security Best Practices

1. **Enable CloudFront Access Logs**: Already configured to S3 bucket
2. **Use HTTPS Only**: Configured to redirect HTTP to HTTPS
3. **Enable WAF**: Already attached to distribution
4. **Regular Security Reviews**: Review WAF logs weekly
5. **Keep Rules Updated**: AWS managed rules are auto-updated
6. **Monitor Blocked Requests**: Set up alerts for unusual patterns

## Deployment Automation

### CI/CD Pipeline

Add to your CI/CD pipeline:

```yaml
# Example GitHub Actions workflow
- name: Deploy Frontend to S3
  run: |
    aws s3 sync frontend/dist/ s3://${{ secrets.FRONTEND_BUCKET }}/ --delete
    
- name: Invalidate CloudFront Cache
  run: |
    aws cloudfront create-invalidation \
      --distribution-id ${{ secrets.CLOUDFRONT_DISTRIBUTION_ID }} \
      --paths "/*"
```

## Additional Resources

- [CloudFront Documentation](https://docs.aws.amazon.com/cloudfront/)
- [AWS WAF Documentation](https://docs.aws.amazon.com/waf/)
- [CloudFront Best Practices](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/best-practices.html)
- [WAF Security Automations](https://aws.amazon.com/solutions/implementations/aws-waf-security-automations/)

## Support

For issues or questions:
1. Check CloudWatch Logs: `/aws/wafv2/codesaathi-{environment}`
2. Review CloudFront access logs in S3
3. Check AWS Support Center for service health
