# ─── PrimeAlpha Securities – DynamoDB Tables ──────────────────────────────────
# Run: terraform init && terraform apply
# Region matches eu-west-2

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "eu-west-2"
}

locals {
  billing_mode = "PAY_PER_REQUEST"   # On-demand – no capacity planning needed
  tags = {
    Project     = "PrimeAlphaSecurities"
    Environment = var.environment
  }
}

variable "environment" {
  description = "Environment (production / staging)"
  default     = "production"
}

# ── Investors ─────────────────────────────────────────────────────────────────
resource "aws_dynamodb_table" "investors" {
  name         = "primealpha_investors"
  billing_mode = local.billing_mode
  hash_key     = "investor_id"

  attribute { name = "investor_id" type = "S" }
  attribute { name = "email"       type = "S" }

  global_secondary_index {
    name            = "email-index"
    hash_key        = "email"
    projection_type = "ALL"
  }

  tags = local.tags
}

# ── Portfolios ────────────────────────────────────────────────────────────────
resource "aws_dynamodb_table" "portfolios" {
  name         = "primealpha_portfolios"
  billing_mode = local.billing_mode
  hash_key     = "investor_id"

  attribute { name = "investor_id" type = "S" }

  tags = local.tags
}

# ── Documents ─────────────────────────────────────────────────────────────────
resource "aws_dynamodb_table" "documents" {
  name         = "primealpha_documents"
  billing_mode = local.billing_mode
  hash_key     = "document_id"

  attribute { name = "document_id"  type = "S" }
  attribute { name = "investor_id"  type = "S" }

  global_secondary_index {
    name            = "investor-index"
    hash_key        = "investor_id"
    projection_type = "ALL"
  }

  tags = local.tags
}

# ── Workers ───────────────────────────────────────────────────────────────────
resource "aws_dynamodb_table" "workers" {
  name         = "primealpha_workers"
  billing_mode = local.billing_mode
  hash_key     = "worker_id"

  attribute { name = "worker_id" type = "S" }
  attribute { name = "email"     type = "S" }

  global_secondary_index {
    name            = "email-index"
    hash_key        = "email"
    projection_type = "ALL"
  }

  tags = local.tags
}

# ── Calendar ──────────────────────────────────────────────────────────────────
resource "aws_dynamodb_table" "calendar" {
  name         = "primealpha_calendar"
  billing_mode = local.billing_mode
  hash_key     = "event_id"

  attribute { name = "event_id" type = "S" }

  tags = local.tags
}

# ── Private Equity Companies ──────────────────────────────────────────────────
resource "aws_dynamodb_table" "pe_companies" {
  name         = "primealpha_pe_companies"
  billing_mode = local.billing_mode
  hash_key     = "company_id"

  attribute { name = "company_id" type = "S" }

  tags = local.tags
}

# ── Credit Applications ───────────────────────────────────────────────────────
resource "aws_dynamodb_table" "credit_applications" {
  name         = "primealpha_credit_applications"
  billing_mode = local.billing_mode
  hash_key     = "application_id"

  attribute { name = "application_id" type = "S" }

  tags = local.tags
}

# ── Real Estate ───────────────────────────────────────────────────────────────
resource "aws_dynamodb_table" "real_estate" {
  name         = "primealpha_real_estate"
  billing_mode = local.billing_mode
  hash_key     = "property_id"

  attribute { name = "property_id" type = "S" }

  tags = local.tags
}

# ── Articles ──────────────────────────────────────────────────────────────────
resource "aws_dynamodb_table" "articles" {
  name         = "primealpha_articles"
  billing_mode = local.billing_mode
  hash_key     = "article_id"

  attribute { name = "article_id" type = "S" }

  tags = local.tags
}

# ── Enquiries ─────────────────────────────────────────────────────────────────
resource "aws_dynamodb_table" "enquiries" {
  name         = "primealpha_enquiries"
  billing_mode = local.billing_mode
  hash_key     = "enquiry_id"

  attribute { name = "enquiry_id" type = "S" }

  tags = local.tags
}

# ── Outputs ───────────────────────────────────────────────────────────────────
output "table_names" {
  value = {
    investors            = aws_dynamodb_table.investors.name
    portfolios           = aws_dynamodb_table.portfolios.name
    documents            = aws_dynamodb_table.documents.name
    workers              = aws_dynamodb_table.workers.name
    calendar             = aws_dynamodb_table.calendar.name
    pe_companies         = aws_dynamodb_table.pe_companies.name
    credit_applications  = aws_dynamodb_table.credit_applications.name
    real_estate          = aws_dynamodb_table.real_estate.name
    articles             = aws_dynamodb_table.articles.name
    enquiries            = aws_dynamodb_table.enquiries.name
  }
}
