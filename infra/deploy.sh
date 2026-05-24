#!/usr/bin/env bash
# deploy.sh — one-shot AWS deployment for Medical Analyzer
#
# Prerequisites:
#   - AWS CLI v2 configured (aws configure)
#   - Docker running
#   - jq installed (brew install jq / apt install jq)
#
# Usage:
#   ANTHROPIC_API_KEY=sk-ant-... ./infra/deploy.sh
#
# Re-running is safe: each step checks for existing resources.

set -euo pipefail

# ── Config — edit these ──────────────────────────────────────────────────────
APP_NAME="${APP_NAME:-med-report-analyzer}"
AWS_REGION="${AWS_REGION:-us-east-1}"
APPRUNNER_CPU="${APPRUNNER_CPU:-1 vCPU}"
APPRUNNER_MEM="${APPRUNNER_MEM:-2 GB}"

# Derived — all names scoped to the app for easy identification in AWS Console
ECR_REPO="med-report-analyzer-api"
SSM_KEY="/med-report-analyzer/anthropic-api-key"
FRONTEND_BUCKET="med-report-analyzer-ui-$(aws sts get-caller-identity --query Account --output text)"
APPRUNNER_SERVICE="med-report-analyzer-api"
APPRUNNER_ECR_ROLE="MedReportAnalyzerECRAccessRole"
APPRUNNER_INSTANCE_ROLE="MedReportAnalyzerInstanceRole"

ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

echo ""
echo "=== Medical Analyzer — AWS Deploy ==="
echo "  Region:  $AWS_REGION"
echo "  Account: $ACCOUNT_ID"
echo "  App:     $APP_NAME"
echo ""

# ── Step 1: Store ANTHROPIC_API_KEY in SSM Parameter Store ──────────────────
echo "▶ [1/7] SSM Parameter Store..."
if [[ -z "${ANTHROPIC_API_KEY:-}" ]]; then
  echo "  ERROR: ANTHROPIC_API_KEY env var is not set."
  echo "  Run: ANTHROPIC_API_KEY=sk-ant-... ./infra/deploy.sh"
  exit 1
fi

aws ssm put-parameter \
  --name "$SSM_KEY" \
  --value "$ANTHROPIC_API_KEY" \
  --type SecureString \
  --overwrite \
  --region "$AWS_REGION" \
  --description "Anthropic API key for Medical Analyzer" \
  > /dev/null

echo "  ✓ Stored at $SSM_KEY"

# ── Step 2: Create ECR repository ───────────────────────────────────────────
echo "▶ [2/7] ECR repository..."
aws ecr describe-repositories \
  --repository-names "$ECR_REPO" \
  --region "$AWS_REGION" > /dev/null 2>&1 \
|| aws ecr create-repository \
     --repository-name "$ECR_REPO" \
     --region "$AWS_REGION" \
     --image-scanning-configuration scanOnPush=true \
     > /dev/null

ECR_URI=$(aws ecr describe-repositories \
  --repository-names "$ECR_REPO" \
  --region "$AWS_REGION" \
  --query 'repositories[0].repositoryUri' \
  --output text)

echo "  ✓ $ECR_URI"

# ── Step 3: Build & push Docker image ───────────────────────────────────────
echo "▶ [3/7] Docker build & push..."
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(dirname "$SCRIPT_DIR")"

aws ecr get-login-password --region "$AWS_REGION" \
  | docker login --username AWS --password-stdin "$ECR_URI"

docker build \
  --platform linux/amd64 \
  -t "${ECR_REPO}:latest" \
  "$REPO_ROOT/backend"

docker tag "${ECR_REPO}:latest" "${ECR_URI}:latest"
docker push "${ECR_URI}:latest"
echo "  ✓ Pushed ${ECR_URI}:latest"

# ── Step 4: IAM roles for App Runner ────────────────────────────────────────
echo "▶ [4/7] IAM roles..."

