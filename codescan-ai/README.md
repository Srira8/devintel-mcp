# CodeScan AI — Project Reference

## What Is It?
A production SaaS product that automatically reviews GitHub Pull Requests using Claude (Anthropic API). Every time a PR is opened, Claude posts a detailed code review comment directly on the PR.

---

## Live URLs
| Service | URL |
|---|---|
| Frontend (Netlify) | https://codescan-ai-app.netlify.app |
| Backend (Railway) | https://codescan-ai-production.up.railway.app |
| Health Check | https://codescan-ai-production.up.railway.app/health |

---

## Tech Stack
| Layer | Technology |
|---|---|
| Frontend | React + TypeScript, deployed on Netlify |
| Backend | FastAPI (Python), deployed on Railway |
| Database | PostgreSQL (Railway managed) |
| AI | Anthropic Claude API (claude-sonnet) |
| Auth | JWT-based (email + password) |
| GitHub Integration | GitHub App + Webhooks |
| Payments | Stripe (live mode, $10/month subscription) |

---

## Architecture
```
User opens PR on GitHub
        ↓
GitHub App sends webhook → Railway backend (/webhook)
        ↓
FastAPI validates webhook signature (GITHUB_WEBHOOK_SECRET)
        ↓
Claude reviews the PR diff via Anthropic API
        ↓
Review posted as comment on the GitHub PR
        ↓
Review saved to PostgreSQL + usage counter incremented
```

---

## Repository Structure
```
codescan-ai/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI app entry point
│   │   ├── auth.py          # JWT auth (register/login)
│   │   ├── database.py      # PostgreSQL connection
│   │   ├── models.py        # DB models (User, Review)
│   │   ├── review.py        # Claude review logic
│   │   ├── github_auth.py   # GitHub App JWT generation
│   │   └── routes/
│   │       ├── auth.py      # /register, /login endpoints
│   │       └── webhook.py   # /webhook, /stripe endpoints
│   ├── requirements.txt
│   └── railway.json
└── frontend/
    ├── src/
    │   └── App.tsx           # Landing, Login, Register, Dashboard
    ├── public/
│   └── _redirects           # Netlify React Router fix
    └── package.json
```

---

## Environment Variables (Railway)
| Variable | Purpose |
|---|---|
| `ANTHROPIC_API_KEY` | Claude API access |
| `DATABASE_URL` | PostgreSQL connection string |
| `GITHUB_APP_ID` | GitHub App identifier |
| `GITHUB_PRIVATE_KEY` | GitHub App private key (PEM) |
| `GITHUB_WEBHOOK_SECRET` | Validates incoming webhook payloads |
| `SECRET_KEY` | JWT signing secret |
| `STRIPE_PRICE_ID` | Live Stripe recurring price ID |
| `STRIPE_PUBLISHABLE_KEY` | Live Stripe publishable key |
| `STRIPE_SECRET_KEY` | Live Stripe secret key |
| `STRIPE_WEBHOOK_SECRET` | Validates Stripe webhook events |

> All actual key values are stored securely in Railway environment variables only.

---

## Key API Endpoints
| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/auth/register` | Register new user |
| POST | `/auth/login` | Login, returns JWT |
| GET | `/reviews` | Get user's review history |
| POST | `/webhook` | GitHub PR webhook receiver |
| POST | `/stripe/webhook` | Stripe subscription events |
| POST | `/stripe/create-checkout` | Creates Stripe checkout session |

---

## Business Model
- **Free tier:** 5 PR reviews per month
- **Pro tier:** Unlimited reviews at $10/month (Stripe subscription)
- Stripe checkout pre-fills user email from JWT session

---

## GitHub App Setup
- App name: `codescan-ai-dev`
- Installed on: `Srira8` GitHub account
- Webhook URL: `https://codescan-ai-production.up.railway.app/webhook`
- Permissions: Pull requests (read/write), Contents (read)
- Events subscribed: `pull_request`

---

## Stripe Setup (Live Mode)
- Account: CodeScan AI (live, not sandbox)
- Product: CodeScan AI Pro — $10.00 USD/month

- Webhook endpoint: `https://codescan-ai-production.up.railway.app/stripe/webhook`

---

## What's Working (Verified)
- [x] Landing page live at codescan-ai-app.netlify.app
- [x] User registration and login (JWT auth)
- [x] Dashboard shows review history + usage count
- [x] GitHub webhook receives PR events
- [x] Claude posts review comments on PRs
- [x] Free tier limit (5 reviews/month) enforced
- [x] Stripe live checkout opens at $10/month
- [x] All env vars set in Railway production

---

## How to Use for Portfolio / Interviews

**One-liner:** Built a full-stack SaaS product — CodeScan AI — that auto-reviews GitHub PRs using Claude, with JWT auth, PostgreSQL, Stripe billing, and a React frontend. Deployed backend on Railway and frontend on Netlify.

**Talking points:**
- Multi-agent pipeline: GitHub webhook → Claude review → PR comment
- Production deployment with real Stripe live payments
- Free/Pro tier gating with usage metering in PostgreSQL
- GitHub App OAuth + webhook signature validation
- End-to-end from zero to live SaaS in days

**GitHub repo:** https://github.com/Srira8/codescan-ai