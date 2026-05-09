DO $$
DECLARE
  t text;
  tables text[] := ARRAY[
    'bdc_archive_file',
    'bdc_data_source_sql',
    'bdc_ocr_model',
    'bdc_ocr_result_fields',
    'bdc_ocr_return_field',
    'bdc_ocr_subtask',
    'bdc_ocr_subtask_his',
    'bdc_template_field',
    'bdc_template_field_mapping',
    'bdc_template_history',
    'bdc_template_version',
    'bdc_verification_task'
  ];
BEGIN
  FOREACH t IN ARRAY tables LOOP
    IF NOT EXISTS (
      SELECT 1
      FROM information_schema.columns
      WHERE table_schema='public' AND table_name=t AND column_name='division_id'
    ) THEN
      EXECUTE format('ALTER TABLE public.%I ADD COLUMN division_id integer NOT NULL DEFAULT 0', t);
    END IF;
  END LOOP;
END $$;
