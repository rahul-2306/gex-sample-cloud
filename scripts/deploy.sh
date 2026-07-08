#!/bin/bash

set -e

PROJECT_ID="gex-sample-rahul"
REGION="us-central1"
REPOSITORY="gex-sample-repo"
SERVICE="gex-sample-cloud"
IMAGE="gex-sample-cloud"

IMAGE_URI="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPOSITORY}/${IMAGE}:latest"

echo "=========================================="
echo "Building Docker image..."
echo "=========================================="

gcloud builds submit --tag "${IMAGE_URI}"

echo ""
echo "=========================================="
echo "Deploying to Cloud Run..."
echo "=========================================="

gcloud run deploy "${SERVICE}" \
  --region="${REGION}" \
  --image="${IMAGE_URI}" \
  --service-account="gex-runtime-sa@${PROJECT_ID}.iam.gserviceaccount.com" \
  --max-instances=1 \
  --set-env-vars=DB_BUCKET=gex-sample-rahul-gex-db,DB_OBJECT=sample.db \
  --set-secrets=SYNC_API_KEY=SYNC_API_KEY:latest,FLASK_SECRET_KEY=FLASK_SECRET_KEY:latest,WEBHOOK_SECRET=WEBHOOK_SECRET:latest

echo ""
echo "=========================================="
echo "Deployment Complete"
echo "=========================================="
