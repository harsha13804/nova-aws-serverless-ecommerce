# Request flow

1. Browser downloads the static HTML/CSS/JS app from the S3 website endpoint.
2. The browser calls Cognito public APIs for sign-up, email verification, and password sign-in.
3. Public `GET /products` calls API Gateway -> Python products Lambda -> DynamoDB products.
4. Authenticated cart calls API Gateway JWT authorizer -> cart Lambda -> DynamoDB cart.
5. Authenticated `POST /orders` writes a PENDING order, then sends a message to SQS.
6. SQS invokes the Python order processor Lambda. It marks the order PROCESSING and emits `OrderCreated` to EventBridge.
7. EventBridge routes the event to a CloudWatch Logs group. Lambda/API logs and API access logs are retained in CloudWatch; CloudTrail records account/API management activity in S3.

CloudFront and WAF are deliberately absent. The S3 static website endpoint is HTTP-only; use a secure CDN/custom domain and HTTPS/WAF before production.
