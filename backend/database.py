import os
import psycopg2
from psycopg2.extras import RealDictCursor


def get_connection():

    database_url = os.environ.get("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured")

    return psycopg2.connect(
        database_url,
        cursor_factory=RealDictCursor,
        connect_timeout=10
    )


def initialize_database():

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            # CITIZEN ACCOUNTS

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(150) NOT NULL,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # DEPARTMENT ADMIN ACCOUNTS

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS admins (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(150) NOT NULL,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    department VARCHAR(30) NOT NULL
                    CHECK (department IN (
                        'water',
                        'electricity',
                        'roads',
                        'sanitation'
                    ))
                )
            """)

            # CITIZEN COMPLAINTS

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS complaints (
                    id SERIAL PRIMARY KEY,
                    reference_id VARCHAR(50) UNIQUE NOT NULL,
                    user_id INTEGER NOT NULL REFERENCES users(id),
                    title VARCHAR(255) NOT NULL,
                    description TEXT NOT NULL,
                    location TEXT NOT NULL,
                    language VARCHAR(50) NOT NULL,
                    department VARCHAR(30) NOT NULL
                    CHECK (department IN (
                        'water',
                        'electricity',
                        'roads',
                        'sanitation'
                    )),
                    translated_text TEXT,
                    priority_level VARCHAR(20) NOT NULL,
                    priority_score INTEGER NOT NULL
                    CHECK (priority_score BETWEEN 0 AND 100),
                    priority_reasons JSONB,
                    emergency_flag BOOLEAN DEFAULT FALSE,
                    status VARCHAR(30) DEFAULT 'Received'
                    CHECK (status IN (
                        'Received',
                        'In review',
                        'In progress',
                        'Resolved'
                    )),
                    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
                )
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_complaints_department
                ON complaints(department)
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_complaints_user
                ON complaints(user_id)
            """)

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()