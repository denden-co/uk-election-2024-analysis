# CampaignIQ - Commercial Political Intelligence Platform

This directory contains the CampaignIQ commercial application code.

## Structure

```
campaigniq/
├── main.py              # FastAPI application entry point
├── api/                 # API endpoints
├── models/              # Data models and schemas
├── services/            # Business logic and services
│   ├── analytics_engine.py  # ANOVA analytics engine
│   ├── business_model.py    # Business model and planning
│   ├── database.py          # Database operations
│   └── payment.py           # Stripe payment integration
└── utils/               # Utility functions
```

## Running the Application

```bash
# From project root
uvicorn src.campaigniq.main:app --reload

# Access API documentation
open http://localhost:8000/docs
```

## Key Features

- Real-time sentiment analysis API
- Party-specific analytics
- Statistical insights (ANOVA)
- Subscription management
- Payment processing (Stripe)

## Environment Variables

See `.env.example` in project root for required configuration.
