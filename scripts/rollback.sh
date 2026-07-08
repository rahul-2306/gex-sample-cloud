#!/bin/bash

SERVICE=gex-sample-cloud
REGION=us-central1
REVISION=$1

if [ -z "$REVISION" ]; then
    echo "Usage:"
    echo "./scripts/rollback.sh <revision>"
    exit 1
fi

gcloud run services update-traffic "$SERVICE" \
  --region="$REGION" \
  --to-revisions="$REVISION=100"
