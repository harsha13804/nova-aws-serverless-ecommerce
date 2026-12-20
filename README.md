# NOVA Serverless E-Commerce (AWS + Terraform)

A small serverless e-commerce starter based on the supplied architecture. It deploys:
- S3 static website hosting for the HTML/CSS/JavaScript frontend
- Amazon Cognito user pool and app client for sign-up/sign-in
- API Gateway HTTP API with Cognito JWT authorization
- Python AWS Lambda functions for products, cart, orders, and async order processing
- DynamoDB tables: products, cart, orders
- SQS order queue with a dead-letter queue
- EventBridge custom event bus and rule
- CloudWatch log groups and a CloudTrail management-events trail

**Intentionally omitted:** CloudFront and AWS WAF. The S3 website endpoint is used directly.
Default region is `ap-south-1` (Mumbai); change `aws_region` in `terraform/terraform.tfvars` if desired.

## Important cost/security notes
- This is a learning/demo deployment, not a production-ready storefront.
- AWS Free Tier eligibility and quotas vary by account age, region, and date. S3, API Gateway, Cognito, DynamoDB, SQS, CloudWatch, CloudTrail, and data transfer can incur charges.
- Without CloudFront/WAF, the website has no CDN edge caching or WAF protection. S3 static website hosting is public by design.
- The demo API uses Cognito JWT authorization. Product reads are public; cart and order routes require a valid Cognito access token.
- The frontend stores tokens in `sessionStorage` for this demo. Do not treat this as a hardened production authentication implementation.
- Terraform creates a public-read S3 bucket policy for website assets. Do not put secrets or private files in that bucket.
- CloudTrail writes to a dedicated S3 bucket. Review retention and cost before leaving the stack running.

## Prerequisites
- Terraform >= 1.5
- AWS CLI configured with credentials (`aws configure` or environment credentials)
- Python 3.11 (for local syntax checks; Lambda runtime is Python 3.11)

## Deploy

1. Copy `terraform/terraform.tfvars.example` to `terraform/terraform.tfvars`.
2. Set a globally unique `project_name` and `cognito_domain_prefix`.
3. From the project root:

```bash
cd terraform
terraform init
terraform fmt -recursive
terraform validate
terraform plan
terraform apply
```

4. After apply, get outputs:

```bash
terraform output
```

5. From the project root, run `python configure_frontend.py` to populate the frontend settings. Then run `terraform apply` again from `terraform/` so S3 receives the configured app. Open `frontend_url`, sign up, confirm the email code, sign in, browse products, add to cart, and place an order.

Terraform uploads the frontend files to S3 and packages Python handlers from `backend/`.

## Test the API
The API base URL is the `api_url` output. Routes:
- `GET /products` — public
- `GET /cart` — authenticated
- `POST /cart` — authenticated, JSON `{ "productId": "p-100", "quantity": 1 }`
- `POST /orders` — authenticated, JSON `{}` (creates an order from current cart)

Pass the Cognito **access token** in `Authorization: Bearer <token>` for protected routes.

## Destroy
From `terraform/`:

```bash
terraform destroy
```

The CloudTrail and website buckets are configured for safe cleanup of objects created by this stack. If bucket deletion is blocked by retained objects or account-level policies, empty the named bucket and retry.
