DO $$
DECLARE
  r record;
BEGIN
  FOR r IN
    SELECT table_name
    FROM information_schema.tables
    WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
    ORDER BY table_name
  LOOP
    IF NOT EXISTS (
      SELECT 1
      FROM information_schema.columns
      WHERE table_schema = 'public'
        AND table_name = r.table_name
        AND column_name = 'division_id'
    ) THEN
      EXECUTE format('ALTER TABLE public.%I ADD COLUMN division_id integer DEFAULT 0', r.table_name);
    END IF;

    EXECUTE format('UPDATE public.%I SET division_id = 0 WHERE division_id IS NULL', r.table_name);
    EXECUTE format('ALTER TABLE public.%I ALTER COLUMN division_id SET DEFAULT 0', r.table_name);
    EXECUTE format('ALTER TABLE public.%I ALTER COLUMN division_id SET NOT NULL', r.table_name);
  END LOOP;
END $$;
