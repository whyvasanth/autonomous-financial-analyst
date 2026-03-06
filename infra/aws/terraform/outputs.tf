output "reports_bucket" {
  value = aws_s3_bucket.reports.bucket
}

output "report_metadata_table" {
  value = aws_dynamodb_table.report_metadata.name
}

output "backend_ecr_repository" {
  value = aws_ecr_repository.backend.repository_url
}

output "frontend_ecr_repository" {
  value = aws_ecr_repository.frontend.repository_url
}
