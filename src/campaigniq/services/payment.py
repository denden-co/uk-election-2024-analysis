#!/usr/bin/env python3
"""
CampaignIQ Stripe Payment Integration
====================================
Handles subscription billing, payments, and webhook processing
"""

import stripe
import os
from fastapi import APIRouter, HTTPException, Request, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import json
import logging
from typing import Dict, Any

# Initialize Stripe
stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "sk_test_...")  # Replace with your key
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET", "whsec_...")

# Pricing configuration (in pence for GBP)
PRICING_TIERS = {
    "basic": {
        "price_id": "price_basic_monthly",  # Replace with actual Stripe price ID
        "amount": 7900,  # £79.00
        "currency": "gbp",
        "interval": "month",
        "api_limit": 1000
    },
    "professional": {
        "price_id": "price_professional_monthly",
        "amount": 29900,  # £299.00
        "currency": "gbp", 
        "interval": "month",
        "api_limit": 10000
    },
    "enterprise": {
        "price_id": "price_enterprise_monthly",
        "amount": 79900,  # £799.00
        "currency": "gbp",
        "interval": "month",
        "api_limit": 100000
    }
}

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/payments", tags=["payments"])

class StripeService:
    """Handles all Stripe-related operations"""
    
    @staticmethod
    def create_customer(user_email: str, user_name: str) -> str:
        """Create a new Stripe customer"""
        try:
            customer = stripe.Customer.create(
                email=user_email,
                name=user_name,
                metadata={"source": "campaigniq"}
            )
            return customer.id
        except stripe.error.StripeError as e:
            logger.error(f"Failed to create Stripe customer: {e}")
            raise HTTPException(status_code=400, detail="Failed to create customer")
    
    @staticmethod
    def create_checkout_session(
        customer_id: str, 
        price_id: str, 
        success_url: str, 
        cancel_url: str,
        user_id: int
    ) -> str:
        """Create a Stripe checkout session"""
        try:
            session = stripe.checkout.Session.create(
                customer=customer_id,
                payment_method_types=['card'],
                line_items=[{
                    'price': price_id,
                    'quantity': 1,
                }],
                mode='subscription',
                success_url=success_url,
                cancel_url=cancel_url,
                metadata={
                    'user_id': str(user_id),
                    'source': 'campaigniq'
                }
            )
            return session.url
        except stripe.error.StripeError as e:
            logger.error(f"Failed to create checkout session: {e}")
            raise HTTPException(status_code=400, detail="Failed to create checkout session")
    
    @staticmethod
    def create_billing_portal_session(customer_id: str, return_url: str) -> str:
        """Create a billing portal session for subscription management"""
        try:
            session = stripe.billing_portal.Session.create(
                customer=customer_id,
                return_url=return_url,
            )
            return session.url
        except stripe.error.StripeError as e:
            logger.error(f"Failed to create billing portal session: {e}")
            raise HTTPException(status_code=400, detail="Failed to create billing portal")
    
    @staticmethod
    def get_subscription_status(customer_id: str) -> Dict[str, Any]:
        """Get current subscription status"""
        try:
            subscriptions = stripe.Subscription.list(customer=customer_id, status='active')
            if subscriptions.data:
                sub = subscriptions.data[0]
                return {
                    "status": sub.status,
                    "current_period_end": sub.current_period_end,
                    "price_id": sub.items.data[0].price.id,
                    "amount": sub.items.data[0].price.unit_amount,
                    "currency": sub.items.data[0].price.currency
                }
            return {"status": "inactive"}
        except stripe.error.StripeError as e:
            logger.error(f"Failed to get subscription status: {e}")
            return {"status": "error"}

