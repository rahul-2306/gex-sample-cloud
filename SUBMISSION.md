# Round 2 Submission – Secure Cloud Migration


## Project Overview

This submission enhances the Round 1 deployment by improving durability, deployment automation, security, rollback capabilities, and operational monitoring.

The original application successfully ran on Google Cloud Run, but stored its SQLite database on Cloud Run's ephemeral filesystem. Any redeployment or cold start caused all application data to be lost.

The objective of Round 2 was to eliminate this limitation while implementing production-oriented cloud engineering practices.

---

# Architecture

```
                    GitHub
                       │
                       ▼
              GitHub Actions CI/CD
                       │
                       ▼
              Artifact Registry
           (Immutable Image Tags)
                       │
                       ▼
                  Cloud Run
             (Single Instance)
                       │
      ┌────────────────┼────────────────┐
      │                │                │
      ▼                ▼                ▼
Secret Manager    Cloud Storage   Cloud Monitoring
                      │                │
                      ▼                ▼
               SQLite Database    Uptime Checks
```

---

# 1. Data Persistence

## Problem

Cloud Run instances use ephemeral local storage. Any new revision or cold start recreates the filesystem, causing the SQLite database to be lost.

---

## Selected Solution

I selected **Option A – Google Cloud Storage backed SQLite**.

### Implementation

Application startup:

- Downloads the SQLite database from Cloud Storage if it already exists.
- Creates a new database if none exists.

Runtime:

- Uses SQLite normally.

After every successful write:

- Uploads the updated SQLite database back to Cloud Storage.

Cloud Run is configured with:

```
--max-instances=1
```

to guarantee SQLite's single-writer requirement.

---

## Why This Design?

Advantages:

- Very low operational cost
- Minimal code changes
- Simple deployment
- Meets assignment requirements
- Suitable for single-instance applications

Trade-offs:

- Limited horizontal scaling
- Single writer only

For production systems requiring multiple concurrent instances, I would migrate to Cloud SQL (PostgreSQL).

---

## Verification

Persistence was verified using the provided verification utility:

```
round2/persistence_probe.py
```

Result:

```
PASS: persistence works
```

The application successfully retained data after redeployment.

---

# 2. CI/CD Automation

Deployment is fully automated using GitHub Actions.

Workflow:

1. Checkout source
2. Authenticate using Workload Identity Federation
3. Build Docker image
4. Push image to Artifact Registry
5. Deploy Cloud Run

Manual deployment is no longer required.

---

# 3. Immutable Image Tagging

Each deployment builds a Docker image tagged with the Git commit SHA.

Example:

```
gex-sample-cloud:<commit_sha>
```

Cloud Run deploys the immutable image digest from Artifact Registry.

Benefits:

- Traceable deployments
- Reproducible builds
- Reliable rollback
- No dependency on mutable `latest`

---

# 4. Rollback Strategy

Cloud Run revisions provide zero-downtime rollback.

A rollback utility was implemented:

```
scripts/rollback.sh
```

The script redirects traffic to any previous healthy revision.

---

# 5. Deployment Utility

A deployment utility was also created:

```
scripts/deploy.sh
```

This script performs:

- Cloud Build
- Artifact Registry image push
- Cloud Run deployment

Although GitHub Actions performs automatic deployments, the script provides a convenient manual deployment mechanism for development and disaster recovery scenarios.

---

# 6. Secrets Management

Sensitive configuration is managed using Google Secret Manager.

Secrets:

- FLASK_SECRET_KEY
- SYNC_API_KEY
- WEBHOOK_SECRET

The application accesses secrets through a dedicated runtime service account following the principle of least privilege.

---

# 7. Security Improvements

Implemented security controls include:

- Secret Manager integration
- Dedicated runtime service account
- Dedicated GitHub Actions deployment service account
- Workload Identity Federation
- HTTPS-only deployment
- Cloud Armor Security Policy

Cloud Armor configuration:

- SQL Injection WAF
- IP rate limiting
- HTTP 429 throttling

---

# 8. Observability

Operational monitoring includes:

- Cloud Logging
- Cloud Monitoring
- Health endpoint

```
/api/health
```

A Google Cloud Monitoring uptime check polls the service every 60 seconds.

---

# 9. Cloud Resources Used

- Cloud Run
- Artifact Registry
- Cloud Storage
- Secret Manager
- Cloud Armor
- Cloud Monitoring
- Cloud Logging
- GitHub Actions
- Workload Identity Federation

---

# Repository Enhancements

Files added during Round 2:

```
.github/workflows/deploy.yml
Dockerfile
app/storage.py
scripts/deploy.sh
scripts/rollback.sh
```

---

# Evidence

The following screenshots demonstrate the completed implementation.

| Screenshot | Description |
|------------|-------------|
| repository.png | Repository structure |
| github-actions.png | Successful CI/CD pipeline |
| workflow-details.png | GitHub Actions deployment steps |
| cloud-run-service.png | Cloud Run service configuration |
| revisions.png | Cloud Run revision history |
| artifact-registry.png | Immutable image stored in Artifact Registry |
| persistence-pass.png | Successful persistence verification |
| storage.png | Cloud Storage database |
| cloud-armor.png | Cloud Armor security policy |
| uptime-check.png | Cloud Monitoring uptime check |
| secret-manager.png | Secret Manager configuration |
| health-endpoint.png | Health endpoint response |
| dashboards.png | Running application dashboard |
| git-history.png | Git commit history |
| project-structure.png | Local project structure |

---

# Lessons Learned

This project provided practical experience with:

- Designing around Cloud Run's ephemeral filesystem
- Implementing durable storage for stateful applications
- Building automated CI/CD pipelines
- Using immutable container image versions
- Implementing secure secret management
- Applying least-privilege IAM
- Configuring Cloud Armor security policies
- Monitoring production workloads with Cloud Monitoring
- Implementing reliable rollback strategies

---

# Future Improvements

For a production-scale deployment, I would further enhance the platform by:

- Migrating SQLite to Cloud SQL (PostgreSQL)
- Attaching Cloud Armor through an External HTTPS Load Balancer
- Managing infrastructure using Terraform
- Implementing Blue/Green or Canary deployments
- Creating custom Cloud Monitoring dashboards
- Configuring automated alerting and notification channels
- Scheduling automated database backups and retention policies

---

# Conclusion

Round 2 successfully transformed the application from a basic Cloud Run deployment into a production-oriented cloud service.

Key improvements include:

- Durable data persistence
- Automated CI/CD
- Immutable deployments
- Rollback capability
- Managed secrets
- Enhanced security
- Operational monitoring

The solution satisfies the Round 2 requirements while following modern Google Cloud engineering best practices.
