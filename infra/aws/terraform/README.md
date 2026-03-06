# AWS Deployment Scaffold

This Terraform scaffold creates core AWS resources to evolve local storage into cloud primitives:

- S3 bucket for archived JSON reports and citation payloads
- DynamoDB table for report metadata and run lookup
- ECR repositories for backend and frontend container images
- CloudWatch log group for centralized logs

## Typical next step

1. Add VPC/networking and ECS Fargate services.
2. Replace `LocalReportStorage` with an S3+DynamoDB storage implementation.
3. Inject runtime environment variables via ECS task definitions.
4. Add IAM policies scoped to S3/DynamoDB/ECR/CloudWatch.
