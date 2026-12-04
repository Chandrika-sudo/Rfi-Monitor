# InfraTrack – RFI and Road Progress Monitoring

InfraTrack is a web application for managing road construction inspections and tracking layer-wise progress. It allows contractors to raise Requests for Inspection (RFIs), engineers to inspect and approve work, and project managers to monitor construction progress against monthly plans.

The system enforces construction layer dependencies, prevents overlapping inspection requests and calculates actual progress directly from approved RFIs.

Developed for Assignment 4 of the Rodic Full Stack Developer Case Study.

**Selected Variant: D – Minimum RFI Length.** Variants A, B and C are not enabled.

## Variant D

An RFI must cover at least 100 metres, including Embankment. A shorter original request is allowed only when it fills the entire gap between approved stretches of the same package and layer. For example, approvals on 12+000–12+200 and 12+250–12+450 allow the complete 50 m request 12+200–12+250; 12+210–12+240 does not qualify. Submitted or inspected work cannot provide approved boundaries. Approved portions of partial decisions can.

The backend enforces this rule on submission under the existing package lock. Short drafts may be saved and edited. Coverage, overlap, roles, package access, state and version checks still apply. The minimum is defined once on the server and exposed through auth/me for form guidance. Invalid short submissions return HTTP 400 with code `minimum_length`, requested length and minimum length. No database migration is required.

Engineer-approved subranges have no minimum size. **Implementation assumption:** an existing correction revision may resubmit its exact original rejected range even below 100 m, so partial approval cannot strand mandatory repairs. This correction exception is additional to the assignment's stated gap exception. The server checks the inspected parent decision and exact rejected range; ordinary new RFIs cannot claim it, and clients cannot supply correction identity fields. Existing submitted records are not retrospectively invalidated.

## Tech Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite, Tailwind CSS |
| Backend | Python, Django, Django REST Framework |
| Database | PostgreSQL |
| Authentication | JWT |
| Data Visualization | Recharts, SVG |
| Testing | Pytest, Vitest, Playwright |
| Deployment | Docker Compose, Nginx, Gunicorn |
| API Documentation | Swagger/OpenAPI |

React provides a reusable component structure for the dashboards and interactive chainage view. Django handles authentication, permissions and business logic, while PostgreSQL provides range constraints and transactional locking for maintaining data integrity.

## Getting Started

### Prerequisites

- Docker Desktop with Docker Compose
- Git

### Run the Application

Clone the repository and navigate to the project directory.

Create the environment file:

```powershell
Copy-Item .env.example .env
```

For Linux or macOS:

```bash
cp .env.example .env
```

Start the application:

```bash
docker compose up --build -d
```

Database migrations and sample data are loaded automatically. Existing data is preserved across restarts.

### Application URLs

| Service | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000/api/v1/ |
| Swagger | http://localhost:8000/api/docs/ |

No separate Python, Node.js or PostgreSQL installation is required when running through Docker.

## Demo Accounts

All demo accounts use the default password `RoadDemo!2026`.

| Username | Role |
|---|---|
| contractor | Contractor |
| contractor2 | Contractor |
| engineer1 | Engineer |
| engineer2 | Engineer |
| manager | Project Manager |
| admin | Admin |

Two contractor accounts are available to demonstrate access restrictions, and two engineer accounts are provided for concurrent approval testing.

These credentials are intended for local demonstration only.

## Features

### Contractor

- Create, edit and submit RFIs.
- View inspection status and rejection reasons.
- Correct and resubmit rejected work.
- View revision history.
- Delete eligible, unsubmitted original drafts.

### Engineer

- View assigned RFIs.
- Schedule and record inspections.
- Approve, reject or partially approve inspected work.
- Monitor overdue inspections.
- View inspection and revision history.

### Project Manager

- Monitor package and layer-wise construction progress.
- Upload monthly plans through CSV.
- Compare cumulative planned and actual progress.
- View schedule delays and stuck construction stretches.
- Explore road progress through an interactive chainage strip.

### Admin

- Manage users and contractor companies.
- Configure packages and construction layers.
- Manage package assignments.
- View audit history and archived demonstration records.

## RFI Workflow

```mermaid
flowchart TD
    A[Draft] --> B[Submitted]
    B --> C[Scheduled]
    C --> D[Inspected]
    D --> E[Approved]
    D --> F[Rejected]
    D --> G[Partly Approved]
    F --> H[Correction Draft]
    G --> H
    H --> B
```

All status transitions are validated on the server according to the user's role and the current RFI status.

Rejected work is resubmitted as a revision of the original RFI. Previous inspection records and decisions are retained.