# 4a. ECR access role (lets App Runner pull images from private ECR)
if ! aws iam get-role --role-name "$APPRUNNER_ECR_ROLE" > /dev/null 2>&1; then
  aws iam create-role \
    --role-name "$APPRUNNER_ECR_ROLE" \
    --assume-role-policy-document '{
      "Version":"2012-10-17",
      "Statement":[{
        "Effect":"Allow",
        "Principal":{"Service":"build.apprunner.amazonaws.com"},
        "Action":"sts:AssumeRole"
      }]
    }' > /dev/null
  aws iam attach-role-policy \
    --role-name "$APPRUNNER_ECR_ROLE" \
    --policy-arn arn:aws:iam::aws:policy/service-role/AWSAppRunnerServicePolicyForECRAccess
fi
ECR_ROLE_ARN="arn:aws:iam::${ACCOUNT_ID}:role/${APPRUNNER_ECR_ROLE}"

# 4b. Instance role (lets the running container read SSM)
if ! aws iam get-role --role-name "$APPRUNNER_INSTANCE_ROLE" > /dev/null 2>&1; then
  aws iam create-role \
    --role-name "$APPRUNNER_INSTANCE_ROLE" \
    --assume-role-policy-document '{
      "Version":"2012-10-17",
      "Statement":[{
        "Effect":"Allow",
        "Principal":{"Service":"tasks.apprunner.amazonaws.com"},
        "Action":"sts:AssumeRole"
      }]
    }' > /dev/null

  aws iam put-role-policy \
    --role-name "$APPRUNNER_INSTANCE_ROLE" \
    --policy-name "SSMReadAnthropicKey" \
    --policy-document "{
      \"Version\":\"2012-10-17\",
      \"Statement\":[{
        \"Effect\":\"Allow\",
        \"Action\":[\"ssm:GetParameter\",\"ssm:GetParameters\"],
        \"Resource\":\"arn:aws:ssm:${AWS_REGION}:${ACCOUNT_ID}:parameter${SSM_KEY}\"
      },{
        \"Effect\":\"Allow\",
        \"Action\":\"kms:Decrypt\",
        \"Resource\":\"arn:aws:kms:${AWS_REGION}:${ACCOUNT_ID}:key/*\"
      }]
    }"
fi
INSTANCE_ROLE_ARN="arn:aws:iam::${ACCOUNT_ID}:role/${APPRUNNER_INSTANCE_ROLE}"
echo "  ✓ ECR role: $ECR_ROLE_ARN"
echo "  ✓ Instance role: $INSTANCE_ROLE_ARN"

# ── Step 5: Create / update App Runner service ──────────────────────────────
echo "▶ [5/7] App Runner service..."

SSM_ARN="arn:aws:ssm:${AWS_REGION}:${ACCOUNT_ID}:parameter${SSM_KEY}"

SOURCE_CONFIG=$(jq -n \
  --arg img "${ECR_URI}:latest" \
  --arg ecr_role "$ECR_ROLE_ARN" \
  --arg ssm_arn "$SSM_ARN" \
  '{
    ImageRepository: {
      ImageIdentifier: $img,
      ImageConfiguration: {
        Port: "8080",
        RuntimeEnvironmentSecrets: {
          ANTHROPIC_API_KEY: $ssm_arn
        }
      },
      ImageRepositoryType: "ECR"
    },
    AutoDeploymentsEnabled: false,
    AuthenticationConfiguration: {
      AccessRoleArn: $ecr_role
    }
  }')

INSTANCE_CONFIG=$(jq -n \
  --arg cpu "$APPRUNNER_CPU" \
  --arg mem "$APPRUNNER_MEM" \
  --arg role "$INSTANCE_ROLE_ARN" \
  '{Cpu: $cpu, Memory: $mem, InstanceRoleArn: $role}')

HEALTH_CONFIG='{
  "Protocol":"HTTP",
  "Path":"/health",
  "Interval":10,
  "Timeout":5,
  "HealthyThreshold":2,
  "UnhealthyThreshold":3
}'

# Check if service already exists
EXISTING_ARN=$(aws apprunner list-services \
  --region "$AWS_REGION" \
  --query "ServiceSummaryList[?ServiceName=='${APPRUNNER_SERVICE}'].ServiceArn" \
  --output text 2>/dev/null || true)

