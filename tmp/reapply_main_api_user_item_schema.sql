BEGIN;

CREATE EXTENSION IF NOT EXISTS pgcrypto;

ALTER TABLE "user"
    ADD COLUMN IF NOT EXISTS created_at TIMESTAMPTZ DEFAULT now();

ALTER TABLE item
    ADD COLUMN IF NOT EXISTS created_at TIMESTAMPTZ DEFAULT now();

DO $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM information_schema.columns
        WHERE table_schema = 'public'
          AND table_name = 'user'
          AND column_name = 'id'
          AND data_type IN ('integer', 'bigint', 'smallint')
    ) THEN
        ALTER TABLE item DROP CONSTRAINT IF EXISTS item_owner_id_fkey;
        ALTER TABLE "user" ALTER COLUMN id DROP DEFAULT;
        ALTER TABLE "user"
            ALTER COLUMN id TYPE uuid
            USING md5(id::text)::uuid;
    END IF;
END $$;

DO $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM information_schema.columns
        WHERE table_schema = 'public'
          AND table_name = 'item'
          AND column_name = 'id'
          AND data_type IN ('integer', 'bigint', 'smallint')
    ) THEN
        ALTER TABLE item ALTER COLUMN id DROP DEFAULT;
        ALTER TABLE item
            ALTER COLUMN id TYPE uuid
            USING md5(id::text)::uuid;
    END IF;
END $$;

DO $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM information_schema.columns
        WHERE table_schema = 'public'
          AND table_name = 'item'
          AND column_name = 'owner_id'
          AND data_type IN ('integer', 'bigint', 'smallint')
    ) THEN
        ALTER TABLE item
            ALTER COLUMN owner_id TYPE uuid
            USING md5(owner_id::text)::uuid;
    END IF;
END $$;

ALTER TABLE "user" ALTER COLUMN id SET DEFAULT gen_random_uuid();
ALTER TABLE item ALTER COLUMN id SET DEFAULT gen_random_uuid();

ALTER TABLE item
    ADD CONSTRAINT item_owner_id_fkey
    FOREIGN KEY (owner_id) REFERENCES "user"(id) ON DELETE CASCADE;

COMMIT;
