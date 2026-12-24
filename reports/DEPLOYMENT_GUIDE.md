# Streamlit Dashboard Deployment Guide

**Project:** Causal Inference & Synthetic Control Engine for Algorithmic Pricing

**Deployment preparation date:** 24 December 2026

**Deployment status:** Hosting preparation validated; live deployment pending.

## 1. Hosting Configuration

- Platform: Streamlit Community Cloud.
- Repository: pranalichokhandre6-create/causal-pricing-engine.
- Branch: main.
- Entrypoint: dashboard/app.py.
- Python: 3.12.

Application visibility must follow the internship organization's
authorization and sharing requirements.

## 2. Dashboard Dependencies

The application uses a separate dashboard/requirements.txt file.

| Package | Version |
|---|---|
| Streamlit | 1.68.0 |
| Plotly | 7.2.0 |
| NumPy | 2.4.6 |
| Pandas | 3.1.2 |
| SciPy | 1.15.3 |

The root requirements.txt remains the dependency declaration
for the complete research workflow.

The dashboard-specific environment does not require DoWhy,
EconML or the complete model-training toolchain at runtime.

## 3. Deployment Architecture

The dashboard renders validated analytical outputs committed
to the repository and calculates interactive pricing scenarios
using the existing synthetic data and configuration.

The complete research pipeline is not automatically executed
when a visitor opens or interacts with the dashboard.

The application may display NOT_RUN for local execution status
on a new hosting checkout. This indicates the absence of a local
complete-project execution report, not a failed analytical run.

## 4. Deployment Preparation Validation

| Validation | Result |
|---|---|
| Fresh dashboard-only environment installation | PASS |
| Python dependency consistency | PASS |
| Preliminary Linux wheel resolution | PASS |
| Dashboard navigation | 8/8 |
| Marketplace SCM diagnostics | PASS |
| Extended DML diagnostics | PASS |
| Default and alternative pricing scenarios | PASS |
| Zero-intervention scenario | PASS |
| Category and marketplace filtering | PASS |
| Analytical artifacts preserved | 112/112 |
| Raw datasets preserved | 3/3 |
| Deprecated Streamlit parameters corrected | 42 |
| Runtime exceptions | 0 |
| Streamlit errors | 0 |

The dashboard runtime tests were performed on Windows.
Linux dependency resolution was a preliminary compatibility
check, not a live Linux runtime test.

## 5. Deployment Procedure

1. Open https://share.streamlit.io/.
2. Sign in with the authorized GitHub account.
3. Create an application using the repository and main branch.
4. Set dashboard/app.py as the entrypoint.
5. Select Python 3.12.
6. Configure application visibility according to authorization.
7. Deploy and inspect the cloud build logs.
8. Record the actual deployed URL after successful startup.

Official deployment guidance:

https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

## 6. Live Acceptance Checklist

- [ ] Cloud dependency installation succeeds.
- [ ] Application opens at its deployed URL.
- [ ] All eight navigation sections render correctly.
- [ ] SCM and DML charts display correctly.
- [ ] ATE and CATE outputs are available.
- [ ] Spillover diagnostics are available.
- [ ] What-if pricing controls produce scenario results.
- [ ] Category and marketplace filtering works.
- [ ] Synthetic-data and causal limitations are disclosed.
- [ ] Authorized users can access the application.

## 7. Research and Data Scope

The deployed dashboard uses the synthetic marketplace dataset.

No private external transaction or competitor telemetry data
are included in the deployment.

Actual observed-data acquisition and project-owner scope
confirmation remain outstanding.

## 8. Deployment Result

Live URL: Pending.

Deployment acceptance will be recorded only after the
hosted application has been successfully tested.