if [[ -z "$EXISTING_ARN" ]]; then
  SERVICE_ARN=$(aws apprunner create-service \
    --service-name "$APPRUNNER_SERVICE" \
    --source-configuration "$SOURCE_CONFIG" \
    --instance-configuration "$INSTANCE_CONFIG" \
    --health-check-configuration "$HEALTH_CONFIG" \
    --region "$AWS_REGION" \
    --query 'Service.ServiceArn' \
    --output text)
  echo "  ✓ Created — waiting for service to become active..."
else
  SERVICE_ARN="$EXISTING_ARN"
  aws apprunner update-service \
    --service-arn "$SERVICE_ARN" \
    --source-configuration "$SOURCE_CONFIG" \
    --instance-configuration "$INSTANCE_CONFIG" \
    --region "$AWS_REGION" > /dev/null
  echo "  ✓ Updated — waiting for service to become active..."
fi

# Poll until RUNNING
for i in $(seq 1 40); do
  STATUS=$(aws apprunner describe-service \
    --service-arn "$SERVICE_ARN" \
    --region "$AWS_REGION" \
    --query 'Service.Status' \
    --output text)
  [[ "$STATUS" == "RUNNING" ]] && break
  [[ "$STATUS" == "CREATE_FAILED" || "$STATUS" == "UPDATE_FAILED" ]] && \
    { echo "  ERROR: App Runner service status: $STATUS"; exit 1; }
  echo "  ... status: $STATUS (${i}/40)"
  sleep 15
done

APP_RUNNER_URL=$(aws apprunner describe-service \
  --service-arn "$SERVICE_ARN" \
  --region "$AWS_REGION" \
  --query 'Service.ServiceUrl' \
  --output text)

echo "  ✓ App Runner: https://${APP_RUNNER_URL}"

# ── Step 6: S3 bucket + CloudFront distribution ─────────────────────────────
echo "▶ [6/7] S3 + CloudFront..."

# Create bucket (us-east-1 must use a different syntax)
if ! aws s3api head-bucket --bucket "$FRONTEND_BUCKET" 2>/dev/null; then
  if [[ "$AWS_REGION" == "us-east-1" ]]; then
    aws s3api create-bucket --bucket "$FRONTEND_BUCKET" --region "$AWS_REGION" > /dev/null
  else
    aws s3api create-bucket \
      --bucket "$FRONTEND_BUCKET" \
      --region "$AWS_REGION" \
      --create-bucket-configuration LocationConstraint="$AWS_REGION" > /dev/null
  fi
fi

# Block all public access (OAC will grant CloudFront-only access)
aws s3api put-public-access-block \
  --bucket "$FRONTEND_BUCKET" \
  --public-access-block-configuration \
    BlockPublicAcls=true,IgnorePublicAcls=true,RestrictPublicBuckets=true,BlockPublicPolicy=true \
  > /dev/null

# Check for existing CloudFront distribution
DIST_ID=$(aws cloudfront list-distributions \
  --query "DistributionList.Items[?Origins.Items[0].DomainName=='${FRONTEND_BUCKET}.s3.${AWS_REGION}.amazonaws.com'].Id" \
  --output text 2>/dev/null || true)

