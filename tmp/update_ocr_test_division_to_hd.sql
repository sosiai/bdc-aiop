UPDATE bdc_archive
SET division_id = 2, updated_at = now()
WHERE id IN (900001, 990001, 991001, 991002, 991003, 991100);

UPDATE bdc_ocr_template
SET division_id = 2, updated_at = now()
WHERE id IN (900001, 991001, 991002, 991003);

UPDATE bdc_template_version
SET division_id = 2, updated_at = now()
WHERE id IN (900001, 991001, 991002, 991003);

UPDATE bdc_ocr_task
SET division_id = 2, updated_at = now()
WHERE id IN (900001, 990001, 991001, 991002, 991003, 991100);

UPDATE bdc_ocr_subtask
SET division_id = 2, updated_at = now()
WHERE id IN (900001, 990001, 991001, 991002, 991003, 991100);

UPDATE bdc_ocr_result
SET division_id = 2, updated_at = now()
WHERE id IN (900001, 990001, 991001, 991002, 991003, 991100);

UPDATE bdc_ocr_result_fields
SET division_id = 2
WHERE ocr_result_id IN (900001, 990001, 991001, 991002, 991003, 991100);

UPDATE bdc_ocr_result_union
SET division_id = 2
WHERE ocr_result_id IN (900001, 991001, 991002, 991003, 991100);

UPDATE bdc_ocr_lookup_rule
SET division_id = 2, updated_at = now()
WHERE id IN (991100, 991101);
