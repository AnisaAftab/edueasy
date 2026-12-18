# EduEasy — Education SaaS starter

EduEasy is a React + Django REST Framework learning platform starter. It currently includes student/teacher accounts, course and note APIs, quiz APIs, and the next commercial architecture layer: institution workspaces with memberships and subscription-plan metadata.
A full-stack educational management platform designed to simplify educational administration and learning management.

Live Demo

Visit EduEasy: https://edueasy.pages.dev/

Technologies Used

Frontend: React + Vite

Backend: Python + Django

Database: PostgreSQL (Neon)

Deployment: Cloudflare Pages and Abasthan

Features

User registration and login

Dashboard

Online deployment

Database integration

Project Status

Live Demo Available

## Commercial product architecture

- **Individual workspace:** student and teacher accounts.
- **Institution workspace:** school, college, university, or training-provider tenant.
- **Membership roles:** institution administrator, teacher, and student.
- **Tenant separation:** institution-owned courses are scoped to active memberships in API querysets. Organization details and member lists require membership; member administration requires an institution administrator.
- **Plans:** public plan catalog and institution subscription metadata are present. Paid checkout is deliberately not enabled yet.
- **Database:** SQLite for local development; PostgreSQL can be selected with `DATABASE_URL`.

## Project structure

```text
edueasy/
├── backend/
│   ├── config/          # Django settings and API routes
│   ├── accounts/        # Custom users and token authentication
│   ├── courses/         # Courses, enrollments, notes
│   ├── quizzes/         # Quiz API and grading
│   ├── organizations/   # Institution tenants, memberships, plans
│   ├── .env.example
│   └── requirements.txt
└── frontend/
    ├── src/App.jsx      # React application and dashboards
    ├── src/services/    # API client
    └── .env.example
```

## Local setup

Requirements: Python 3.11+ and Node.js 20+.

### Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# Copy .env.example to .env and set local values
python manage.py makemigrations accounts organizations courses quizzes
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

API health check: `http://127.0.0.1:8000/api/health/`

### Frontend

In a second terminal:

```bash
cd frontend
npm install
# Copy .env.example to .env if your API is not at the default URL
npm run dev
```

Open the Vite URL, normally `http://localhost:5173`.

## New institution APIs

All endpoints except the plan catalog require a valid token.

- `GET /api/organizations/` — list the current user's institution workspaces.
- `POST /api/organizations/` — create a workspace; creator becomes its administrator.
- `GET /api/organizations/{id}/` — read workspace details (members only).
- `GET /api/organizations/{id}/members/` — list members (members only).
- `POST /api/organizations/{id}/members/` — add an already-registered user by email (institution administrators only); role must be `student` or `teacher`.
- `GET /api/organizations/{id}/subscription/` — read subscription metadata (members only).
- `GET /api/billing/plans/` — public plan catalog.

Teachers and institution administrators can create courses in workspaces where they have the matching membership role. Institution course records include an organization foreign key. Personal courses remain separate.

## Production configuration checklist

Before deployment:

1. Set a unique `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, and `CSRF_TRUSTED_ORIGINS`.
2. Configure managed PostgreSQL with `DATABASE_URL` and secure backups.
3. Serve frontend and API over HTTPS; configure a proper domain and trusted origins.
4. Configure object storage for uploaded PDFs/videos; do not store large media on ephemeral app disks.
5. Add email verification, password reset, account recovery, rate limiting, audit logs, monitoring, and a tested backup/restore process.
6. Integrate a payment provider only after webhook signature verification, invoices, refunds, cancellations, and plan-entitlement enforcement are implemented.
7. Keep AI API keys on the server, add usage quotas and abuse controls, and never expose provider secrets in React.
8. Review privacy, child-safety, accessibility, and applicable education/data-protection requirements before onboarding minors or institutions.
9. Run automated tests and security review against the actual deployment environment.

## Important status

This is a development foundation, not yet a production-certified or payment-enabled SaaS. The organization isolation tests are included but need to be run in an environment with dependencies installed. The existing frontend and backend also need full integration testing before public launch. No claim is made that paid billing, live video classes, file storage, or production AI are complete.
