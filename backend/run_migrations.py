#!/usr/bin/env python3
"""
Run Alembic migrations
"""
import subprocess
import sys
import os

def main():
    """Run migrations"""
    print("🔄 Running database migrations...")
    
    try:
        # Run alembic upgrade head
        result = subprocess.run([
            sys.executable, "-m", "alembic", "upgrade", "head"
        ], check=True, capture_output=True, text=True)
        
        print("✅ Migrations completed successfully!")
        print(result.stdout)
        
    except subprocess.CalledProcessError as e:
        print("❌ Migration failed!")
        print("Error:", e.stderr)
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

