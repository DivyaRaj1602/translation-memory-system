import os
import psycopg2

conn = psycopg2.connect(
    host=os.environ.get("DB_HOST", "localhost"),
    port=int(os.environ.get("DB_PORT", 5432)),
    dbname=os.environ.get("DB_NAME", "translation_memory"),
    user=os.environ.get("DB_USER", "headout"),
    password=os.environ.get("DB_PASSWORD")
)

cur = conn.cursor()

# enable pgvector
cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")

# create TM table
cur.execute("""
CREATE TABLE IF NOT EXISTS translation_memory (
    tm_id           SERIAL PRIMARY KEY,
    tuid            VARCHAR(50) UNIQUE,
    source_text     TEXT NOT NULL,
    target_text     TEXT NOT NULL,
    source_lang     VARCHAR(10) DEFAULT 'en-US',
    target_lang     VARCHAR(10) DEFAULT 'fr-FR',
    domain          VARCHAR(100),
    project         VARCHAR(200),
    confidence      FLOAT DEFAULT 1.0,
    created_at      TIMESTAMP,
    updated_at      TIMESTAMP,
    ph_map          JSONB,
    source_embedding VECTOR(768)
);
""")

# exact match index
cur.execute("""
CREATE INDEX IF NOT EXISTS idx_tm_source_text 
ON translation_memory USING hash (source_text);
""")

# domain filter index
cur.execute("""
CREATE INDEX IF NOT EXISTS idx_tm_domain 
ON translation_memory (domain);
""")

conn.commit()
cur.close()
conn.close()

print("DB setup complete.")