### Role Permissions

| Action | Contractor | Engineer | Manager | Admin |
|---|---|---|---|---|
| Create, edit and submit RFI | Yes | No | No | No |
| Delete eligible own draft | Yes | No | No | No |
| Correct and resubmit RFI | Yes | No | No | No |
| Schedule and inspect | No | Yes | No | No |
| Approve or reject | No | Yes | No | No |
| Partial approval | No | Yes | No | No |
| Manage monthly plans | No | No | Yes | No |
| Manage users and packages | No | No | No | Yes |

Package access and record ownership are checked independently of the user's role.

## Construction Layer Order

Road construction follows the sequence:

```text
Embankment → Subgrade → GSB → WMM → DBM → BC
```

An RFI for a layer can be submitted only when the preceding layer has been approved across the entire requested chainage.

Embankment, being the first layer, does not require a preceding approval.

## Core Business Logic

### Chainage Validation

Chainage values are stored as integer metres and displayed in kilometre-plus-metre format.

For example, `10+500` represents 10,500 metres.

The system merges approved ranges and checks whether they cover the complete requested stretch.

If GSB is approved on:

- 10+000 to 10+500
- 10+700 to 11+000

A WMM request for 10+000 to 11+000 is rejected with the following message:

```text
GSB not approved on 10+500 to 10+700.
```

Overlapping active or approved RFIs for the same package and layer are prevented. Adjacent ranges are allowed.

### Partial Approval

An engineer can approve a portion of an inspected RFI and reject the remaining work.

For example:

| Description | Chainage |
|---|---|
| Original RFI | 10+000 to 10+500 |
| Approved portion | 10+000 to 10+300 |
| Rejected portion | 10+300 to 10+500 |
| Actual progress | 0.3 km |

The original RFI becomes partly approved, and the rejected portion becomes a correction draft under the same RFI number.

If an approved portion lies in the middle of the requested range, two correction drafts are created for the remaining stretches.

### Progress Calculation

Actual progress is calculated from the combined length of approved stretches, without counting overlaps twice.

```text
Actual progress (km) = Total approved length (m) / 1000

Completion (%) = Approved length / Package length × 100
```

Drafts, pending inspections and rejected work do not contribute to approved progress.

The dashboard compares cumulative actual progress with monthly planned progress and displays shortfalls and delays.

### Chainage Strip

The interactive strip displays road construction status across the package length.

| Colour | Status |
|---|---|
| Green | Approved |
| Amber | Under inspection |
| Red | Rejected |
| Grey | Not started |

Users can zoom into a stretch and view its associated RFIs and revision history.

### Construction and Inspection Delays

The system identifies:

- Stretches where a layer was approved more than 30 days ago but the next layer has not started.
- RFIs waiting more than 48 hours for inspection.

### Concurrent Approvals

PostgreSQL transactions, row-level locking and record version checks prevent two engineers from approving the same RFI simultaneously.

The first valid request succeeds. A competing request receives HTTP `409 Conflict`, and the frontend reloads the latest record.

### Audit Trail

Changes to business records are recorded with the responsible user, action, previous values, updated values and timestamp.

Audit records are append-only and cannot be modified through the application.

Eligible drafts are soft-deleted rather than permanently removed. Submitted RFIs and correction revisions cannot be deleted.

## System Architecture

```mermaid
flowchart TD
    A[React Frontend] --> B[Django REST API]
    B --> C[Authentication and Permissions]
    B --> D[RFI Workflow]
    B --> E[Progress Monitoring]
    B --> F[Audit Service]
    C --> G[(PostgreSQL)]
    D --> G
    E --> G
    F --> G
```

The backend separates API handling, business rules and database operations. PostgreSQL constraints provide additional protection against invalid or overlapping records.

The frontend uses a common application layout with shared navigation, tables, forms and dialogs. Page content and available actions depend on the authenticated user's role.

## Data Model

| Entity | Purpose |
|---|---|
| User | Authentication and role information |
| Company | Contractor company details |
| Package | Road construction package |
| Package Membership | User access to packages |
| Layer | Construction layer and sequence |
| RFI | Inspection request identity |
| Revision | Chainage, status and correction history |
| Inspection | Schedule, engineer and observations |
| Approved Segment | Approved construction range |
| Monthly Plan | Planned layer-wise progress |
| Audit Log | Business record change history |

Detailed database relationships are available in [Database Documentation](docs/database.md).

## Project Structure

