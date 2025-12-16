"""
First-time setup script for POS Simulator
Initializes database and copies template configuration files
"""

import os
import shutil
import asyncio
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"

async def setup_database():
    """Initialize the database with schema"""
    db_file = DATA_DIR / "pos_sim.db"
    seed_db = DATA_DIR / "pos_sim.seed.db"
    
    if not db_file.exists():
        if seed_db.exists():
            print("Copying seed database with pre-configured data...")
            shutil.copy(seed_db, db_file)
            print("✅ Database created from seed (includes terminals and configurations)")
        else:
            print("Initializing new database...")
            from app.utils.database import init_db
            await init_db()
            print("✅ Database initialized (empty - configure terminals via web UI)")
    else:
        print("✅ Database already exists")

def setup_config_files():
    """Copy production/template configuration files if they don't exist"""
    print("\nChecking configuration files...")
    
    # config.json - try production first, then template
    config_file = DATA_DIR / "config.json"
    config_production = DATA_DIR / "config.production.json"
    config_template = DATA_DIR / "config.json.template"
    
    if not config_file.exists():
        if config_production.exists():
            print("Creating config.json from production template...")
            shutil.copy(config_production, config_file)
            print("✅ config.json created (edit SMTP settings before production use)")
        elif config_template.exists():
            print("Creating config.json from template...")
            shutil.copy(config_template, config_file)
            print("✅ config.json created")
        else:
            print("⚠️  Warning: No config.json, production, or template found")
    else:
        print("✅ config.json already exists")
    
    # debug_stats.json - try production first, then template
    debug_file = DATA_DIR / "debug_stats.json"
    debug_production = DATA_DIR / "debug_stats.production.json"
    debug_template = DATA_DIR / "debug_stats.json.template"
    
    if not debug_file.exists():
        if debug_production.exists():
            print("Creating debug_stats.json from production template...")
            shutil.copy(debug_production, debug_file)
            print("✅ debug_stats.json created")
        elif debug_template.exists():
            print("Creating debug_stats.json from template...")
            shutil.copy(debug_template, debug_file)
            print("✅ debug_stats.json created")
        else:
            print("⚠️  Warning: No debug_stats.json, production, or template found")
    else:
        print("✅ debug_stats.json already exists")

def create_required_directories():
    """Create required directories if they don't exist"""
    print("\nCreating required directories...")
    
    directories = [
        DATA_DIR / "automation",
        DATA_DIR / "audit",
        DATA_DIR / "outbox",
        DATA_DIR / "outgoing",
        DATA_DIR / "analytics_feeds",
        DATA_DIR / "analytics_metadata",
        DATA_DIR / "analytics_output",
        DATA_DIR / "transaction_replays",
        DATA_DIR / "video_staging",
        BASE_DIR / "Logs" / "Debug Logs",
        BASE_DIR / "Logs" / "RTSP Logs",
        BASE_DIR / "Logs" / "Transaction Logs",
        BASE_DIR / "temp",
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        print(f"✅ {directory.relative_to(BASE_DIR)}")

async def main():
    print("=" * 60)
    print("POS Simulator - First-Time Setup")
    print("=" * 60)
    
    # Create directories
    create_required_directories()
    
    # Setup config files
    setup_config_files()
    
    # Initialize database
    await setup_database()
    
    print("\n" + "=" * 60)
    print("✅ Setup Complete!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Edit data/config.json with your settings")
    print("2. Run the application: python run_app.py")
    print("3. Or use start scripts: .\\start_all.ps1")
    print("\nFor vertical-specific setups (banking, retail, QSR):")
    print("- Configure terminals via the web UI at http://localhost:8090")
    print("- Set transaction modes (random or ai_sync) for each terminal")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())