if [[ -z "$DIST_ID" ]]; then
  # Create OAC
  OAC_ID=$(aws cloudfront create-origin-access-control \
    --origin-access-control-config "{
      \"Name\":\"${APP_NAME}-oac\",
      \"Description\":\"OAC for ${APP_NAME} frontend\",
      \"SigningProtocol\":\"sigv4\",
      \"SigningBehavior\":\"always\",
      \"OriginAccessControlOriginType\":\"s3\"
    }" \
    --query 'OriginAccessControl.Id' \
    --output text)

  DIST_CONFIG=$(jq -n \
    --arg bucket_domain "${FRONTEND_BUCKET}.s3.${AWS_REGION}.amazonaws.com" \
    --arg oac_id "$OAC_ID" \
    '{
      CallerReference: (now | tostring),
      Origins: {
        Quantity: 1,
        Items: [{
          Id: "s3-frontend",
          DomainName: $bucket_domain,
          S3OriginConfig: {OriginAccessIdentity: ""},
          OriginAccessControlId: $oac_id
        }]
      },
      DefaultCacheBehavior: {
        TargetOriginId: "s3-frontend",
        ViewerProtocolPolicy: "redirect-to-https",
        CachePolicyId: "658327ea-f89d-4fab-a63d-7e88639e58f6",
        Compress: true,
        AllowedMethods: {
          Quantity: 2,
          Items: ["HEAD","GET"],
          CachedMethods: {Quantity: 2, Items: ["HEAD","GET"]}
        }
      },
      CustomErrorResponses: {
        Quantity: 2,
        Items: [
          {ErrorCode: 403, ResponseCode: 200, ResponsePagePath: "/index.html", ErrorCachingMinTTL: 0},
          {ErrorCode: 404, ResponseCode: 200, ResponsePagePath: "/index.html", ErrorCachingMinTTL: 0}
        ]
      },
      DefaultRootObject: "index.html",
      Enabled: true,
      HttpVersion: "http2and3",
      Comment: "${APP_NAME} frontend"
    }')

  DIST_OUTPUT=$(aws cloudfront create-distribution \
    --distribution-config "$DIST_CONFIG")
  DIST_ID=$(echo "$DIST_OUTPUT" | jq -r '.Distribution.Id')
  DIST_DOMAIN=$(echo "$DIST_OUTPUT" | jq -r '.Distribution.DomainName')

  # Grant CloudFront OAC access to the bucket
  aws s3api put-bucket-policy \
    --bucket "$FRONTEND_BUCKET" \
    --policy "{
      \"Version\":\"2012-10-17\",
      \"Statement\":[{
        \"Effect\":\"Allow\",
        \"Principal\":{\"Service\":\"cloudfront.amazonaws.com\"},
        \"Action\":\"s3:GetObject\",
        \"Resource\":\"arn:aws:s3:::${FRONTEND_BUCKET}/*\",
        \"Condition\":{\"StringEquals\":{
          \"AWS:SourceArn\":\"arn:aws:cloudfront::${ACCOUNT_ID}:distribution/${DIST_ID}\"
        }}
      }]
    }"

  echo "  ✓ CloudFront distribution created: $DIST_ID"
else
  DIST_DOMAIN=$(aws cloudfront get-distribution \
    --id "$DIST_ID" \
    --query 'Distribution.DomainName' \
    --output text)
  echo "  ✓ CloudFront distribution exists: $DIST_ID"
fi

echo "  ✓ CloudFront domain: https://${DIST_DOMAIN}"

# ── Update App Runner CORS now that we have the CloudFront domain ────────────
echo "  → Updating App Runner CORS for https://${DIST_DOMAIN}..."
UPDATED_SOURCE=$(echo "$SOURCE_CONFIG" | jq \
  --arg cors "https://${DIST_DOMAIN}" \
  '.ImageRepository.ImageConfiguration.RuntimeEnvironmentVariables.CORS_ORIGINS = $cors')

aws apprunner update-service \
  --service-arn "$SERVICE_ARN" \
  --source-configuration "$UPDATED_SOURCE" \
  --region "$AWS_REGION" > /dev/null

# ── Step 7: Build & deploy frontend ─────────────────────────────────────────
echo "▶ [7/7] Build & deploy frontend..."

cd "$REPO_ROOT/frontend"
VITE_API_URL="https://${APP_RUNNER_URL}" npm run build

aws s3 sync dist/ "s3://${FRONTEND_BUCKET}/" \
  --delete \
  --cache-control "public,max-age=31536000,immutable" \
  --exclude "index.html"

# index.html must not be cached so users always get the latest app shell
aws s3 cp dist/index.html "s3://${FRONTEND_BUCKET}/index.html" \
  --cache-control "no-cache,no-store,must-revalidate"

aws cloudfront create-invalidation \
  --distribution-id "$DIST_ID" \
  --paths "/*" > /dev/null

echo "  ✓ Frontend deployed to s3://${FRONTEND_BUCKET}/"
echo ""
echo "══════════════════════════════════════════════"
echo "  Deploy complete!"
echo ""
echo "  Frontend : https://${DIST_DOMAIN}"
echo "  API      : https://${APP_RUNNER_URL}"
echo "  API docs : https://${APP_RUNNER_URL}/docs"
echo ""
echo "  Note: CloudFront may take 10–15 min to fully propagate."
echo "══════════════════════════════════════════════"