```text
rfi-monitor/
├── backend/
│   ├── apps/
│   │   ├── accounts/
│   │   ├── packages/
│   │   ├── rfi/
│   │   ├── progress/
│   │   ├── audit/
│   │   └── common/
│   ├── config/
│   ├── tests/
│   ├── manage.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   ├── routes/
│   │   ├── utils/
│   │   └── styles/
│   ├── tests/
│   └── Dockerfile
├── docs/
├── docker-compose.yml
├── .env.example
└── README.md
```

## Demonstration

Create a fresh demonstration scenario using:

```bash
docker compose exec backend python manage.py reset_panel
```

The command prepares a new active demonstration package and archives previous demonstration packages. Ordinary packages and historical records remain unchanged.

Each fresh panel also approves Embankment on 12+000–12+200 and 12+250–12+450. It checks that the Variant D demonstration stretch is unused before seeding. No Variant D work is added to existing ordinary packages. Repeated resets keep one active panel and stable workspace counts.

Use the package code printed by the command.

The following scenarios can be demonstrated:

1. Submit a WMM RFI with missing GSB coverage and verify the missing chainage error.
2. Partially approve a 500-metre WMM RFI and verify that actual progress increases by 0.3 km.
3. Approve the same RFI from two independent engineer sessions and verify that only one request succeeds.
4. On Embankment, submit 13+000–13+075 (rejected), 13+000–13+100 (accepted), 12+210–12+240 (rejected), then 12+200–12+250 (accepted). Test the partial gap before reserving the complete gap.

See the [Panel Demonstration Guide](docs/panel-demo.md) for detailed instructions.

## Testing

The application includes backend, frontend and browser integration tests.

| Test Suite | Passed |
|---|---:|
| Backend – Pytest | 324 |
| Frontend – Vitest | 88 |
| End-to-end – Playwright | 13 |
| **Total** | **425** |

Tests cover chainage validation, layer dependencies, overlapping ranges, state transitions, partial approvals, revision handling, role permissions, concurrent requests, progress calculations and audit history.

These results were executed on 4 December 2026 against PostgreSQL, including independent-connection races and all three original panel scenarios. Variant D covers 1/50/99/100 m requests, full versus partial gaps, approved-boundary scope, short partial/correction handling, forged identity rejection and concurrent short-gap submissions. All four roles, original workflows, approved-only progress, plans, alerts, audit and archived-package restrictions remain covered. Browser tests passed without unexpected console errors in tested workflows.

The Docker production build, Django checks, migration drift check and OpenAPI validation passed; no migration was needed. Repository checks passed for 123 backend/configuration files and 103 frontend files, with no source comments, unused imports or line-limit violations. Two live resets each retained 4 visible packages and 24 RFIs per role, with unchanged per-status counts and one active PANEL. Snapshots of all existing revisions, inspections, reservations, approvals, plans, memberships and audit rows were preserved; ordinary package values were unchanged. The two new approved demo stretches account for the intended increase from the previous 22-RFI baseline.

### Backend Tests

```bash
docker compose exec backend pytest -q
docker compose exec backend python manage.py check
docker compose exec backend python manage.py makemigrations --check --dry-run
docker compose exec backend python check_source.py
```

### Frontend and End-to-End Tests

```bash
docker compose -p infratrack-e2e -f docker-compose.yml -f docker-compose.test.yml run --build --rm e2e-setup
docker compose -p infratrack-e2e -f docker-compose.yml -f docker-compose.test.yml run --build --rm frontend-tests
```

Browser integration tests run in an isolated environment using PostgreSQL, without modifying the normal demonstration database.

## Assumptions and Limitations

- Each sample package covers 20 km.
- Chainage intervals use integer metres, with the end boundary excluded for overlap calculations.
- Draft RFIs do not reserve construction ranges.
- A layer is considered started when an RFI is submitted.
- Monthly planned kilometres represent incremental progress. Schedule delays are calculated using linear interpolation within each month.
- Approved construction records are permanent under the base workflow.
- Correction revisions retain their rejected chainage boundaries.
- Authentication tokens are held in memory. A full page reload requires signing in again.
- Variant D is enabled on submission; the short-gap and retained correction assumptions above apply. Variants A, B and C remain disabled.
- Docker Compose provides a local deployment environment. Production deployment requires secure credentials and HTTPS configuration.

Additional assumptions are documented in [Assumptions](docs/assumptions.md).

## Documentation

- [System Architecture](docs/architecture.md)
- [Database Design](docs/database.md)
- [API Documentation](docs/api.md)
- [Assumptions](docs/assumptions.md)
- [Panel Demonstration Guide](docs/panel-demo.md)

## Stop the Application

```bash
docker compose down
```