# API Endpoints
@router.post("/create-checkout-session")
async def create_checkout_session(
    tier: str,
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a Stripe checkout session for subscription"""
    
    if tier not in PRICING_TIERS:
        raise HTTPException(status_code=400, detail="Invalid pricing tier")
    
    # Get or create Stripe customer
    if not current_user.stripe_customer_id:
        customer_id = StripeService.create_customer(
            current_user.email, 
            current_user.full_name
        )
        current_user.stripe_customer_id = customer_id
        db.commit()
    else:
        customer_id = current_user.stripe_customer_id
    
    # Create checkout session
    checkout_url = StripeService.create_checkout_session(
        customer_id=customer_id,
        price_id=PRICING_TIERS[tier]["price_id"],
        success_url="https://your-domain.com/success?session_id={CHECKOUT_SESSION_ID}",
        cancel_url="https://your-domain.com/cancel",
        user_id=current_user.id
    )
    
    return {"checkout_url": checkout_url}

@router.post("/create-billing-portal")
async def create_billing_portal(
    current_user: User = Depends(get_current_user)
):
    """Create billing portal session for subscription management"""
    
    if not current_user.stripe_customer_id:
        raise HTTPException(status_code=400, detail="No subscription found")
    
    portal_url = StripeService.create_billing_portal_session(
        customer_id=current_user.stripe_customer_id,
        return_url="https://your-domain.com/dashboard"
    )
    
    return {"portal_url": portal_url}

@router.get("/subscription-status")
async def get_subscription_status(
    current_user: User = Depends(get_current_user)
):
    """Get current subscription status"""
    
    if not current_user.stripe_customer_id:
        return {"status": "no_subscription"}
    
    status = StripeService.get_subscription_status(current_user.stripe_customer_id)
    return status

@router.post("/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    """Handle Stripe webhooks"""
    
    payload = await request.body()
    sig_header = request.headers.get('stripe-signature')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, STRIPE_WEBHOOK_SECRET
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")
    
    # Handle different event types
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        await handle_successful_payment(session, db)
    
    elif event['type'] == 'customer.subscription.updated':
        subscription = event['data']['object']
        await handle_subscription_updated(subscription, db)
    
    elif event['type'] == 'customer.subscription.deleted':
        subscription = event['data']['object']
        await handle_subscription_cancelled(subscription, db)
    
    elif event['type'] == 'invoice.payment_failed':
        invoice = event['data']['object']
        await handle_payment_failed(invoice, db)
    
    return {"status": "success"}

async def handle_successful_payment(session: Dict, db: Session):
    """Handle successful payment completion"""
    user_id = int(session['metadata']['user_id'])
    customer_id = session['customer']
    
    # Update user subscription status
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        user.stripe_customer_id = customer_id
        user.subscription_status = "active"
        user.subscription_updated_at = datetime.utcnow()
        
        # Determine tier based on amount
        subscription = stripe.Subscription.list(customer=customer_id, status='active').data[0]
        amount = subscription.items.data[0].price.unit_amount
        
        for tier, config in PRICING_TIERS.items():
            if config["amount"] == amount:
                user.subscription_tier = tier
                user.api_limit = config["api_limit"]
                break
        
        db.commit()
        logger.info(f"Updated subscription for user {user_id}")

async def handle_subscription_updated(subscription: Dict, db: Session):
    """Handle subscription updates"""
    customer_id = subscription['customer']
    
    user = db.query(User).filter(User.stripe_customer_id == customer_id).first()
    if user:
        user.subscription_status = subscription['status']
        user.subscription_updated_at = datetime.utcnow()
        db.commit()
        logger.info(f"Updated subscription status for user {user.id}")

async def handle_subscription_cancelled(subscription: Dict, db: Session):
    """Handle subscription cancellation"""
    customer_id = subscription['customer']
    
    user = db.query(User).filter(User.stripe_customer_id == customer_id).first()
    if user:
        user.subscription_tier = "basic"
        user.subscription_status = "cancelled"
        user.api_limit = PRICING_TIERS["basic"]["api_limit"]
        user.subscription_updated_at = datetime.utcnow()
        db.commit()
        logger.info(f"Cancelled subscription for user {user.id}")

async def handle_payment_failed(invoice: Dict, db: Session):
    """Handle failed payment"""
    customer_id = invoice['customer']
    
    user = db.query(User).filter(User.stripe_customer_id == customer_id).first()
    if user:
        user.subscription_status = "past_due"
        user.subscription_updated_at = datetime.utcnow()
        db.commit()
        logger.warning(f"Payment failed for user {user.id}")

# Usage tracking for billing
class UsageTracker:
    """Track API usage for billing purposes"""
    
    @staticmethod
    def record_api_call(user_id: int, endpoint: str, db: Session):
        """Record an API call for usage tracking"""
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            user.api_calls_today += 1
            user.last_api_call = datetime.utcnow()
            
            # Reset daily counter if it's a new day
            if user.last_api_call.date() != datetime.utcnow().date():
                user.api_calls_today = 1
            
            db.commit()
    
    @staticmethod
    def check_usage_limits(user: User) -> bool:
        """Check if user has exceeded their usage limits"""
        if user.subscription_tier in PRICING_TIERS:
            limit = PRICING_TIERS[user.subscription_tier]["api_limit"]
            return user.api_calls_today < limit
        return False

# Environment setup instructions
SETUP_INSTRUCTIONS = """
🔧 STRIPE SETUP INSTRUCTIONS:

1️⃣ Create Stripe Account:
   • Go to stripe.com and create account
   • Get API keys from Dashboard > Developers > API keys

2️⃣ Set Environment Variables:
   export STRIPE_SECRET_KEY="sk_test_..."
   export STRIPE_WEBHOOK_SECRET="whsec_..."

3️⃣ Create Products in Stripe Dashboard:
   • Basic: £79/month
   • Professional: £299/month  
   • Enterprise: £799/month

4️⃣ Set up Webhooks:
   • Add endpoint: https://your-domain.com/payments/webhook
   • Select events: checkout.session.completed, customer.subscription.*

5️⃣ Update Database Schema:
   ALTER TABLE users ADD COLUMN stripe_customer_id VARCHAR(255);
   ALTER TABLE users ADD COLUMN subscription_status VARCHAR(50);
   ALTER TABLE users ADD COLUMN subscription_updated_at TIMESTAMP;
   ALTER TABLE users ADD COLUMN api_limit INTEGER DEFAULT 1000;

6️⃣ Install Dependencies:
   pip3 install stripe

🚀 Ready for production billing!
"""

if __name__ == "__main__":
    print(SETUP_INSTRUCTIONS)
