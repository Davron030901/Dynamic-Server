#!/bin/bash
set -e

echo "Waiting for database to be ready..."

# Wait for PostgreSQL to be ready
python3 -c "
import time
import psycopg2
import sys

retry = 0
max_retries = 30

while retry < max_retries:
    try:
        conn = psycopg2.connect(
            host='db',
            port=5432,
            user='postgres',
            password='postgres',
            database='dynamic_server'
        )
        conn.close()
        print('Database is ready!')
        break
    except Exception as e:
        retry += 1
        print(f'Database not ready, retrying {retry}/{max_retries}... ({e})')
        time.sleep(2)
        
if retry >= max_retries:
    print('Database connection failed after all retries')
    sys.exit(1)
"

echo "Creating tables directly..."
python3 -c "
from app.database import create_tables
try:
    create_tables()
    print('Tables created successfully')
except Exception as e:
    print(f'Table creation error: {e}')
"

echo "Starting FastAPI server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
