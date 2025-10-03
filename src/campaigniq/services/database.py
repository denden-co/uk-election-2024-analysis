#!/usr/bin/env python3
"""
CampaignIQ Database Upgrade Script
=================================
Adds Stripe integration and enhanced features to existing database
"""

import sqlite3
import logging
from datetime import datetime
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def upgrade_database(db_path="campaigniq.db"):
    """Upgrade database schema for enhanced features"""
    
    logger.info("🔧 Starting database upgrade...")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Backup existing data
        backup_path = f"campaigniq_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        logger.info(f"📦 Creating backup: {backup_path}")
        
        # Create backup
        with open(backup_path, 'wb') as backup_file:
            for line in conn.iterdump():
                backup_file.write(f"{line}\n".encode('utf-8'))
        
        # Add Stripe-related columns to users table
        logger.info("💳 Adding Stripe integration columns...")
        
        stripe_columns = [
            "ALTER TABLE users ADD COLUMN stripe_customer_id VARCHAR(255)",
            "ALTER TABLE users ADD COLUMN subscription_status VARCHAR(50) DEFAULT 'inactive'",
            "ALTER TABLE users ADD COLUMN subscription_updated_at TIMESTAMP",
            "ALTER TABLE users ADD COLUMN api_limit INTEGER DEFAULT 1000",
            "ALTER TABLE users ADD COLUMN payment_method_id VARCHAR(255)",
            "ALTER TABLE users ADD COLUMN trial_ends_at TIMESTAMP",
            "ALTER TABLE users ADD COLUMN last_payment_date TIMESTAMP"
        ]
        
        for sql in stripe_columns:
            try:
                cursor.execute(sql)
                logger.info(f"✅ Added column: {sql.split('ADD COLUMN')[1].split()[0]}")
            except sqlite3.OperationalError as e:
                if "duplicate column name" in str(e):
                    logger.info(f"⚠️  Column already exists: {sql.split('ADD COLUMN')[1].split()[0]}")
                else:
                    logger.error(f"❌ Error adding column: {e}")
        
        # Add enhanced analytics columns to campaign_analytics table
        logger.info("📊 Adding enhanced analytics columns...")
        
        analytics_columns = [
            "ALTER TABLE campaign_analytics ADD COLUMN engagement_rate FLOAT",
            "ALTER TABLE campaign_analytics ADD COLUMN viral_coefficient FLOAT",
            "ALTER TABLE campaign_analytics ADD COLUMN sentiment_trend VARCHAR(20)",
            "ALTER TABLE campaign_analytics ADD COLUMN geographic_data TEXT",
            "ALTER TABLE campaign_analytics ADD COLUMN demographic_breakdown TEXT",
            "ALTER TABLE campaign_analytics ADD COLUMN competitor_comparison TEXT"
        ]
        
        for sql in analytics_columns:
            try:
                cursor.execute(sql)
                logger.info(f"✅ Added analytics column: {sql.split('ADD COLUMN')[1].split()[0]}")
            except sqlite3.OperationalError as e:
                if "duplicate column name" in str(e):
                    logger.info(f"⚠️  Analytics column already exists: {sql.split('ADD COLUMN')[1].split()[0]}")
                else:
                    logger.error(f"❌ Error adding analytics column: {e}")
        
        # Create new tables for enhanced features
        logger.info("🆕 Creating new tables...")
        
        # API Usage Tracking Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS api_usage_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                endpoint VARCHAR(255) NOT NULL,
                method VARCHAR(10) NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                response_time_ms INTEGER,
                status_code INTEGER,
                request_size INTEGER,
                response_size INTEGER,
                ip_address VARCHAR(45),
                user_agent TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        logger.info("✅ Created api_usage_logs table")
        
        # Payment History Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS payment_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                stripe_payment_intent_id VARCHAR(255),
                amount INTEGER NOT NULL,
                currency VARCHAR(3) DEFAULT 'gbp',
                status VARCHAR(50) NOT NULL,
                subscription_tier VARCHAR(50),
                payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                invoice_id VARCHAR(255),
                description TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        logger.info("✅ Created payment_history table")
        
        # Feature Usage Analytics Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS feature_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                feature_name VARCHAR(100) NOT NULL,
                usage_count INTEGER DEFAULT 1,
                last_used TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                session_duration INTEGER,
                success_rate FLOAT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        logger.info("✅ Created feature_usage table")
        
        # System Health Metrics Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS system_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                metric_name VARCHAR(100) NOT NULL,
                metric_value FLOAT NOT NULL,
                metric_unit VARCHAR(20),
                additional_data TEXT
            )
        """)
        logger.info("✅ Created system_metrics table")
        
        # User Feedback Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                feedback_type VARCHAR(50) NOT NULL,
                rating INTEGER CHECK (rating >= 1 AND rating <= 5),
                comment TEXT,
                feature_related VARCHAR(100),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status VARCHAR(20) DEFAULT 'pending',
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        logger.info("✅ Created user_feedback table")
        
        # Create indexes for better performance
        logger.info("🚀 Creating performance indexes...")
        
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_users_stripe_customer ON users(stripe_customer_id)",
            "CREATE INDEX IF NOT EXISTS idx_users_subscription_status ON users(subscription_status)",
            "CREATE INDEX IF NOT EXISTS idx_api_usage_user_timestamp ON api_usage_logs(user_id, timestamp)",
            "CREATE INDEX IF NOT EXISTS idx_payment_history_user ON payment_history(user_id)",
            "CREATE INDEX IF NOT EXISTS idx_feature_usage_user_feature ON feature_usage(user_id, feature_name)",
            "CREATE INDEX IF NOT EXISTS idx_system_metrics_timestamp ON system_metrics(timestamp)",
            "CREATE INDEX IF NOT EXISTS idx_campaign_analytics_campaign ON campaign_analytics(campaign_id)"
        ]
        
        for index_sql in indexes:
            cursor.execute(index_sql)
            index_name = index_sql.split("IF NOT EXISTS")[1].split()[0]
            logger.info(f"✅ Created index: {index_name}")
        
        # Insert default system metrics
        logger.info("📊 Inserting initial system metrics...")
        
        default_metrics = [
            ("system_startup", 1.0, "count", "Database upgrade completed"),
            ("database_version", 2.0, "version", "Enhanced with Stripe integration"),
            ("feature_count", 15.0, "count", "Total available features")
        ]
        
        for metric_name, value, unit, data in default_metrics:
            cursor.execute("""
                INSERT INTO system_metrics (metric_name, metric_value, metric_unit, additional_data)
                VALUES (?, ?, ?, ?)
            """, (metric_name, value, unit, data))
        
        # Update existing users with default values
        logger.info("👥 Updating existing users with default values...")
        
        cursor.execute("""
            UPDATE users 
            SET api_limit = 1000, 
                subscription_status = 'basic'
            WHERE api_limit IS NULL OR subscription_status IS NULL
        """)
        
        # Commit all changes
        conn.commit()
        logger.info("💾 Database upgrade completed successfully!")
        
        # Display upgrade summary
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        logger.info("📋 Database Summary:")
        logger.info(f"   Total tables: {len(tables)}")
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
            count = cursor.fetchone()[0]
            logger.info(f"   - {table[0]}: {count} records")
        
        conn.close()
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Database upgrade failed: {e}")
        return False

def verify_upgrade(db_path="campaigniq.db"):
    """Verify that the database upgrade was successful"""
    
    logger.info("🔍 Verifying database upgrade...")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check for new columns
        cursor.execute("PRAGMA table_info(users)")
        user_columns = [col[1] for col in cursor.fetchall()]
        
        required_columns = [
            'stripe_customer_id', 'subscription_status', 'api_limit'
        ]
        
        missing_columns = [col for col in required_columns if col not in user_columns]
        
        if missing_columns:
            logger.error(f"❌ Missing columns: {missing_columns}")
            return False
        
        # Check for new tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [table[0] for table in cursor.fetchall()]
        
        required_tables = [
            'api_usage_logs', 'payment_history', 'feature_usage', 
            'system_metrics', 'user_feedback'
        ]
        
        missing_tables = [table for table in required_tables if table not in tables]
        
        if missing_tables:
            logger.error(f"❌ Missing tables: {missing_tables}")
            return False
        
        logger.info("✅ Database upgrade verification successful!")
        conn.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ Verification failed: {e}")
        return False

def rollback_upgrade(backup_path):
    """Rollback database to previous version"""
    
    logger.info(f"🔄 Rolling back database from backup: {backup_path}")
    
    try:
        if not os.path.exists(backup_path):
            logger.error(f"❌ Backup file not found: {backup_path}")
            return False
        
        # Restore from backup
        import shutil
        shutil.copy2(backup_path, "campaigniq.db")
        
        logger.info("✅ Database rollback completed!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Rollback failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 CampaignIQ Database Upgrade")
    print("=" * 40)
    
    # Run upgrade
    success = upgrade_database()
    
    if success:
        # Verify upgrade
        if verify_upgrade():
            print("\n✅ Database upgrade completed successfully!")
            print("\n📊 New Features Available:")
            print("   • Stripe payment integration")
            print("   • Enhanced analytics tracking")
            print("   • API usage monitoring")
            print("   • User feedback system")
            print("   • Performance metrics")
            print("\n🎯 Ready for production deployment!")
        else:
            print("\n❌ Upgrade verification failed!")
    else:
        print("\n❌ Database upgrade failed!")
        print("Check the logs for details.")
