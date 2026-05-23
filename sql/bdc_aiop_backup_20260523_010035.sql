--
-- PostgreSQL database dump
--

\restrict NRW2UowHxe1Iaks0INWOpam5G4c9LZ5sbDeAU1x0IOcuH2ZHjeb8ZhO4g4D66pt

-- Dumped from database version 16.14 (Debian 16.14-1.pgdg12+1)
-- Dumped by pg_dump version 16.14 (Debian 16.14-1.pgdg12+1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

ALTER TABLE IF EXISTS ONLY public.item DROP CONSTRAINT IF EXISTS item_owner_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_user_user_group DROP CONSTRAINT IF EXISTS bdc_user_user_group_user_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_user_user_group DROP CONSTRAINT IF EXISTS bdc_user_user_group_group_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_user_role DROP CONSTRAINT IF EXISTS bdc_user_role_user_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_user_role DROP CONSTRAINT IF EXISTS bdc_user_role_role_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_user_group DROP CONSTRAINT IF EXISTS bdc_user_group_created_by_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_user_division DROP CONSTRAINT IF EXISTS bdc_user_division_user_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_user_division DROP CONSTRAINT IF EXISTS bdc_user_division_role_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_user_division DROP CONSTRAINT IF EXISTS bdc_user_division_division_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_template_version DROP CONSTRAINT IF EXISTS bdc_template_version_template_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_template_version DROP CONSTRAINT IF EXISTS bdc_template_version_created_by_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_template_validation DROP CONSTRAINT IF EXISTS bdc_template_validation_validated_by_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_template_validation DROP CONSTRAINT IF EXISTS bdc_template_validation_template_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_template_validation DROP CONSTRAINT IF EXISTS bdc_template_validation_created_by_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_template_validation DROP CONSTRAINT IF EXISTS bdc_template_validation_archive_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_template_history DROP CONSTRAINT IF EXISTS bdc_template_history_template_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_template_history DROP CONSTRAINT IF EXISTS bdc_template_history_operator_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_template_field DROP CONSTRAINT IF EXISTS bdc_template_field_version_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_template_field_mapping DROP CONSTRAINT IF EXISTS bdc_template_field_mapping_template_field_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_system_param DROP CONSTRAINT IF EXISTS bdc_system_param_division_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_role_permission DROP CONSTRAINT IF EXISTS bdc_role_permission_role_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_role_permission DROP CONSTRAINT IF EXISTS bdc_role_permission_permission_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_role_menu DROP CONSTRAINT IF EXISTS bdc_role_menu_role_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_role_menu DROP CONSTRAINT IF EXISTS bdc_role_menu_menu_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_prompt_template DROP CONSTRAINT IF EXISTS bdc_prompt_template_division_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_prompt_template DROP CONSTRAINT IF EXISTS bdc_prompt_template_created_by_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_template DROP CONSTRAINT IF EXISTS bdc_ocr_template_created_by_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_task DROP CONSTRAINT IF EXISTS bdc_ocr_task_template_version_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_task DROP CONSTRAINT IF EXISTS bdc_ocr_task_template_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_task DROP CONSTRAINT IF EXISTS bdc_ocr_task_created_by_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_task DROP CONSTRAINT IF EXISTS bdc_ocr_task_batch_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_subtask DROP CONSTRAINT IF EXISTS bdc_ocr_subtask_template_version_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_subtask DROP CONSTRAINT IF EXISTS bdc_ocr_subtask_task_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_subtask DROP CONSTRAINT IF EXISTS bdc_ocr_subtask_archive_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_return_field DROP CONSTRAINT IF EXISTS bdc_ocr_return_field_template_field_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_result_union DROP CONSTRAINT IF EXISTS bdc_ocr_result_union_ocr_result_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_result DROP CONSTRAINT IF EXISTS bdc_ocr_result_subtask_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_result_fields DROP CONSTRAINT IF EXISTS bdc_ocr_result_fields_ocr_result_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_menu DROP CONSTRAINT IF EXISTS bdc_menu_parent_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_field_conflict DROP CONSTRAINT IF EXISTS bdc_field_conflict_override_user_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_field_conflict DROP CONSTRAINT IF EXISTS bdc_field_conflict_division_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_division DROP CONSTRAINT IF EXISTS bdc_division_parent_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_data_source_sql DROP CONSTRAINT IF EXISTS bdc_data_source_sql_data_source_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_data_source DROP CONSTRAINT IF EXISTS bdc_data_source_division_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_data_source DROP CONSTRAINT IF EXISTS bdc_data_source_created_by_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_business_source DROP CONSTRAINT IF EXISTS bdc_business_source_division_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_business_source DROP CONSTRAINT IF EXISTS bdc_business_source_batch_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_business_field DROP CONSTRAINT IF EXISTS bdc_business_field_division_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_business_field DROP CONSTRAINT IF EXISTS bdc_business_field_created_by_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_audit_log DROP CONSTRAINT IF EXISTS bdc_audit_log_user_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_audit_log DROP CONSTRAINT IF EXISTS bdc_audit_log_division_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_archive_type DROP CONSTRAINT IF EXISTS bdc_archive_type_division_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_archive_type DROP CONSTRAINT IF EXISTS bdc_archive_type_created_by_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_archive_file DROP CONSTRAINT IF EXISTS bdc_archive_file_archive_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_archive DROP CONSTRAINT IF EXISTS bdc_archive_division_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_archive DROP CONSTRAINT IF EXISTS bdc_archive_batch_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_archive_batch DROP CONSTRAINT IF EXISTS bdc_archive_batch_division_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_archive_batch DROP CONSTRAINT IF EXISTS bdc_archive_batch_data_source_sql_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_archive_batch DROP CONSTRAINT IF EXISTS bdc_archive_batch_data_source_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_archive_batch DROP CONSTRAINT IF EXISTS bdc_archive_batch_created_by_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_alert_rule DROP CONSTRAINT IF EXISTS bdc_alert_rule_division_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_alert_record DROP CONSTRAINT IF EXISTS bdc_alert_record_rule_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_alert_record DROP CONSTRAINT IF EXISTS bdc_alert_record_resolved_by_fkey;
ALTER TABLE IF EXISTS ONLY public.bdc_alert_record DROP CONSTRAINT IF EXISTS bdc_alert_record_division_id_fkey;
DROP INDEX IF EXISTS public.ix_user_email;
DROP INDEX IF EXISTS public.ix_bdc_verification_task_is_deleted;
DROP INDEX IF EXISTS public.ix_bdc_prompt_template_is_deleted;
DROP INDEX IF EXISTS public.ix_bdc_prompt_template_category;
DROP INDEX IF EXISTS public.ix_bdc_ocr_subtask_legacy_task_status;
DROP INDEX IF EXISTS public.ix_bdc_ocr_subtask_imgno_ocr_image_type;
DROP INDEX IF EXISTS public.ix_bdc_ocr_subtask_datasource_division_batch;
DROP INDEX IF EXISTS public.ix_bdc_ocr_result_union_review_status;
DROP INDEX IF EXISTS public.ix_bdc_ocr_result_is_processed;
DROP INDEX IF EXISTS public.ix_bdc_ocr_result_imgno;
DROP INDEX IF EXISTS public.ix_bdc_ocr_result_img_type;
DROP INDEX IF EXISTS public.ix_bdc_ocr_result_fields_sync_status;
DROP INDEX IF EXISTS public.ix_bdc_ocr_result_fields_review_status;
DROP INDEX IF EXISTS public.ix_bdc_ocr_result_fields_processed_same_select;
DROP INDEX IF EXISTS public.ix_bdc_ocr_result_fields_issue_category;
DROP INDEX IF EXISTS public.ix_bdc_ocr_result_fields_is_select;
DROP INDEX IF EXISTS public.ix_bdc_ocr_result_fields_img_type_class;
DROP INDEX IF EXISTS public.ix_bdc_ocr_result_fields_field_type_class;
DROP INDEX IF EXISTS public.ix_bdc_ocr_result_fields_business_id;
DROP INDEX IF EXISTS public.ix_bdc_ocr_result_fields_bizid;
DROP INDEX IF EXISTS public.ix_bdc_ocr_result_fields_biz_img_division;
DROP INDEX IF EXISTS public.ix_bdc_ocr_result_datasource_division_batch;
DROP INDEX IF EXISTS public.ix_bdc_ocr_result_bizid;
DROP INDEX IF EXISTS public.ix_bdc_business_source_is_deleted;
DROP INDEX IF EXISTS public.ix_bdc_business_source_division_id_new;
DROP INDEX IF EXISTS public.ix_bdc_business_source_datasource_new;
DROP INDEX IF EXISTS public.ix_bdc_business_source_batch_no;
DROP INDEX IF EXISTS public.ix_bdc_business_source_batch_business_division_dyid;
DROP INDEX IF EXISTS public.ix_bdc_archive_is_deleted;
DROP INDEX IF EXISTS public.ix_bdc_archive_file_ocr_img_type;
DROP INDEX IF EXISTS public.ix_bdc_archive_file_is_deleted;
DROP INDEX IF EXISTS public.ix_bdc_archive_file_imgno;
DROP INDEX IF EXISTS public.ix_bdc_archive_file_has_task;
DROP INDEX IF EXISTS public.ix_bdc_archive_file_division_id_new;
DROP INDEX IF EXISTS public.ix_bdc_archive_file_batch_no;
DROP INDEX IF EXISTS public.ix_bdc_archive_batch_is_deleted;
DROP INDEX IF EXISTS public.ix_bdc_alert_rule_is_deleted;
DROP INDEX IF EXISTS public.idx_result_union_result;
DROP INDEX IF EXISTS public.idx_result_union_field;
DROP INDEX IF EXISTS public.idx_result_union_division;
DROP INDEX IF EXISTS public.idx_result_union_business;
DROP INDEX IF EXISTS public.idx_result_fields_result;
DROP INDEX IF EXISTS public.idx_result_fields_parent;
DROP INDEX IF EXISTS public.idx_result_fields_key;
DROP INDEX IF EXISTS public.idx_ocr_result_subtask;
DROP INDEX IF EXISTS public.idx_ocr_result_parse;
DROP INDEX IF EXISTS public.idx_ocr_result_business;
DROP INDEX IF EXISTS public.idx_ocr_result_audit;
DROP INDEX IF EXISTS public.idx_ocr_result_archive;
DROP INDEX IF EXISTS public.idx_field_mapping_template;
DROP INDEX IF EXISTS public.idx_field_mapping_priority;
DROP INDEX IF EXISTS public.idx_bdc_user_username;
DROP INDEX IF EXISTS public.idx_bdc_user_user_group_user;
DROP INDEX IF EXISTS public.idx_bdc_user_user_group_group;
DROP INDEX IF EXISTS public.idx_bdc_user_role_user;
DROP INDEX IF EXISTS public.idx_bdc_user_role_role;
DROP INDEX IF EXISTS public.idx_bdc_user_group_code;
DROP INDEX IF EXISTS public.idx_bdc_user_division_user;
DROP INDEX IF EXISTS public.idx_bdc_user_division_division;
DROP INDEX IF EXISTS public.idx_bdc_template_version_template;
DROP INDEX IF EXISTS public.idx_bdc_template_version_active;
DROP INDEX IF EXISTS public.idx_bdc_template_validation_template;
DROP INDEX IF EXISTS public.idx_bdc_template_validation_status;
DROP INDEX IF EXISTS public.idx_bdc_template_validation_archive;
DROP INDEX IF EXISTS public.idx_bdc_template_history_template;
DROP INDEX IF EXISTS public.idx_bdc_template_field_version;
DROP INDEX IF EXISTS public.idx_bdc_template_field_business;
DROP INDEX IF EXISTS public.idx_bdc_system_param_key;
DROP INDEX IF EXISTS public.idx_bdc_role_permission_role;
DROP INDEX IF EXISTS public.idx_bdc_prompt_template_type;
DROP INDEX IF EXISTS public.idx_bdc_prompt_template_archive;
DROP INDEX IF EXISTS public.idx_bdc_permission_code;
DROP INDEX IF EXISTS public.idx_bdc_ocr_template_status;
DROP INDEX IF EXISTS public.idx_bdc_ocr_template_archive_type;
DROP INDEX IF EXISTS public.idx_bdc_ocr_task_template_version;
DROP INDEX IF EXISTS public.idx_bdc_ocr_task_status;
DROP INDEX IF EXISTS public.idx_bdc_ocr_task_his_division;
DROP INDEX IF EXISTS public.idx_bdc_ocr_task_his_archived;
DROP INDEX IF EXISTS public.idx_bdc_ocr_task_division;
DROP INDEX IF EXISTS public.idx_bdc_ocr_task_batch;
DROP INDEX IF EXISTS public.idx_bdc_ocr_subtask_task;
DROP INDEX IF EXISTS public.idx_bdc_ocr_subtask_status;
DROP INDEX IF EXISTS public.idx_bdc_ocr_subtask_queue;
DROP INDEX IF EXISTS public.idx_bdc_ocr_subtask_his_task;
DROP INDEX IF EXISTS public.idx_bdc_ocr_subtask_his_archived;
DROP INDEX IF EXISTS public.idx_bdc_ocr_subtask_business;
DROP INDEX IF EXISTS public.idx_bdc_ocr_return_field_template_field;
DROP INDEX IF EXISTS public.idx_bdc_ocr_model_provider;
DROP INDEX IF EXISTS public.idx_bdc_interface_config_type;
DROP INDEX IF EXISTS public.idx_bdc_interface_config_code;
DROP INDEX IF EXISTS public.idx_bdc_field_conflict_field;
DROP INDEX IF EXISTS public.idx_bdc_field_conflict_business;
DROP INDEX IF EXISTS public.idx_bdc_data_source_sql_type;
DROP INDEX IF EXISTS public.idx_bdc_data_source_sql_source;
DROP INDEX IF EXISTS public.idx_bdc_data_source_public;
DROP INDEX IF EXISTS public.idx_bdc_data_source_division;
DROP INDEX IF EXISTS public.idx_bdc_business_source_division;
DROP INDEX IF EXISTS public.idx_bdc_business_source_datasource;
DROP INDEX IF EXISTS public.idx_bdc_business_source_business;
DROP INDEX IF EXISTS public.idx_bdc_business_source_batch;
DROP INDEX IF EXISTS public.idx_bdc_business_field_type;
DROP INDEX IF EXISTS public.idx_bdc_business_field_enum;
DROP INDEX IF EXISTS public.idx_bdc_business_field_division;
DROP INDEX IF EXISTS public.idx_bdc_audit_log_user;
DROP INDEX IF EXISTS public.idx_bdc_audit_log_resource;
DROP INDEX IF EXISTS public.idx_bdc_audit_log_operation;
DROP INDEX IF EXISTS public.idx_bdc_audit_log_division;
DROP INDEX IF EXISTS public.idx_bdc_audit_log_created;
DROP INDEX IF EXISTS public.idx_bdc_archive_type_division;
DROP INDEX IF EXISTS public.idx_bdc_archive_type_code;
DROP INDEX IF EXISTS public.idx_bdc_archive_type;
DROP INDEX IF EXISTS public.idx_bdc_archive_fileuuid;
DROP INDEX IF EXISTS public.idx_bdc_archive_file_status;
DROP INDEX IF EXISTS public.idx_bdc_archive_file_archive;
DROP INDEX IF EXISTS public.idx_bdc_archive_division;
DROP INDEX IF EXISTS public.idx_bdc_archive_datasource;
DROP INDEX IF EXISTS public.idx_bdc_archive_business;
DROP INDEX IF EXISTS public.idx_bdc_archive_batch_status;
DROP INDEX IF EXISTS public.idx_bdc_archive_batch_source_sql;
DROP INDEX IF EXISTS public.idx_bdc_archive_batch_division;
DROP INDEX IF EXISTS public.idx_bdc_archive_batch;
DROP INDEX IF EXISTS public.idx_bdc_alert_rule_type;
DROP INDEX IF EXISTS public.idx_bdc_alert_rule_division;
DROP INDEX IF EXISTS public.idx_bdc_alert_record_rule;
DROP INDEX IF EXISTS public.idx_bdc_alert_record_division;
DROP INDEX IF EXISTS public.idx_archive_batch_category;
ALTER TABLE IF EXISTS ONLY public."user" DROP CONSTRAINT IF EXISTS user_pkey;
ALTER TABLE IF EXISTS ONLY public.item DROP CONSTRAINT IF EXISTS item_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_verification_task DROP CONSTRAINT IF EXISTS bdc_verification_task_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_user DROP CONSTRAINT IF EXISTS bdc_user_username_key;
ALTER TABLE IF EXISTS ONLY public.bdc_user_user_group DROP CONSTRAINT IF EXISTS bdc_user_user_group_user_id_group_id_key;
ALTER TABLE IF EXISTS ONLY public.bdc_user_user_group DROP CONSTRAINT IF EXISTS bdc_user_user_group_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_user_role DROP CONSTRAINT IF EXISTS bdc_user_role_user_id_role_id_key;
ALTER TABLE IF EXISTS ONLY public.bdc_user_role DROP CONSTRAINT IF EXISTS bdc_user_role_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_user DROP CONSTRAINT IF EXISTS bdc_user_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_user_group DROP CONSTRAINT IF EXISTS bdc_user_group_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_user_division DROP CONSTRAINT IF EXISTS bdc_user_division_user_id_division_id_key;
ALTER TABLE IF EXISTS ONLY public.bdc_user_division DROP CONSTRAINT IF EXISTS bdc_user_division_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_template_version DROP CONSTRAINT IF EXISTS bdc_template_version_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_template_validation DROP CONSTRAINT IF EXISTS bdc_template_validation_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_template_history DROP CONSTRAINT IF EXISTS bdc_template_history_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_template_field DROP CONSTRAINT IF EXISTS bdc_template_field_version_id_business_field_id_key;
ALTER TABLE IF EXISTS ONLY public.bdc_template_field DROP CONSTRAINT IF EXISTS bdc_template_field_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_template_field_mapping DROP CONSTRAINT IF EXISTS bdc_template_field_mapping_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_system_param DROP CONSTRAINT IF EXISTS bdc_system_param_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_system_param DROP CONSTRAINT IF EXISTS bdc_system_param_param_key_key;
ALTER TABLE IF EXISTS ONLY public.bdc_role DROP CONSTRAINT IF EXISTS bdc_role_role_code_key;
ALTER TABLE IF EXISTS ONLY public.bdc_role DROP CONSTRAINT IF EXISTS bdc_role_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_role_permission DROP CONSTRAINT IF EXISTS bdc_role_permission_role_id_permission_id_key;
ALTER TABLE IF EXISTS ONLY public.bdc_role_permission DROP CONSTRAINT IF EXISTS bdc_role_permission_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_role_menu DROP CONSTRAINT IF EXISTS bdc_role_menu_role_id_menu_id_key;
ALTER TABLE IF EXISTS ONLY public.bdc_role_menu DROP CONSTRAINT IF EXISTS bdc_role_menu_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_prompt_template DROP CONSTRAINT IF EXISTS bdc_prompt_template_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_permission DROP CONSTRAINT IF EXISTS bdc_permission_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_permission DROP CONSTRAINT IF EXISTS bdc_permission_perm_code_key;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_template DROP CONSTRAINT IF EXISTS bdc_ocr_template_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_task DROP CONSTRAINT IF EXISTS bdc_ocr_task_task_no_key;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_task DROP CONSTRAINT IF EXISTS bdc_ocr_task_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_task_his DROP CONSTRAINT IF EXISTS bdc_ocr_task_his_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_subtask DROP CONSTRAINT IF EXISTS bdc_ocr_subtask_subtask_no_key;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_subtask DROP CONSTRAINT IF EXISTS bdc_ocr_subtask_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_subtask_his DROP CONSTRAINT IF EXISTS bdc_ocr_subtask_his_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_return_field DROP CONSTRAINT IF EXISTS bdc_ocr_return_field_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_result_union DROP CONSTRAINT IF EXISTS bdc_ocr_result_union_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_result DROP CONSTRAINT IF EXISTS bdc_ocr_result_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_result_fields DROP CONSTRAINT IF EXISTS bdc_ocr_result_fields_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_ocr_model DROP CONSTRAINT IF EXISTS bdc_ocr_model_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_menu DROP CONSTRAINT IF EXISTS bdc_menu_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_menu DROP CONSTRAINT IF EXISTS bdc_menu_code_key;
ALTER TABLE IF EXISTS ONLY public.bdc_interface_config DROP CONSTRAINT IF EXISTS bdc_interface_config_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_interface_config DROP CONSTRAINT IF EXISTS bdc_interface_config_interface_code_key;
ALTER TABLE IF EXISTS ONLY public.bdc_field_conflict DROP CONSTRAINT IF EXISTS bdc_field_conflict_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_division DROP CONSTRAINT IF EXISTS bdc_division_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_division DROP CONSTRAINT IF EXISTS bdc_division_division_code_key;
ALTER TABLE IF EXISTS ONLY public.bdc_data_source_sql DROP CONSTRAINT IF EXISTS bdc_data_source_sql_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_data_source DROP CONSTRAINT IF EXISTS bdc_data_source_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_business_source DROP CONSTRAINT IF EXISTS bdc_business_source_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_business_source DROP CONSTRAINT IF EXISTS bdc_business_source_batch_id_business_id_datasource_key;
ALTER TABLE IF EXISTS ONLY public.bdc_business_field DROP CONSTRAINT IF EXISTS bdc_business_field_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_business_field DROP CONSTRAINT IF EXISTS bdc_business_field_field_code_key;
ALTER TABLE IF EXISTS ONLY public.bdc_audit_log DROP CONSTRAINT IF EXISTS bdc_audit_log_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_archive_type DROP CONSTRAINT IF EXISTS bdc_archive_type_type_code_key;
ALTER TABLE IF EXISTS ONLY public.bdc_archive_type DROP CONSTRAINT IF EXISTS bdc_archive_type_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_archive DROP CONSTRAINT IF EXISTS bdc_archive_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_archive_file DROP CONSTRAINT IF EXISTS bdc_archive_file_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_archive_file DROP CONSTRAINT IF EXISTS bdc_archive_file_file_uuid_key;
ALTER TABLE IF EXISTS ONLY public.bdc_archive DROP CONSTRAINT IF EXISTS bdc_archive_business_id_archive_type_datasource_archive_cod_key;
ALTER TABLE IF EXISTS ONLY public.bdc_archive_batch DROP CONSTRAINT IF EXISTS bdc_archive_batch_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_archive_batch DROP CONSTRAINT IF EXISTS bdc_archive_batch_batch_no_key;
ALTER TABLE IF EXISTS ONLY public.bdc_alert_rule DROP CONSTRAINT IF EXISTS bdc_alert_rule_pkey;
ALTER TABLE IF EXISTS ONLY public.bdc_alert_record DROP CONSTRAINT IF EXISTS bdc_alert_record_pkey;
ALTER TABLE IF EXISTS public.bdc_verification_task ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_user_user_group ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_user_role ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_user_group ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_user_division ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_user ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_template_version ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_template_validation ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_template_history ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_template_field_mapping ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_template_field ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_system_param ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_role_permission ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_role_menu ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_role ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_prompt_template ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_permission ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_ocr_template ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_ocr_task_his ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_ocr_task ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_ocr_subtask_his ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_ocr_subtask ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_ocr_return_field ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_ocr_result_union ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_ocr_result_fields ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_ocr_result ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_ocr_model ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_menu ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_interface_config ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_field_conflict ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_division ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_data_source_sql ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_data_source ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_business_source ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_business_field ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_audit_log ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_archive_type ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_archive_file ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_archive_batch ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_archive ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_alert_rule ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bdc_alert_record ALTER COLUMN id DROP DEFAULT;
DROP TABLE IF EXISTS public."user";
DROP TABLE IF EXISTS public.item;
DROP SEQUENCE IF EXISTS public.bdc_verification_task_id_seq;
DROP TABLE IF EXISTS public.bdc_verification_task;
DROP SEQUENCE IF EXISTS public.bdc_user_user_group_id_seq;
DROP TABLE IF EXISTS public.bdc_user_user_group;
DROP SEQUENCE IF EXISTS public.bdc_user_role_id_seq;
DROP TABLE IF EXISTS public.bdc_user_role;
DROP SEQUENCE IF EXISTS public.bdc_user_id_seq;
DROP SEQUENCE IF EXISTS public.bdc_user_group_id_seq;
DROP TABLE IF EXISTS public.bdc_user_group;
DROP SEQUENCE IF EXISTS public.bdc_user_division_id_seq;
DROP TABLE IF EXISTS public.bdc_user_division;
DROP TABLE IF EXISTS public.bdc_user;
DROP SEQUENCE IF EXISTS public.bdc_template_version_id_seq;
DROP TABLE IF EXISTS public.bdc_template_version;
DROP SEQUENCE IF EXISTS public.bdc_template_validation_id_seq;
DROP TABLE IF EXISTS public.bdc_template_validation;
DROP SEQUENCE IF EXISTS public.bdc_template_history_id_seq;
DROP TABLE IF EXISTS public.bdc_template_history;
DROP SEQUENCE IF EXISTS public.bdc_template_field_mapping_id_seq;
DROP TABLE IF EXISTS public.bdc_template_field_mapping;
DROP SEQUENCE IF EXISTS public.bdc_template_field_id_seq;
DROP TABLE IF EXISTS public.bdc_template_field;
DROP SEQUENCE IF EXISTS public.bdc_system_param_id_seq;
DROP TABLE IF EXISTS public.bdc_system_param;
DROP SEQUENCE IF EXISTS public.bdc_role_permission_id_seq;
DROP TABLE IF EXISTS public.bdc_role_permission;
DROP SEQUENCE IF EXISTS public.bdc_role_menu_id_seq;
DROP TABLE IF EXISTS public.bdc_role_menu;
DROP SEQUENCE IF EXISTS public.bdc_role_id_seq;
DROP TABLE IF EXISTS public.bdc_role;
DROP SEQUENCE IF EXISTS public.bdc_prompt_template_id_seq;
DROP TABLE IF EXISTS public.bdc_prompt_template;
DROP SEQUENCE IF EXISTS public.bdc_permission_id_seq;
DROP TABLE IF EXISTS public.bdc_permission;
DROP SEQUENCE IF EXISTS public.bdc_ocr_template_id_seq;
DROP TABLE IF EXISTS public.bdc_ocr_template;
DROP SEQUENCE IF EXISTS public.bdc_ocr_task_id_seq;
DROP SEQUENCE IF EXISTS public.bdc_ocr_task_his_id_seq;
DROP TABLE IF EXISTS public.bdc_ocr_task_his;
DROP TABLE IF EXISTS public.bdc_ocr_task;
DROP SEQUENCE IF EXISTS public.bdc_ocr_subtask_id_seq;
DROP SEQUENCE IF EXISTS public.bdc_ocr_subtask_his_id_seq;
DROP TABLE IF EXISTS public.bdc_ocr_subtask_his;
DROP TABLE IF EXISTS public.bdc_ocr_subtask;
DROP SEQUENCE IF EXISTS public.bdc_ocr_return_field_id_seq;
DROP TABLE IF EXISTS public.bdc_ocr_return_field;
DROP SEQUENCE IF EXISTS public.bdc_ocr_result_union_id_seq;
DROP TABLE IF EXISTS public.bdc_ocr_result_union;
DROP SEQUENCE IF EXISTS public.bdc_ocr_result_id_seq;
DROP SEQUENCE IF EXISTS public.bdc_ocr_result_fields_id_seq;
DROP TABLE IF EXISTS public.bdc_ocr_result_fields;
DROP TABLE IF EXISTS public.bdc_ocr_result;
DROP SEQUENCE IF EXISTS public.bdc_ocr_model_id_seq;
DROP TABLE IF EXISTS public.bdc_ocr_model;
DROP SEQUENCE IF EXISTS public.bdc_menu_id_seq;
DROP TABLE IF EXISTS public.bdc_menu;
DROP SEQUENCE IF EXISTS public.bdc_interface_config_id_seq;
DROP TABLE IF EXISTS public.bdc_interface_config;
DROP SEQUENCE IF EXISTS public.bdc_field_conflict_id_seq;
DROP TABLE IF EXISTS public.bdc_field_conflict;
DROP SEQUENCE IF EXISTS public.bdc_division_id_seq;
DROP TABLE IF EXISTS public.bdc_division;
DROP SEQUENCE IF EXISTS public.bdc_data_source_sql_id_seq;
DROP TABLE IF EXISTS public.bdc_data_source_sql;
DROP SEQUENCE IF EXISTS public.bdc_data_source_id_seq;
DROP TABLE IF EXISTS public.bdc_data_source;
DROP SEQUENCE IF EXISTS public.bdc_business_source_id_seq;
DROP TABLE IF EXISTS public.bdc_business_source;
DROP SEQUENCE IF EXISTS public.bdc_business_field_id_seq;
DROP TABLE IF EXISTS public.bdc_business_field;
DROP SEQUENCE IF EXISTS public.bdc_audit_log_id_seq;
DROP TABLE IF EXISTS public.bdc_audit_log;
DROP SEQUENCE IF EXISTS public.bdc_archive_type_id_seq;
DROP TABLE IF EXISTS public.bdc_archive_type;
DROP SEQUENCE IF EXISTS public.bdc_archive_id_seq;
DROP SEQUENCE IF EXISTS public.bdc_archive_file_id_seq;
DROP TABLE IF EXISTS public.bdc_archive_file;
DROP SEQUENCE IF EXISTS public.bdc_archive_batch_id_seq;
DROP TABLE IF EXISTS public.bdc_archive_batch;
DROP TABLE IF EXISTS public.bdc_archive;
DROP SEQUENCE IF EXISTS public.bdc_alert_rule_id_seq;
DROP TABLE IF EXISTS public.bdc_alert_rule;
DROP SEQUENCE IF EXISTS public.bdc_alert_record_id_seq;
DROP TABLE IF EXISTS public.bdc_alert_record;
DROP TYPE IF EXISTS public.versionchangetype;
DROP TYPE IF EXISTS public.templatestatus;
DROP TYPE IF EXISTS public.tasktype;
DROP TYPE IF EXISTS public.taskstatus;
DROP TYPE IF EXISTS public.subtaskstatus;
DROP TYPE IF EXISTS public.satisfactionrating;
DROP TYPE IF EXISTS public.modelprovider;
-- *not* dropping schema, since initdb creates it
--
-- Name: public; Type: SCHEMA; Schema: -; Owner: postgres
--

-- *not* creating schema, since initdb creates it


ALTER SCHEMA public OWNER TO postgres;

--
-- Name: SCHEMA public; Type: COMMENT; Schema: -; Owner: postgres
--

COMMENT ON SCHEMA public IS '';


--
-- Name: modelprovider; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.modelprovider AS ENUM (
    'internal',
    'ollama',
    'custom',
    'paddleocr',
    'OLLAMA'
);


ALTER TYPE public.modelprovider OWNER TO postgres;

--
-- Name: satisfactionrating; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.satisfactionrating AS ENUM (
    'satisfied',
    'neutral',
    'unsatisfied'
);


ALTER TYPE public.satisfactionrating OWNER TO postgres;

--
-- Name: subtaskstatus; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.subtaskstatus AS ENUM (
    'PENDING',
    'PROCESSING',
    'COMPLETED',
    'FAILED',
    'CANCELLED'
);


ALTER TYPE public.subtaskstatus OWNER TO postgres;

--
-- Name: taskstatus; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.taskstatus AS ENUM (
    'PENDING',
    'PROCESSING',
    'COMPLETED',
    'FAILED',
    'PAUSED',
    'CANCELLED'
);


ALTER TYPE public.taskstatus OWNER TO postgres;

--
-- Name: tasktype; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.tasktype AS ENUM (
    'validation',
    'batch',
    'VALIDATION',
    'BATCH'
);


ALTER TYPE public.tasktype OWNER TO postgres;

--
-- Name: templatestatus; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.templatestatus AS ENUM (
    'draft',
    'official',
    'deprecated',
    'DRAFT'
);


ALTER TYPE public.templatestatus OWNER TO postgres;

--
-- Name: versionchangetype; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.versionchangetype AS ENUM (
    'major',
    'minor',
    'patch',
    'MAJOR',
    'MINOR',
    'PATCH'
);


ALTER TYPE public.versionchangetype OWNER TO postgres;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: bdc_alert_record; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_alert_record (
    id integer NOT NULL,
    rule_id bigint,
    alert_type character varying(50) NOT NULL,
    trigger_value numeric NOT NULL,
    threshold_value numeric NOT NULL,
    message character varying(500) NOT NULL,
    is_resolved boolean DEFAULT false,
    resolved_at timestamp with time zone,
    resolved_by bigint,
    division_id bigint,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp without time zone
);


ALTER TABLE public.bdc_alert_record OWNER TO postgres;

--
-- Name: bdc_alert_record_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_alert_record_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_alert_record_id_seq OWNER TO postgres;

--
-- Name: bdc_alert_record_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_alert_record_id_seq OWNED BY public.bdc_alert_record.id;


--
-- Name: bdc_alert_rule; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_alert_rule (
    id integer NOT NULL,
    rule_name character varying(100) NOT NULL,
    alert_type character varying(50) NOT NULL,
    threshold_value numeric NOT NULL,
    threshold_period_minutes integer DEFAULT 5,
    enabled boolean DEFAULT true,
    division_id bigint,
    notify_emails character varying(500),
    description text,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    is_deleted boolean DEFAULT false NOT NULL,
    deleted_at timestamp without time zone
);


ALTER TABLE public.bdc_alert_rule OWNER TO postgres;

--
-- Name: bdc_alert_rule_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_alert_rule_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_alert_rule_id_seq OWNER TO postgres;

--
-- Name: bdc_alert_rule_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_alert_rule_id_seq OWNED BY public.bdc_alert_rule.id;


--
-- Name: bdc_archive; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_archive (
    id bigint NOT NULL,
    business_id character varying(100) NOT NULL,
    business_type character varying(50) NOT NULL,
    division_id bigint NOT NULL,
    archive_type character varying(50) NOT NULL,
    batch_id bigint,
    archive_code character varying(100),
    archive_title character varying(200),
    datasource character varying(20) NOT NULL,
    page_count integer DEFAULT 0,
    has_file boolean DEFAULT false,
    file_status character varying(20) DEFAULT 'PENDING'::character varying,
    preprocess_fail_reason text,
    source_data json,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    is_deleted boolean DEFAULT false NOT NULL,
    deleted_at timestamp without time zone,
    archive_type_name character varying(100)
);


ALTER TABLE public.bdc_archive OWNER TO postgres;

--
-- Name: bdc_archive_batch; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_archive_batch (
    id bigint NOT NULL,
    batch_no character varying(50) NOT NULL,
    batch_name character varying(200) NOT NULL,
    division_id bigint NOT NULL,
    data_source_id bigint,
    data_source_sql_id bigint,
    source_type character varying(20) NOT NULL,
    archive_type character varying(50),
    query_conditions json,
    total_count integer DEFAULT 0,
    status character varying(20) DEFAULT 'PENDING'::character varying,
    created_by bigint,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    category character varying(20) DEFAULT 'registered'::character varying,
    is_deleted boolean DEFAULT false NOT NULL,
    deleted_at timestamp without time zone,
    archive_type_name character varying(100),
    processed_count integer DEFAULT 0,
    success_count integer DEFAULT 0,
    failed_count integer DEFAULT 0,
    no_file_count integer DEFAULT 0,
    last_progress_at timestamp without time zone
);


ALTER TABLE public.bdc_archive_batch OWNER TO postgres;

--
-- Name: bdc_archive_batch_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_archive_batch_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_archive_batch_id_seq OWNER TO postgres;

--
-- Name: bdc_archive_batch_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_archive_batch_id_seq OWNED BY public.bdc_archive_batch.id;


--
-- Name: bdc_archive_file; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_archive_file (
    id bigint NOT NULL,
    archive_id bigint NOT NULL,
    file_uuid character varying(100) NOT NULL,
    file_name character varying(255) NOT NULL,
    file_path character varying(500),
    file_size bigint,
    file_type character varying(50),
    page_number integer DEFAULT 1,
    width integer,
    height integer,
    dpi integer,
    is_preprocessed boolean DEFAULT false,
    preprocess_params json,
    storage_location character varying(50),
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    is_deleted boolean DEFAULT false NOT NULL,
    deleted_at timestamp without time zone,
    division_id integer DEFAULT 0 NOT NULL,
    instid character varying(100),
    itemid character varying(100),
    itemname text,
    showname text,
    pageno character varying(20) DEFAULT 0,
    imgno character varying(20) DEFAULT 0,
    cred_id character varying(100),
    cred_name character varying(255),
    ocr_img_type character varying(50),
    dyid character varying(100),
    img_urls text,
    ocr_type character varying(50),
    has_task boolean DEFAULT false,
    img_width integer,
    img_height integer,
    batch_no character varying(100)
);


ALTER TABLE public.bdc_archive_file OWNER TO postgres;

--
-- Name: bdc_archive_file_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_archive_file_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_archive_file_id_seq OWNER TO postgres;

--
-- Name: bdc_archive_file_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_archive_file_id_seq OWNED BY public.bdc_archive_file.id;


--
-- Name: bdc_archive_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_archive_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_archive_id_seq OWNER TO postgres;

--
-- Name: bdc_archive_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_archive_id_seq OWNED BY public.bdc_archive.id;


--
-- Name: bdc_archive_type; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_archive_type (
    id bigint NOT NULL,
    type_code character varying(50) NOT NULL,
    type_name character varying(100) NOT NULL,
    category character varying(50),
    parent_code character varying(50),
    match_keywords json,
    match_logic character varying(20) DEFAULT 'any'::character varying,
    priority integer DEFAULT 0,
    sort_order integer DEFAULT 0,
    is_public boolean DEFAULT true,
    division_id bigint,
    is_active boolean DEFAULT true,
    created_by bigint,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    exclude_keywords json
);


ALTER TABLE public.bdc_archive_type OWNER TO postgres;

--
-- Name: bdc_archive_type_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_archive_type_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_archive_type_id_seq OWNER TO postgres;

--
-- Name: bdc_archive_type_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_archive_type_id_seq OWNED BY public.bdc_archive_type.id;


--
-- Name: bdc_audit_log; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_audit_log (
    id bigint NOT NULL,
    user_id bigint,
    division_id bigint,
    operation character varying(50) NOT NULL,
    resource_type character varying(50) NOT NULL,
    resource_id bigint,
    request_url character varying(500),
    request_method character varying(10),
    request_params json,
    response_status integer,
    error_message text,
    ip_address character varying(45),
    user_agent character varying(500),
    duration_ms integer,
    created_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.bdc_audit_log OWNER TO postgres;

--
-- Name: bdc_audit_log_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_audit_log_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_audit_log_id_seq OWNER TO postgres;

--
-- Name: bdc_audit_log_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_audit_log_id_seq OWNED BY public.bdc_audit_log.id;


--
-- Name: bdc_business_field; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_business_field (
    id bigint NOT NULL,
    field_code character varying(50) NOT NULL,
    field_name character varying(100) NOT NULL,
    field_type character varying(20) NOT NULL,
    field_category character varying(50),
    description text,
    validation_rule character varying(500),
    example_value character varying(200),
    is_enum boolean DEFAULT false,
    enum_values json,
    enum_description text,
    is_public boolean DEFAULT true,
    division_id bigint,
    is_active boolean DEFAULT true,
    sort_order integer DEFAULT 0,
    created_by bigint,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.bdc_business_field OWNER TO postgres;

--
-- Name: bdc_business_field_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_business_field_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_business_field_id_seq OWNER TO postgres;

--
-- Name: bdc_business_field_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_business_field_id_seq OWNED BY public.bdc_business_field.id;


--
-- Name: bdc_business_source; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_business_source (
    id bigint NOT NULL,
    batch_id bigint NOT NULL,
    business_id character varying(100) NOT NULL,
    business_type character varying(50) NOT NULL,
    datasource character varying(20) NOT NULL,
    dyid character varying(100),
    maintype_id character varying(50),
    maintype_name character varying(100),
    subtype_id character varying(50),
    subtype_name character varying(100),
    is_archive_gen boolean DEFAULT false,
    division_id bigint NOT NULL,
    source_data json,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    is_deleted boolean DEFAULT false NOT NULL,
    deleted_at timestamp without time zone,
    batch_no character varying(100),
    bizno character varying(100),
    main_type_name character varying(200),
    is_finish boolean DEFAULT false NOT NULL,
    legacy_source_id character varying(100)
);


ALTER TABLE public.bdc_business_source OWNER TO postgres;

--
-- Name: bdc_business_source_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_business_source_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_business_source_id_seq OWNER TO postgres;

--
-- Name: bdc_business_source_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_business_source_id_seq OWNED BY public.bdc_business_source.id;


--
-- Name: bdc_data_source; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_data_source (
    id bigint NOT NULL,
    name character varying(100) NOT NULL,
    division_id bigint,
    is_public boolean DEFAULT false,
    db_type character varying(20) NOT NULL,
    host character varying(255) NOT NULL,
    port integer NOT NULL,
    database_name character varying(100) NOT NULL,
    username character varying(100) NOT NULL,
    password_enc character varying(500) NOT NULL,
    connection_url character varying(500),
    schema_name character varying(100),
    is_active boolean DEFAULT true,
    last_test_at timestamp with time zone,
    last_test_status character varying(20),
    created_by bigint,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    fetch_url character varying(500),
    fetch_headers json,
    fetch_cookies character varying(1000),
    fetch_timeout integer DEFAULT 30,
    fetch_retry_count integer DEFAULT 3,
    fetch_retry_delay integer DEFAULT 2
);


ALTER TABLE public.bdc_data_source OWNER TO postgres;

--
-- Name: bdc_data_source_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_data_source_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_data_source_id_seq OWNER TO postgres;

--
-- Name: bdc_data_source_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_data_source_id_seq OWNED BY public.bdc_data_source.id;


--
-- Name: bdc_data_source_sql; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_data_source_sql (
    id bigint NOT NULL,
    data_source_id bigint NOT NULL,
    source_type character varying(20) NOT NULL,
    archive_type character varying(50) NOT NULL,
    sql_template text NOT NULL,
    params_schema json,
    result_schema json,
    description text,
    is_active boolean DEFAULT true,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    division_id integer DEFAULT 0 NOT NULL
);


ALTER TABLE public.bdc_data_source_sql OWNER TO postgres;

--
-- Name: bdc_data_source_sql_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_data_source_sql_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_data_source_sql_id_seq OWNER TO postgres;

--
-- Name: bdc_data_source_sql_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_data_source_sql_id_seq OWNED BY public.bdc_data_source_sql.id;


--
-- Name: bdc_division; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_division (
    id bigint NOT NULL,
    division_code character varying(20) NOT NULL,
    division_name character varying(100) NOT NULL,
    parent_id bigint,
    level integer DEFAULT 1 NOT NULL,
    is_active boolean DEFAULT true,
    sort_order integer DEFAULT 0,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    is_deleted boolean DEFAULT false NOT NULL,
    deleted_at timestamp without time zone
);


ALTER TABLE public.bdc_division OWNER TO postgres;

--
-- Name: bdc_division_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_division_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_division_id_seq OWNER TO postgres;

--
-- Name: bdc_division_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_division_id_seq OWNED BY public.bdc_division.id;


--
-- Name: bdc_field_conflict; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_field_conflict (
    id bigint NOT NULL,
    business_id character varying(100) NOT NULL,
    division_id bigint NOT NULL,
    field_name character varying(100) NOT NULL,
    conflict_values json NOT NULL,
    selected_value text NOT NULL,
    selected_source character varying(100),
    select_reason character varying(50),
    manual_override boolean DEFAULT false,
    override_user_id bigint,
    audit_log json,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.bdc_field_conflict OWNER TO postgres;

--
-- Name: bdc_field_conflict_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_field_conflict_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_field_conflict_id_seq OWNER TO postgres;

--
-- Name: bdc_field_conflict_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_field_conflict_id_seq OWNED BY public.bdc_field_conflict.id;


--
-- Name: bdc_interface_config; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_interface_config (
    id bigint NOT NULL,
    interface_code character varying(50) NOT NULL,
    interface_name character varying(100) NOT NULL,
    interface_type character varying(20) NOT NULL,
    endpoint_url character varying(500) NOT NULL,
    request_method character varying(10) DEFAULT 'POST'::character varying,
    request_headers json,
    auth_type character varying(20),
    auth_config json,
    timeout_seconds integer DEFAULT 30,
    retry_count integer DEFAULT 3,
    is_active boolean DEFAULT true,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.bdc_interface_config OWNER TO postgres;

--
-- Name: bdc_interface_config_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_interface_config_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_interface_config_id_seq OWNER TO postgres;

--
-- Name: bdc_interface_config_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_interface_config_id_seq OWNED BY public.bdc_interface_config.id;


--
-- Name: bdc_menu; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_menu (
    id bigint NOT NULL,
    name character varying(100) NOT NULL,
    code character varying(50) NOT NULL,
    path character varying(255),
    component character varying(255),
    icon character varying(50),
    order_num integer DEFAULT 0,
    menu_type character varying(20) NOT NULL,
    parent_id bigint,
    is_visible boolean DEFAULT true,
    is_cache boolean DEFAULT false,
    is_affix boolean DEFAULT false,
    description text,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    is_deleted boolean DEFAULT false NOT NULL,
    deleted_at timestamp without time zone
);


ALTER TABLE public.bdc_menu OWNER TO postgres;

--
-- Name: bdc_menu_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_menu_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_menu_id_seq OWNER TO postgres;

--
-- Name: bdc_menu_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_menu_id_seq OWNED BY public.bdc_menu.id;


--
-- Name: bdc_ocr_model; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_ocr_model (
    id bigint NOT NULL,
    model_name character varying(100) NOT NULL,
    provider character varying(20) NOT NULL,
    endpoint_url character varying(500),
    request_headers json,
    auth_type character varying(20),
    auth_config json,
    timeout_seconds integer DEFAULT 30,
    is_active boolean DEFAULT true,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    division_id integer DEFAULT 0 NOT NULL
);


ALTER TABLE public.bdc_ocr_model OWNER TO postgres;

--
-- Name: bdc_ocr_model_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_ocr_model_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_ocr_model_id_seq OWNER TO postgres;

--
-- Name: bdc_ocr_model_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_ocr_model_id_seq OWNED BY public.bdc_ocr_model.id;


--
-- Name: bdc_ocr_result; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_ocr_result (
    id bigint NOT NULL,
    subtask_id bigint NOT NULL,
    business_id character varying(100) NOT NULL,
    business_type character varying(50),
    division_id bigint NOT NULL,
    archive_id bigint,
    archive_type character varying(50),
    archive_code character varying(100),
    archive_file_uuids jsonb,
    template_version_id bigint,
    ocr_result_json jsonb NOT NULL,
    parse_status character varying(20) DEFAULT 'pending'::character varying,
    parse_error text,
    audit_status character varying(20) DEFAULT 'pending'::character varying,
    audit_type character varying(20) DEFAULT 'auto'::character varying,
    audit_rule character varying(100),
    audited_by integer,
    audited_at timestamp with time zone,
    audit_comment text,
    is_synced boolean DEFAULT false,
    synced_at timestamp with time zone,
    sync_fail_reason text,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone,
    ocr_template_id bigint,
    bizid character varying(100),
    dyid character varying(100),
    img_type character varying(50),
    imgno character varying(100),
    datasource character varying(50),
    img_urls text,
    img_urls_n text,
    batch_no character varying(100),
    is_processed integer DEFAULT 0 NOT NULL,
    img_ids text,
    img_uuids text,
    img_batch integer DEFAULT 1 NOT NULL
);


ALTER TABLE public.bdc_ocr_result OWNER TO postgres;

--
-- Name: bdc_ocr_result_fields; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_ocr_result_fields (
    id bigint NOT NULL,
    ocr_result_id bigint NOT NULL,
    field_key character varying(100) NOT NULL,
    field_category character varying(20) DEFAULT 'SCALAR'::character varying NOT NULL,
    field_value text,
    field_confidence double precision,
    field_bbox jsonb,
    field_page integer,
    parent_key character varying(100),
    line_index integer DEFAULT 0,
    audit_status character varying(20) DEFAULT 'pending'::character varying,
    audit_decision character varying(20),
    field_corrected_value text,
    audited_by integer,
    audited_at timestamp with time zone,
    audit_comment text,
    source_field_id character varying(100),
    created_at timestamp with time zone DEFAULT now(),
    field_path character varying(255),
    source_name character varying(100),
    field_order integer DEFAULT 0 NOT NULL,
    field_type character varying(20) DEFAULT 'scalar'::character varying NOT NULL,
    review_status character varying(20) DEFAULT 'pending'::character varying NOT NULL,
    review_result character varying(20),
    issue_category character varying(50),
    issue_subcategory character varying(100),
    review_note text,
    reviewed_by bigint,
    reviewed_at timestamp without time zone,
    division_id integer DEFAULT 0 NOT NULL,
    field_type_class integer,
    is_select integer DEFAULT 0 NOT NULL,
    business_id character varying(100),
    bizid character varying(100),
    img_type character varying(50),
    img_type_name character varying(100),
    imgno character varying(100),
    dyid character varying(100),
    img_batch integer DEFAULT 1 NOT NULL,
    img_order integer DEFAULT 1 NOT NULL,
    img_uuids text,
    img_file_name character varying(1000),
    img_width integer DEFAULT 0 NOT NULL,
    img_height integer DEFAULT 0 NOT NULL,
    bbox_x1 integer DEFAULT 0 NOT NULL,
    bbox_y1 integer DEFAULT 0 NOT NULL,
    bbox_x2 integer DEFAULT 0 NOT NULL,
    bbox_y2 integer DEFAULT 0 NOT NULL,
    page integer DEFAULT 1 NOT NULL,
    field_type_name character varying(50),
    ori_field_value text,
    check_status integer DEFAULT 0 NOT NULL,
    check_remark text,
    sync_status integer DEFAULT 0 NOT NULL,
    is_processed integer DEFAULT 0 NOT NULL,
    is_same integer DEFAULT 0 NOT NULL,
    datasource character varying(50),
    batch_no character varying(100)
);


ALTER TABLE public.bdc_ocr_result_fields OWNER TO postgres;

--
-- Name: bdc_ocr_result_fields_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_ocr_result_fields_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_ocr_result_fields_id_seq OWNER TO postgres;

--
-- Name: bdc_ocr_result_fields_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_ocr_result_fields_id_seq OWNED BY public.bdc_ocr_result_fields.id;


--
-- Name: bdc_ocr_result_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_ocr_result_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_ocr_result_id_seq OWNER TO postgres;

--
-- Name: bdc_ocr_result_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_ocr_result_id_seq OWNED BY public.bdc_ocr_result.id;


--
-- Name: bdc_ocr_result_union; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_ocr_result_union (
    id bigint NOT NULL,
    ocr_result_id bigint NOT NULL,
    business_id character varying(100) NOT NULL,
    business_type character varying(50),
    division_id bigint NOT NULL,
    archive_id bigint,
    archive_type character varying(50),
    template_version_id bigint,
    business_field_id character varying(100) NOT NULL,
    business_field_name character varying(100) NOT NULL,
    field_value text,
    field_confidence double precision,
    source_field_key character varying(100),
    source_values jsonb,
    audit_status character varying(20) DEFAULT 'pending'::character varying,
    audited_by integer,
    audited_at timestamp with time zone,
    field_corrected_value text,
    audit_comment text,
    created_at timestamp with time zone DEFAULT now(),
    ocr_template_id bigint,
    review_status character varying(20) DEFAULT 'pending'::character varying NOT NULL,
    review_result character varying(20),
    issue_category character varying(50),
    issue_subcategory character varying(100),
    review_note text,
    reviewed_by bigint,
    reviewed_at timestamp without time zone,
    ori_field_value text,
    is_same integer DEFAULT 0 NOT NULL,
    sync_status integer DEFAULT 0 NOT NULL,
    sync_fail_reason text,
    selected_field_id integer,
    img_type character varying(50),
    imgno character varying(100),
    dyid character varying(100)
);


ALTER TABLE public.bdc_ocr_result_union OWNER TO postgres;

--
-- Name: bdc_ocr_result_union_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_ocr_result_union_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_ocr_result_union_id_seq OWNER TO postgres;

--
-- Name: bdc_ocr_result_union_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_ocr_result_union_id_seq OWNED BY public.bdc_ocr_result_union.id;


--
-- Name: bdc_ocr_return_field; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_ocr_return_field (
    id bigint NOT NULL,
    template_field_id bigint NOT NULL,
    label character varying(100) NOT NULL,
    field_name character varying(100) NOT NULL,
    json_key character varying(100) NOT NULL,
    priority integer DEFAULT 1 NOT NULL,
    description text,
    sort_order integer DEFAULT 0,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    division_id integer DEFAULT 0 NOT NULL
);


ALTER TABLE public.bdc_ocr_return_field OWNER TO postgres;

--
-- Name: bdc_ocr_return_field_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_ocr_return_field_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_ocr_return_field_id_seq OWNER TO postgres;

--
-- Name: bdc_ocr_return_field_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_ocr_return_field_id_seq OWNED BY public.bdc_ocr_return_field.id;


--
-- Name: bdc_ocr_subtask; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_ocr_subtask (
    id bigint NOT NULL,
    task_id bigint NOT NULL,
    subtask_no character varying(50) NOT NULL,
    business_id character varying(100) NOT NULL,
    archive_id bigint,
    archive_type character varying(50) NOT NULL,
    template_version_id bigint,
    file_uuids text,
    page_count integer DEFAULT 0,
    status character varying(20) DEFAULT 'PENDING'::character varying,
    retry_count integer DEFAULT 0,
    max_retry integer DEFAULT 3,
    error_message text,
    queue_name character varying(100),
    queued_at timestamp with time zone,
    started_at timestamp with time zone,
    completed_at timestamp with time zone,
    processing_time integer,
    is_deleted boolean DEFAULT false,
    deleted_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    message_id character varying(100),
    processing_time_ms integer,
    division_id integer DEFAULT 0 NOT NULL,
    legacy_task_status integer,
    file_id bigint,
    file_pageno integer DEFAULT 1 NOT NULL,
    file_name character varying(500),
    file_type integer,
    file_pagecount integer,
    ocr_image_type character varying(100),
    cred_id integer,
    cred_name character varying(200),
    datasource character varying(50),
    main_type_name character varying(500),
    subtype_id integer,
    subtype_name character varying(200),
    is_valid boolean DEFAULT true NOT NULL,
    dyid character varying(100),
    imgno character varying(200),
    img_uuids text,
    batch_no character varying(100),
    img_batch integer DEFAULT 1 NOT NULL
);


ALTER TABLE public.bdc_ocr_subtask OWNER TO postgres;

--
-- Name: bdc_ocr_subtask_his; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_ocr_subtask_his (
    id bigint NOT NULL,
    original_subtask_id bigint NOT NULL,
    task_id bigint NOT NULL,
    subtask_no character varying(50) NOT NULL,
    business_id character varying(100) NOT NULL,
    archive_id bigint,
    archive_type character varying(50) NOT NULL,
    template_version_id bigint,
    file_uuids text,
    page_count integer DEFAULT 0,
    status character varying(20),
    retry_count integer DEFAULT 0,
    error_message text,
    started_at timestamp with time zone,
    completed_at timestamp with time zone,
    processing_time integer,
    created_at timestamp with time zone,
    archived_at timestamp with time zone DEFAULT now(),
    division_id integer DEFAULT 0 NOT NULL
);


ALTER TABLE public.bdc_ocr_subtask_his OWNER TO postgres;

--
-- Name: bdc_ocr_subtask_his_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_ocr_subtask_his_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_ocr_subtask_his_id_seq OWNER TO postgres;

--
-- Name: bdc_ocr_subtask_his_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_ocr_subtask_his_id_seq OWNED BY public.bdc_ocr_subtask_his.id;


--
-- Name: bdc_ocr_subtask_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_ocr_subtask_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_ocr_subtask_id_seq OWNER TO postgres;

--
-- Name: bdc_ocr_subtask_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_ocr_subtask_id_seq OWNED BY public.bdc_ocr_subtask.id;


--
-- Name: bdc_ocr_task; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_ocr_task (
    id bigint NOT NULL,
    task_no character varying(50) NOT NULL,
    division_id bigint NOT NULL,
    task_type character varying(20) NOT NULL,
    task_mode character varying(20) DEFAULT 'MANUAL'::character varying NOT NULL,
    business_id character varying(100),
    batch_id bigint,
    archive_type character varying(50),
    template_id bigint,
    template_version_id bigint,
    total_count integer DEFAULT 0,
    completed_count integer DEFAULT 0,
    success_count integer DEFAULT 0,
    failed_count integer DEFAULT 0,
    cancelled_count integer DEFAULT 0,
    status character varying(20) DEFAULT 'PENDING'::character varying,
    progress numeric(5,2) DEFAULT 0,
    priority character varying(20) DEFAULT 0,
    speed_limit integer,
    scheduled_at timestamp with time zone,
    started_at timestamp with time zone,
    completed_at timestamp with time zone,
    is_deleted boolean DEFAULT false,
    deleted_at timestamp with time zone,
    created_by bigint,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    description text,
    concurrency integer DEFAULT 5,
    priority_str character varying(20) DEFAULT 'NORMAL'::character varying
);


ALTER TABLE public.bdc_ocr_task OWNER TO postgres;

--
-- Name: bdc_ocr_task_his; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_ocr_task_his (
    id bigint NOT NULL,
    original_task_id bigint NOT NULL,
    task_no character varying(50) NOT NULL,
    division_id bigint NOT NULL,
    task_type character varying(20) NOT NULL,
    task_mode character varying(20) NOT NULL,
    business_id character varying(100),
    batch_id bigint,
    archive_type character varying(50),
    template_id bigint,
    template_version_id bigint,
    total_count integer DEFAULT 0,
    completed_count integer DEFAULT 0,
    success_count integer DEFAULT 0,
    failed_count integer DEFAULT 0,
    cancelled_count integer DEFAULT 0,
    status character varying(20),
    progress numeric(5,2) DEFAULT 0,
    started_at timestamp with time zone,
    completed_at timestamp with time zone,
    created_by bigint,
    created_at timestamp with time zone,
    archived_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.bdc_ocr_task_his OWNER TO postgres;

--
-- Name: bdc_ocr_task_his_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_ocr_task_his_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_ocr_task_his_id_seq OWNER TO postgres;

--
-- Name: bdc_ocr_task_his_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_ocr_task_his_id_seq OWNED BY public.bdc_ocr_task_his.id;


--
-- Name: bdc_ocr_task_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_ocr_task_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_ocr_task_id_seq OWNER TO postgres;

--
-- Name: bdc_ocr_task_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_ocr_task_id_seq OWNED BY public.bdc_ocr_task.id;


--
-- Name: bdc_ocr_template; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_ocr_template (
    id bigint NOT NULL,
    name character varying(100) NOT NULL,
    archive_type character varying(50) NOT NULL,
    description character varying(500),
    model_name character varying(100) NOT NULL,
    system_prompt text,
    user_prompt text,
    output_schema json NOT NULL,
    status character varying(20) DEFAULT 'DRAFT'::character varying NOT NULL,
    current_version integer DEFAULT 1 NOT NULL,
    is_deleted boolean DEFAULT false,
    deleted_at timestamp with time zone,
    created_by bigint,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    archive_id integer,
    workflow_id character varying(100),
    model_provider character varying(50) DEFAULT 'ollama'::character varying,
    division_id bigint
);


ALTER TABLE public.bdc_ocr_template OWNER TO postgres;

--
-- Name: bdc_ocr_template_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_ocr_template_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_ocr_template_id_seq OWNER TO postgres;

--
-- Name: bdc_ocr_template_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_ocr_template_id_seq OWNED BY public.bdc_ocr_template.id;


--
-- Name: bdc_permission; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_permission (
    id bigint NOT NULL,
    perm_code character varying(100) NOT NULL,
    perm_name character varying(100) NOT NULL,
    resource_type character varying(50) NOT NULL,
    action character varying(50) NOT NULL,
    description text,
    created_at timestamp with time zone DEFAULT now(),
    is_deleted boolean DEFAULT false NOT NULL,
    deleted_at timestamp without time zone
);


ALTER TABLE public.bdc_permission OWNER TO postgres;

--
-- Name: bdc_permission_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_permission_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_permission_id_seq OWNER TO postgres;

--
-- Name: bdc_permission_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_permission_id_seq OWNED BY public.bdc_permission.id;


--
-- Name: bdc_prompt_template; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_prompt_template (
    id bigint NOT NULL,
    template_name character varying(100) NOT NULL,
    template_type character varying(20) NOT NULL,
    content text NOT NULL,
    archive_type character varying(50),
    is_public boolean DEFAULT true,
    division_id bigint,
    is_active boolean DEFAULT true,
    created_by bigint,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    name character varying(100),
    description character varying(500),
    system_prompt text,
    user_prompt text,
    category character varying(20) DEFAULT 'user'::character varying,
    is_default boolean DEFAULT false NOT NULL,
    is_deleted boolean DEFAULT false NOT NULL,
    deleted_at timestamp without time zone
);


ALTER TABLE public.bdc_prompt_template OWNER TO postgres;

--
-- Name: bdc_prompt_template_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_prompt_template_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_prompt_template_id_seq OWNER TO postgres;

--
-- Name: bdc_prompt_template_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_prompt_template_id_seq OWNED BY public.bdc_prompt_template.id;


--
-- Name: bdc_role; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_role (
    id bigint NOT NULL,
    role_code character varying(50) NOT NULL,
    role_name character varying(100) NOT NULL,
    description text,
    is_system boolean DEFAULT false,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    is_deleted boolean DEFAULT false NOT NULL,
    deleted_at timestamp without time zone
);


ALTER TABLE public.bdc_role OWNER TO postgres;

--
-- Name: bdc_role_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_role_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_role_id_seq OWNER TO postgres;

--
-- Name: bdc_role_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_role_id_seq OWNED BY public.bdc_role.id;


--
-- Name: bdc_role_menu; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_role_menu (
    id bigint NOT NULL,
    role_id bigint NOT NULL,
    menu_id bigint NOT NULL,
    created_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.bdc_role_menu OWNER TO postgres;

--
-- Name: bdc_role_menu_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_role_menu_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_role_menu_id_seq OWNER TO postgres;

--
-- Name: bdc_role_menu_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_role_menu_id_seq OWNED BY public.bdc_role_menu.id;


--
-- Name: bdc_role_permission; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_role_permission (
    id bigint NOT NULL,
    role_id bigint NOT NULL,
    permission_id bigint NOT NULL,
    created_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.bdc_role_permission OWNER TO postgres;

--
-- Name: bdc_role_permission_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_role_permission_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_role_permission_id_seq OWNER TO postgres;

--
-- Name: bdc_role_permission_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_role_permission_id_seq OWNED BY public.bdc_role_permission.id;


--
-- Name: bdc_system_param; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_system_param (
    id bigint NOT NULL,
    param_key character varying(100) NOT NULL,
    param_value text NOT NULL,
    param_type character varying(20) DEFAULT 'STRING'::character varying,
    description text,
    division_id bigint,
    is_public boolean DEFAULT true,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.bdc_system_param OWNER TO postgres;

--
-- Name: bdc_system_param_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_system_param_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_system_param_id_seq OWNER TO postgres;

--
-- Name: bdc_system_param_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_system_param_id_seq OWNED BY public.bdc_system_param.id;


--
-- Name: bdc_template_field; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_template_field (
    id bigint NOT NULL,
    version_id bigint NOT NULL,
    business_field_id character varying(100) NOT NULL,
    field_priority integer DEFAULT 0,
    archive_type_priority integer DEFAULT 0,
    is_required boolean DEFAULT false,
    sort_order integer DEFAULT 0,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    business_field_name character varying(100),
    field_type character varying(50),
    description text,
    enum_values json,
    division_id integer DEFAULT 0 NOT NULL
);


ALTER TABLE public.bdc_template_field OWNER TO postgres;

--
-- Name: bdc_template_field_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_template_field_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_template_field_id_seq OWNER TO postgres;

--
-- Name: bdc_template_field_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_template_field_id_seq OWNED BY public.bdc_template_field.id;


--
-- Name: bdc_template_field_mapping; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_template_field_mapping (
    id bigint NOT NULL,
    template_field_id bigint NOT NULL,
    source_field_key character varying(100) NOT NULL,
    priority integer DEFAULT 1 NOT NULL,
    mapping_type character varying(20) DEFAULT 'direct'::character varying NOT NULL,
    transform_rule jsonb,
    created_at timestamp with time zone DEFAULT now(),
    division_id integer DEFAULT 0 NOT NULL
);


ALTER TABLE public.bdc_template_field_mapping OWNER TO postgres;

--
-- Name: bdc_template_field_mapping_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_template_field_mapping_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_template_field_mapping_id_seq OWNER TO postgres;

--
-- Name: bdc_template_field_mapping_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_template_field_mapping_id_seq OWNED BY public.bdc_template_field_mapping.id;


--
-- Name: bdc_template_history; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_template_history (
    id integer NOT NULL,
    template_id bigint NOT NULL,
    action character varying(20) NOT NULL,
    operator_id bigint,
    detail text,
    version character varying(20),
    created_at timestamp with time zone DEFAULT now(),
    division_id integer DEFAULT 0 NOT NULL
);


ALTER TABLE public.bdc_template_history OWNER TO postgres;

--
-- Name: bdc_template_history_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_template_history_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_template_history_id_seq OWNER TO postgres;

--
-- Name: bdc_template_history_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_template_history_id_seq OWNED BY public.bdc_template_history.id;


--
-- Name: bdc_template_validation; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_template_validation (
    id bigint NOT NULL,
    template_id bigint,
    archive_id bigint NOT NULL,
    division_id bigint NOT NULL,
    status character varying(20) DEFAULT 'PENDING'::character varying,
    ocr_result_json json,
    mapped_result_json json,
    satisfaction_rating character varying(20),
    satisfaction_feedback text,
    validated_by bigint,
    validated_at timestamp with time zone,
    created_by bigint,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    task_id bigint,
    is_deleted boolean DEFAULT false,
    deleted_at timestamp with time zone,
    progress numeric(5,2) DEFAULT 0
);


ALTER TABLE public.bdc_template_validation OWNER TO postgres;

--
-- Name: bdc_template_validation_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_template_validation_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_template_validation_id_seq OWNER TO postgres;

--
-- Name: bdc_template_validation_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_template_validation_id_seq OWNED BY public.bdc_template_validation.id;


--
-- Name: bdc_template_version; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_template_version (
    id bigint NOT NULL,
    template_id bigint NOT NULL,
    version character varying(20) NOT NULL,
    change_type character varying(20),
    change_description text,
    change_reason text,
    snapshot_data json,
    is_active boolean DEFAULT false,
    created_by bigint,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    system_prompt text,
    user_prompt text,
    output_schema json,
    division_id integer DEFAULT 0 NOT NULL
);


ALTER TABLE public.bdc_template_version OWNER TO postgres;

--
-- Name: bdc_template_version_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_template_version_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_template_version_id_seq OWNER TO postgres;

--
-- Name: bdc_template_version_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_template_version_id_seq OWNED BY public.bdc_template_version.id;


--
-- Name: bdc_user; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_user (
    id bigint NOT NULL,
    username character varying(50) NOT NULL,
    hashed_password character varying(255) NOT NULL,
    real_name character varying(50) NOT NULL,
    email character varying(100),
    phone character varying(20),
    avatar_url character varying(500),
    is_active boolean DEFAULT true,
    is_superuser boolean DEFAULT false,
    last_login_at timestamp with time zone,
    last_login_ip character varying(45),
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.bdc_user OWNER TO postgres;

--
-- Name: bdc_user_division; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_user_division (
    id bigint NOT NULL,
    user_id bigint NOT NULL,
    division_id bigint NOT NULL,
    role_id bigint,
    is_primary boolean DEFAULT false,
    created_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.bdc_user_division OWNER TO postgres;

--
-- Name: bdc_user_division_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_user_division_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_user_division_id_seq OWNER TO postgres;

--
-- Name: bdc_user_division_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_user_division_id_seq OWNED BY public.bdc_user_division.id;


--
-- Name: bdc_user_group; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_user_group (
    id integer NOT NULL,
    group_name character varying(100) NOT NULL,
    group_code character varying(50),
    description text,
    is_active boolean DEFAULT true,
    created_by bigint,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.bdc_user_group OWNER TO postgres;

--
-- Name: bdc_user_group_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_user_group_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_user_group_id_seq OWNER TO postgres;

--
-- Name: bdc_user_group_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_user_group_id_seq OWNED BY public.bdc_user_group.id;


--
-- Name: bdc_user_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_user_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_user_id_seq OWNER TO postgres;

--
-- Name: bdc_user_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_user_id_seq OWNED BY public.bdc_user.id;


--
-- Name: bdc_user_role; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_user_role (
    id integer NOT NULL,
    user_id bigint NOT NULL,
    role_id bigint NOT NULL,
    created_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.bdc_user_role OWNER TO postgres;

--
-- Name: bdc_user_role_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_user_role_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_user_role_id_seq OWNER TO postgres;

--
-- Name: bdc_user_role_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_user_role_id_seq OWNED BY public.bdc_user_role.id;


--
-- Name: bdc_user_user_group; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_user_user_group (
    id integer NOT NULL,
    user_id bigint NOT NULL,
    group_id bigint NOT NULL,
    created_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.bdc_user_user_group OWNER TO postgres;

--
-- Name: bdc_user_user_group_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_user_user_group_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_user_user_group_id_seq OWNER TO postgres;

--
-- Name: bdc_user_user_group_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_user_user_group_id_seq OWNED BY public.bdc_user_user_group.id;


--
-- Name: bdc_verification_task; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bdc_verification_task (
    validation_id integer NOT NULL,
    archive_id integer NOT NULL,
    field_name character varying(100) NOT NULL,
    ocr_value character varying NOT NULL,
    confidence double precision NOT NULL,
    verification_type character varying NOT NULL,
    verified_value character varying,
    status character varying NOT NULL,
    verified_by integer,
    verified_at timestamp without time zone,
    notes character varying,
    id integer NOT NULL,
    created_at timestamp without time zone,
    updated_at timestamp without time zone,
    is_deleted boolean DEFAULT false NOT NULL,
    deleted_at timestamp without time zone,
    division_id integer DEFAULT 0 NOT NULL
);


ALTER TABLE public.bdc_verification_task OWNER TO postgres;

--
-- Name: bdc_verification_task_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bdc_verification_task_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bdc_verification_task_id_seq OWNER TO postgres;

--
-- Name: bdc_verification_task_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bdc_verification_task_id_seq OWNED BY public.bdc_verification_task.id;


--
-- Name: item; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.item (
    title character varying(255) NOT NULL,
    description character varying(255),
    id uuid NOT NULL,
    created_at timestamp with time zone,
    owner_id uuid NOT NULL
);


ALTER TABLE public.item OWNER TO postgres;

--
-- Name: user; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."user" (
    email character varying(255) NOT NULL,
    is_active boolean NOT NULL,
    is_superuser boolean NOT NULL,
    full_name character varying(255),
    id uuid NOT NULL,
    hashed_password character varying NOT NULL,
    created_at timestamp with time zone
);


ALTER TABLE public."user" OWNER TO postgres;

--
-- Name: bdc_alert_record id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_alert_record ALTER COLUMN id SET DEFAULT nextval('public.bdc_alert_record_id_seq'::regclass);


--
-- Name: bdc_alert_rule id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_alert_rule ALTER COLUMN id SET DEFAULT nextval('public.bdc_alert_rule_id_seq'::regclass);


--
-- Name: bdc_archive id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive ALTER COLUMN id SET DEFAULT nextval('public.bdc_archive_id_seq'::regclass);


--
-- Name: bdc_archive_batch id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive_batch ALTER COLUMN id SET DEFAULT nextval('public.bdc_archive_batch_id_seq'::regclass);


--
-- Name: bdc_archive_file id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive_file ALTER COLUMN id SET DEFAULT nextval('public.bdc_archive_file_id_seq'::regclass);


--
-- Name: bdc_archive_type id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive_type ALTER COLUMN id SET DEFAULT nextval('public.bdc_archive_type_id_seq'::regclass);


--
-- Name: bdc_audit_log id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_audit_log ALTER COLUMN id SET DEFAULT nextval('public.bdc_audit_log_id_seq'::regclass);


--
-- Name: bdc_business_field id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_business_field ALTER COLUMN id SET DEFAULT nextval('public.bdc_business_field_id_seq'::regclass);


--
-- Name: bdc_business_source id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_business_source ALTER COLUMN id SET DEFAULT nextval('public.bdc_business_source_id_seq'::regclass);


--
-- Name: bdc_data_source id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_data_source ALTER COLUMN id SET DEFAULT nextval('public.bdc_data_source_id_seq'::regclass);


--
-- Name: bdc_data_source_sql id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_data_source_sql ALTER COLUMN id SET DEFAULT nextval('public.bdc_data_source_sql_id_seq'::regclass);


--
-- Name: bdc_division id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_division ALTER COLUMN id SET DEFAULT nextval('public.bdc_division_id_seq'::regclass);


--
-- Name: bdc_field_conflict id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_field_conflict ALTER COLUMN id SET DEFAULT nextval('public.bdc_field_conflict_id_seq'::regclass);


--
-- Name: bdc_interface_config id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_interface_config ALTER COLUMN id SET DEFAULT nextval('public.bdc_interface_config_id_seq'::regclass);


--
-- Name: bdc_menu id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_menu ALTER COLUMN id SET DEFAULT nextval('public.bdc_menu_id_seq'::regclass);


--
-- Name: bdc_ocr_model id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_model ALTER COLUMN id SET DEFAULT nextval('public.bdc_ocr_model_id_seq'::regclass);


--
-- Name: bdc_ocr_result id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_result ALTER COLUMN id SET DEFAULT nextval('public.bdc_ocr_result_id_seq'::regclass);


--
-- Name: bdc_ocr_result_fields id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_result_fields ALTER COLUMN id SET DEFAULT nextval('public.bdc_ocr_result_fields_id_seq'::regclass);


--
-- Name: bdc_ocr_result_union id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_result_union ALTER COLUMN id SET DEFAULT nextval('public.bdc_ocr_result_union_id_seq'::regclass);


--
-- Name: bdc_ocr_return_field id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_return_field ALTER COLUMN id SET DEFAULT nextval('public.bdc_ocr_return_field_id_seq'::regclass);


--
-- Name: bdc_ocr_subtask id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_subtask ALTER COLUMN id SET DEFAULT nextval('public.bdc_ocr_subtask_id_seq'::regclass);


--
-- Name: bdc_ocr_subtask_his id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_subtask_his ALTER COLUMN id SET DEFAULT nextval('public.bdc_ocr_subtask_his_id_seq'::regclass);


--
-- Name: bdc_ocr_task id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_task ALTER COLUMN id SET DEFAULT nextval('public.bdc_ocr_task_id_seq'::regclass);


--
-- Name: bdc_ocr_task_his id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_task_his ALTER COLUMN id SET DEFAULT nextval('public.bdc_ocr_task_his_id_seq'::regclass);


--
-- Name: bdc_ocr_template id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_template ALTER COLUMN id SET DEFAULT nextval('public.bdc_ocr_template_id_seq'::regclass);


--
-- Name: bdc_permission id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_permission ALTER COLUMN id SET DEFAULT nextval('public.bdc_permission_id_seq'::regclass);


--
-- Name: bdc_prompt_template id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_prompt_template ALTER COLUMN id SET DEFAULT nextval('public.bdc_prompt_template_id_seq'::regclass);


--
-- Name: bdc_role id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_role ALTER COLUMN id SET DEFAULT nextval('public.bdc_role_id_seq'::regclass);


--
-- Name: bdc_role_menu id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_role_menu ALTER COLUMN id SET DEFAULT nextval('public.bdc_role_menu_id_seq'::regclass);


--
-- Name: bdc_role_permission id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_role_permission ALTER COLUMN id SET DEFAULT nextval('public.bdc_role_permission_id_seq'::regclass);


--
-- Name: bdc_system_param id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_system_param ALTER COLUMN id SET DEFAULT nextval('public.bdc_system_param_id_seq'::regclass);


--
-- Name: bdc_template_field id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_field ALTER COLUMN id SET DEFAULT nextval('public.bdc_template_field_id_seq'::regclass);


--
-- Name: bdc_template_field_mapping id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_field_mapping ALTER COLUMN id SET DEFAULT nextval('public.bdc_template_field_mapping_id_seq'::regclass);


--
-- Name: bdc_template_history id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_history ALTER COLUMN id SET DEFAULT nextval('public.bdc_template_history_id_seq'::regclass);


--
-- Name: bdc_template_validation id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_validation ALTER COLUMN id SET DEFAULT nextval('public.bdc_template_validation_id_seq'::regclass);


--
-- Name: bdc_template_version id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_version ALTER COLUMN id SET DEFAULT nextval('public.bdc_template_version_id_seq'::regclass);


--
-- Name: bdc_user id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user ALTER COLUMN id SET DEFAULT nextval('public.bdc_user_id_seq'::regclass);


--
-- Name: bdc_user_division id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user_division ALTER COLUMN id SET DEFAULT nextval('public.bdc_user_division_id_seq'::regclass);


--
-- Name: bdc_user_group id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user_group ALTER COLUMN id SET DEFAULT nextval('public.bdc_user_group_id_seq'::regclass);


--
-- Name: bdc_user_role id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user_role ALTER COLUMN id SET DEFAULT nextval('public.bdc_user_role_id_seq'::regclass);


--
-- Name: bdc_user_user_group id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user_user_group ALTER COLUMN id SET DEFAULT nextval('public.bdc_user_user_group_id_seq'::regclass);


--
-- Name: bdc_verification_task id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_verification_task ALTER COLUMN id SET DEFAULT nextval('public.bdc_verification_task_id_seq'::regclass);


--
-- Data for Name: bdc_alert_record; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_alert_record (id, rule_id, alert_type, trigger_value, threshold_value, message, is_resolved, resolved_at, resolved_by, division_id, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: bdc_alert_rule; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_alert_rule (id, rule_name, alert_type, threshold_value, threshold_period_minutes, enabled, division_id, notify_emails, description, created_at, updated_at, is_deleted, deleted_at) FROM stdin;
\.


--
-- Data for Name: bdc_archive; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_archive (id, business_id, business_type, division_id, archive_type, batch_id, archive_code, archive_title, datasource, page_count, has_file, file_status, preprocess_fail_reason, source_data, created_at, updated_at, is_deleted, deleted_at, archive_type_name) FROM stdin;
196	BIZ-REGISTER_APPLICATION-002	登记类	2	REGISTER_APPLICATION	151	\N	\N	1910	1	t	COMPLETED	\N	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	f	\N	不动产登记申请书
197	BIZ-REGISTER_APPLICATION-003	登记类	2	REGISTER_APPLICATION	151	\N	\N	1910	1	t	COMPLETED	\N	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	f	\N	不动产登记申请书
198	BIZ-REGISTER_APPLICATION-004	登记类	2	REGISTER_APPLICATION	151	\N	\N	1910	1	t	COMPLETED	\N	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	f	\N	不动产登记申请书
199	BIZ-REGISTER_APPLICATION-005	登记类	2	REGISTER_APPLICATION	151	\N	\N	1910	1	t	COMPLETED	\N	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	f	\N	不动产登记申请书
200	BIZ-REGISTER_APPLICATION-006	登记类	2	REGISTER_APPLICATION	151	\N	\N	1910	1	t	COMPLETED	\N	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	f	\N	不动产登记申请书
201	BIZ-HOUSE_REGISTRATION-001	登记类	2	HOUSE_REGISTRATION	151	\N	\N	1910	1	t	COMPLETED	\N	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	f	\N	房屋登记表
202	BIZ-HOUSE_REGISTRATION-002	登记类	2	HOUSE_REGISTRATION	151	\N	\N	1910	1	t	COMPLETED	\N	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	f	\N	房屋登记表
203	BIZ-HOUSE_REGISTRATION-003	登记类	2	HOUSE_REGISTRATION	151	\N	\N	1910	1	t	COMPLETED	\N	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	f	\N	房屋登记表
204	BIZ-HOUSE_REGISTRATION-004	登记类	2	HOUSE_REGISTRATION	151	\N	\N	1910	1	t	COMPLETED	\N	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	f	\N	房屋登记表
205	BIZ-COLLECT_VOUCHER-001	登记类	2	COLLECT_VOUCHER	151	\N	\N	1910	1	t	COMPLETED	\N	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	f	\N	领证凭证
21	TMP_1778141524976	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-07 08:12:05.153122+00	2026-05-07 08:12:05.153136+00	f	\N	现权证
206	BIZ-COLLECT_VOUCHER-002	登记类	2	COLLECT_VOUCHER	151	\N	\N	1910	1	t	COMPLETED	\N	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	f	\N	领证凭证
164	LIST-002	登记申请	1	买卖合同	137	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:09:09.866729+00	2026-05-09 18:09:09.866738+00	f	\N	买卖合同
207	BIZ-SALES_CONTRACT-001	登记类	2	SALES_CONTRACT	151	\N	\N	1910	1	t	COMPLETED	\N	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	f	\N	买卖合同
23	BIZ-001	登记申请	1	买卖合同	10	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:19.136488+00	2026-05-07 16:08:19.136497+00	f	\N	买卖合同
24	LIST-001	登记申请	1	买卖合同	11	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:19.153104+00	2026-05-07 16:08:19.153113+00	f	\N	买卖合同
25	LIST-002	登记申请	1	买卖合同	11	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:19.159328+00	2026-05-07 16:08:19.159337+00	f	\N	买卖合同
26	FILTER-001	登记申请	1	买卖合同	12	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:19.181006+00	2026-05-07 16:08:19.181015+00	f	\N	买卖合同
208	BIZ-SALES_CONTRACT-002	登记类	2	SALES_CONTRACT	151	\N	\N	1910	1	t	COMPLETED	\N	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	f	\N	买卖合同
27	FILTER-002	登记申请	1	买卖合同	12	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:19.187476+00	2026-05-07 16:08:19.187484+00	f	\N	买卖合同
28	BATCH-001	登记申请	1	买卖合同	13	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:19.211366+00	2026-05-07 16:08:19.211374+00	f	\N	买卖合同
29	BATCH-002	登记申请	1	买卖合同	14	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:19.217085+00	2026-05-07 16:08:19.217095+00	f	\N	买卖合同
209	BIZ-APPROVAL_DOC-001	登记类	2	APPROVAL_DOC	151	\N	\N	1910	1	t	COMPLETED	\N	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	f	\N	审批书
30	TYPE-001	登记申请	1	买卖合同	15	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:19.236675+00	2026-05-07 16:08:19.236685+00	f	\N	买卖合同
32	PAGE-000	登记申请	1	买卖合同	16	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:19.260729+00	2026-05-07 16:08:19.260741+00	f	\N	买卖合同
33	PAGE-001	登记申请	1	买卖合同	16	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:19.267328+00	2026-05-07 16:08:19.267338+00	f	\N	买卖合同
210	BIZ-ACCEPTANCE_VOUCHER-001	登记类	2	ACCEPTANCE_VOUCHER	151	\N	\N	1910	1	t	COMPLETED	\N	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	f	\N	受理凭证
34	PAGE-002	登记申请	1	买卖合同	16	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:19.272907+00	2026-05-07 16:08:19.272916+00	f	\N	买卖合同
35	PAGE-003	登记申请	1	买卖合同	16	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:19.279181+00	2026-05-07 16:08:19.279189+00	f	\N	买卖合同
36	PAGE-004	登记申请	1	买卖合同	16	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:19.286071+00	2026-05-07 16:08:19.28608+00	f	\N	买卖合同
211	BIZ-ACCEPTANCE_NOTICE-001	登记类	2	ACCEPTANCE_NOTICE	151	\N	\N	1910	1	t	COMPLETED	\N	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	f	\N	受理通知书
37	DETAIL-001	登记申请	1	买卖合同	17	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:19.303723+00	2026-05-07 16:08:19.303733+00	f	\N	买卖合同
212	BIZ-ACCEPTANCE_NOTICE-002	登记类	2	ACCEPTANCE_NOTICE	151	\N	\N	1910	1	t	COMPLETED	\N	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	f	\N	受理通知书
213	BIZ-ORIGINAL_CERT-001	登记类	2	ORIGINAL_CERT	151	\N	\N	1910	1	t	COMPLETED	\N	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	f	\N	原权证
195	BIZ-REGISTER_APPLICATION-001	登记类	2	REGISTER_APPLICATION	151	\N	\N	1910	1	t	COMPLETED	\N	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	f	\N	不动产登记申请书
137	TMP_1778238462797	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-08 11:07:42.805847+00	2026-05-08 11:07:42.805857+00	f	\N	现权证
132	TMP_1778212858775	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-08 04:00:58.785228+00	2026-05-08 04:00:58.785245+00	f	\N	现权证
22	TMP_1778141762432	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-07 08:16:02.626616+00	2026-05-07 08:16:02.626634+00	f	\N	现权证
182	TMP_1778380291969	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-10 02:31:32.021612+00	2026-05-10 02:31:32.021629+00	f	\N	现权证
143	TMP_1778346109109	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-09 17:01:49.162269+00	2026-05-09 17:01:49.162285+00	f	\N	现权证
142	TMP_1778344193522	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-09 16:29:53.671821+00	2026-05-09 16:29:53.671845+00	f	\N	现权证
193	BIZ007	登记类	2	CURRENT_CERT	150	\N	\N	1910	1	t	COMPLETED	\N	null	2026-05-11 16:20:44.459218+00	2026-05-11 16:20:44.459228+00	f	\N	现权证
190	BIZ004	登记类	2	CURRENT_CERT	150	\N	\N	1910	3	t	COMPLETED	\N	null	2026-05-11 16:20:44.400243+00	2026-05-11 16:20:44.400273+00	f	\N	现权证
187	BIZ001	登记类	2	CURRENT_CERT	150	\N	\N	1910	3	t	COMPLETED	\N	null	2026-05-11 16:20:36.339341+00	2026-05-11 16:20:36.339359+00	f	\N	现权证
139	TMP_1778343115309	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-09 16:11:55.356849+00	2026-05-09 16:11:55.356859+00	f	\N	现权证
185	TMP_1778397265421	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-10 07:14:25.495015+00	2026-05-10 07:14:25.495032+00	f	\N	现权证
20	TMP_1778141465500	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-07 08:11:05.636446+00	2026-05-07 08:11:05.636474+00	f	\N	现权证
19	TMP_1778141154458	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-07 08:05:54.511362+00	2026-05-07 08:05:54.511397+00	f	\N	现权证
18	TMP_1778140952884	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-07 08:02:32.946834+00	2026-05-07 08:02:32.946863+00	f	\N	现权证
17	TMP_1778140811895	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-07 08:00:11.948062+00	2026-05-07 08:00:11.948163+00	f	\N	现权证
16	TMP_1778135786818	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-07 06:36:26.883534+00	2026-05-07 06:36:26.883548+00	f	\N	现权证
15	TMP_1778135565464	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-07 06:32:45.517428+00	2026-05-07 06:32:45.517747+00	f	\N	现权证
14	TMP_1778116229666	临时档案	1	SALES_CONTRACT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-07 01:10:29.694924+00	2026-05-07 01:10:29.69494+00	f	\N	买卖合同
52	PAGE-002	登记申请	1	买卖合同	34	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:45.828522+00	2026-05-07 16:08:45.828535+00	f	\N	买卖合同
54	PAGE-004	登记申请	1	买卖合同	34	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:45.853725+00	2026-05-07 16:08:45.853733+00	f	\N	买卖合同
55	DETAIL-001	登记申请	1	买卖合同	35	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:45.872314+00	2026-05-07 16:08:45.872324+00	f	\N	买卖合同
56	DELETE-001	登记申请	1	买卖合同	36	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:45.89877+00	2026-05-07 16:08:45.89878+00	f	\N	买卖合同
144	BIZ-001	登记申请	1	买卖合同	118	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:06:04.838221+00	2026-05-09 18:06:04.83823+00	f	\N	买卖合同
145	LIST-001	登记申请	1	买卖合同	119	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:06:04.852658+00	2026-05-09 18:06:04.852666+00	f	\N	买卖合同
148	FILTER-002	登记申请	1	买卖合同	120	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:06:04.8878+00	2026-05-09 18:06:04.887808+00	f	\N	买卖合同
150	BATCH-002	登记申请	1	买卖合同	122	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:06:04.914677+00	2026-05-09 18:06:04.914685+00	f	\N	买卖合同
151	TYPE-001	登记申请	1	买卖合同	123	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:06:04.932011+00	2026-05-09 18:06:04.93202+00	f	\N	买卖合同
154	PAGE-001	登记申请	1	买卖合同	124	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:06:04.959969+00	2026-05-09 18:06:04.959977+00	f	\N	买卖合同
194	BIZ008	登记类	2	CURRENT_CERT	150	\N	\N	1910	2	t	COMPLETED	\N	null	2026-05-11 16:20:44.478144+00	2026-05-11 16:20:44.478154+00	f	\N	现权证
192	BIZ006	登记类	2	CURRENT_CERT	150	\N	\N	1910	2	t	COMPLETED	\N	null	2026-05-11 16:20:44.439778+00	2026-05-11 16:20:44.439788+00	f	\N	现权证
191	BIZ005	登记类	2	CURRENT_CERT	150	\N	\N	1910	3	t	COMPLETED	\N	null	2026-05-11 16:20:44.420475+00	2026-05-11 16:20:44.420485+00	f	\N	现权证
189	BIZ003	登记类	2	CURRENT_CERT	150	\N	\N	1910	4	t	COMPLETED	\N	null	2026-05-11 16:20:44.374467+00	2026-05-11 16:20:44.374477+00	f	\N	现权证
188	BIZ002	登记类	2	CURRENT_CERT	150	\N	\N	1910	2	t	COMPLETED	\N	null	2026-05-11 16:20:44.330643+00	2026-05-11 16:20:44.330652+00	f	\N	现权证
186	TMP_1778397342568	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-10 07:15:42.617786+00	2026-05-10 07:15:42.617801+00	f	\N	现权证
180	BIZ-E2E-20260509181756	不动产登记	1	CURRENT_CERT	148	ARCH-E2E-20260509181756	现权证核验样本-20260509181756	1100	2	t	READY	\N	{"owner_name" : "张三", "location" : "海淀区测试路1号", "certificate_no" : "京(2026)海不动产权第1234567号"}	2026-05-09 18:17:56.054409+00	2026-05-09 18:17:56.054409+00	f	\N	现权证
140	TMP_1778343170225	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-09 16:12:50.297257+00	2026-05-09 16:12:50.297283+00	f	\N	现权证
184	TMP_1778381919634	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-10 02:58:39.686666+00	2026-05-10 02:58:39.686677+00	f	\N	现权证
12	TMP_1777053867834	临时档案	1	SALES_CONTRACT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-04-24 18:04:27.865969+00	2026-04-24 18:04:27.865985+00	f	\N	买卖合同
13	TMP_1777085482656	临时档案	1	SALES_CONTRACT	\N	\N	\N	1100	1	t	COMPLETED	\N	null	2026-04-25 02:51:22.690116+00	2026-04-25 02:51:22.690145+00	f	\N	买卖合同
11	TMP_1777053410203	临时档案	1	SALES_CONTRACT	\N	\N	\N	1100	1	t	COMPLETED	\N	null	2026-04-24 17:56:50.231748+00	2026-04-24 17:56:50.231787+00	f	\N	买卖合同
8	TMP_1777050769758	临时档案	1	SALES_CONTRACT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-04-24 17:12:49.800818+00	2026-04-24 17:12:49.801063+00	f	\N	买卖合同
10	TMP_1777052719934	临时档案	1	SALES_CONTRACT	\N	\N	\N	1100	1	t	COMPLETED	\N	null	2026-04-24 17:45:19.968176+00	2026-04-24 17:45:19.968396+00	f	\N	买卖合同
9	TMP_1777051243963	临时档案	1	SALES_CONTRACT	\N	\N	\N	1100	1	t	COMPLETED	\N	null	2026-04-24 17:20:44.013307+00	2026-04-24 17:20:44.013317+00	f	\N	买卖合同
7	TMP_1777050255367	临时档案	1	SALES_CONTRACT	\N	\N	\N	1100	1	t	COMPLETED	\N	null	2026-04-24 17:04:15.405715+00	2026-04-24 17:04:15.405728+00	f	\N	买卖合同
6	TMP_1777050018856	临时档案	1	SALES_CONTRACT	\N	\N	\N	1100	1	t	COMPLETED	\N	null	2026-04-24 17:00:18.896345+00	2026-04-24 17:00:18.896373+00	f	\N	买卖合同
107	PAGE-003	登记申请	1	买卖合同	87	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:40:55.750186+00	2026-05-08 00:40:55.750193+00	f	\N	买卖合同
111	BATCH-DELETE-001	登记申请	1	买卖合同	90	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:40:55.820377+00	2026-05-08 00:40:55.826834+00	t	2026-05-08 00:40:55.826834	买卖合同
146	LIST-002	登记申请	1	买卖合同	119	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:06:04.861453+00	2026-05-09 18:06:04.861464+00	f	\N	买卖合同
147	FILTER-001	登记申请	1	买卖合同	120	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:06:04.88262+00	2026-05-09 18:06:04.882628+00	f	\N	买卖合同
149	BATCH-001	登记申请	1	买卖合同	121	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:06:04.908978+00	2026-05-09 18:06:04.908985+00	f	\N	买卖合同
153	PAGE-000	登记申请	1	买卖合同	124	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:06:04.954475+00	2026-05-09 18:06:04.954483+00	f	\N	买卖合同
155	PAGE-002	登记申请	1	买卖合同	124	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:06:04.965642+00	2026-05-09 18:06:04.965651+00	f	\N	买卖合同
157	PAGE-004	登记申请	1	买卖合同	124	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:06:04.977775+00	2026-05-09 18:06:04.977784+00	f	\N	买卖合同
158	DETAIL-001	登记申请	1	买卖合同	125	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:06:04.993384+00	2026-05-09 18:06:04.993392+00	f	\N	买卖合同
159	DELETE-001	登记申请	1	买卖合同	126	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:06:05.012237+00	2026-05-09 18:06:05.028479+00	t	2026-05-09 18:06:05.028479	买卖合同
152	TYPE-002	登记申请	1	产权证	123	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:06:04.936866+00	2026-05-09 18:06:04.936873+00	f	\N	产权证
161	UPDATE-001	登记申请	1	更新后的档案类型	129	\N	\N	1100	5	f	PENDING	\N	null	2026-05-09 18:06:05.103378+00	2026-05-09 18:06:05.103387+00	f	\N	更新后的档案类型
136	TMP_1778238421368	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-08 11:07:01.383682+00	2026-05-08 11:07:01.385191+00	f	\N	现权证
183	TMP_1778381906532	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-10 02:58:26.571859+00	2026-05-10 02:58:26.571877+00	f	\N	现权证
181	TMP_1778380114317	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-10 02:28:34.362523+00	2026-05-10 02:28:34.362544+00	f	\N	现权证
133	TMP_1778234050245	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-08 09:54:10.254845+00	2026-05-08 09:54:10.254881+00	f	\N	现权证
135	TMP_1778234774693	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-08 10:06:14.736292+00	2026-05-08 10:06:14.736311+00	f	\N	现权证
134	TMP_1778234157508	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-08 09:55:57.517653+00	2026-05-08 09:55:57.517684+00	f	\N	现权证
141	TMP_1778344180905	临时档案	1	CURRENT_CERT	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-09 16:29:40.979355+00	2026-05-09 16:29:40.979382+00	f	\N	现权证
108	PAGE-004	登记申请	1	买卖合同	87	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:40:55.756422+00	2026-05-08 00:40:55.756429+00	f	\N	买卖合同
109	DETAIL-001	登记申请	1	买卖合同	88	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:40:55.771675+00	2026-05-08 00:40:55.771682+00	f	\N	买卖合同
110	DELETE-001	登记申请	1	买卖合同	89	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:40:55.790422+00	2026-05-08 00:40:55.803775+00	t	2026-05-08 00:40:55.803775	买卖合同
114	BIZ-001	登记申请	1	买卖合同	100	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:53:18.095991+00	2026-05-08 00:53:18.095998+00	f	\N	买卖合同
115	LIST-001	登记申请	1	买卖合同	101	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:53:18.107511+00	2026-05-08 00:53:18.107518+00	f	\N	买卖合同
116	LIST-002	登记申请	1	买卖合同	101	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:53:18.111922+00	2026-05-08 00:53:18.111929+00	f	\N	买卖合同
117	FILTER-001	登记申请	1	买卖合同	102	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:53:18.127976+00	2026-05-08 00:53:18.127984+00	f	\N	买卖合同
118	FILTER-002	登记申请	1	买卖合同	102	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:53:18.132062+00	2026-05-08 00:53:18.13207+00	f	\N	买卖合同
119	BATCH-001	登记申请	1	买卖合同	103	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:53:18.148229+00	2026-05-08 00:53:18.148236+00	f	\N	买卖合同
120	BATCH-002	登记申请	1	买卖合同	104	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:53:18.152497+00	2026-05-08 00:53:18.152504+00	f	\N	买卖合同
4	BUS2024002001	SALES	2	SALES_CONTRACT	2	ARCH2024002001	2024年买卖合同001号	1100	8	t	PENDING	\N	{"property": "房产1"}	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	f	\N	买卖合同
38	DELETE-001	登记申请	1	买卖合同	18	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:19.327653+00	2026-05-07 16:08:19.34462+00	t	2026-05-07 16:08:19.34462	买卖合同
39	BATCH-DELETE-001	登记申请	1	买卖合同	19	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:19.364525+00	2026-05-07 16:08:19.372335+00	t	2026-05-07 16:08:19.372335	买卖合同
41	BIZ-001	登记申请	1	买卖合同	28	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:45.624447+00	2026-05-07 16:08:45.62446+00	f	\N	买卖合同
42	LIST-001	登记申请	1	买卖合同	29	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:45.649831+00	2026-05-07 16:08:45.64984+00	f	\N	买卖合同
43	LIST-002	登记申请	1	买卖合同	29	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:45.663963+00	2026-05-07 16:08:45.663973+00	f	\N	买卖合同
44	FILTER-001	登记申请	1	买卖合同	30	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:45.690618+00	2026-05-07 16:08:45.690626+00	f	\N	买卖合同
45	FILTER-002	登记申请	1	买卖合同	30	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:45.697276+00	2026-05-07 16:08:45.697286+00	f	\N	买卖合同
46	BATCH-001	登记申请	1	买卖合同	31	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:45.730717+00	2026-05-07 16:08:45.730726+00	f	\N	买卖合同
47	BATCH-002	登记申请	1	买卖合同	32	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:45.740445+00	2026-05-07 16:08:45.740455+00	f	\N	买卖合同
48	TYPE-001	登记申请	1	买卖合同	33	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:45.774364+00	2026-05-07 16:08:45.774374+00	f	\N	买卖合同
50	PAGE-000	登记申请	1	买卖合同	34	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:45.808619+00	2026-05-07 16:08:45.808632+00	f	\N	买卖合同
51	PAGE-001	登记申请	1	买卖合同	34	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:45.817785+00	2026-05-07 16:08:45.817795+00	f	\N	买卖合同
156	PAGE-003	登记申请	1	买卖合同	124	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:06:04.97184+00	2026-05-09 18:06:04.971849+00	f	\N	买卖合同
160	BATCH-DELETE-001	登记申请	1	买卖合同	127	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:06:05.051916+00	2026-05-09 18:06:05.059691+00	t	2026-05-09 18:06:05.059691	买卖合同
165	FILTER-001	登记申请	1	买卖合同	138	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:09:09.894556+00	2026-05-09 18:09:09.894563+00	f	\N	买卖合同
167	BATCH-001	登记申请	1	买卖合同	139	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:09:09.926294+00	2026-05-09 18:09:09.926303+00	f	\N	买卖合同
171	PAGE-000	登记申请	1	买卖合同	142	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:09:10.056283+00	2026-05-09 18:09:10.056291+00	f	\N	买卖合同
173	PAGE-002	登记申请	1	买卖合同	142	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:09:10.068184+00	2026-05-09 18:09:10.068193+00	f	\N	买卖合同
175	PAGE-004	登记申请	1	买卖合同	142	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:09:10.08359+00	2026-05-09 18:09:10.083609+00	f	\N	买卖合同
176	DETAIL-001	登记申请	1	买卖合同	143	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:09:10.112324+00	2026-05-09 18:09:10.112333+00	f	\N	买卖合同
177	DELETE-001	登记申请	1	买卖合同	144	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:09:10.139593+00	2026-05-09 18:09:10.161417+00	t	2026-05-09 18:09:10.161417	买卖合同
53	PAGE-003	登记申请	1	买卖合同	34	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:45.845006+00	2026-05-07 16:08:45.845027+00	f	\N	买卖合同
57	BIZ-001	登记申请	1	买卖合同	43	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:04.104144+00	2026-05-07 16:09:04.104153+00	f	\N	买卖合同
58	LIST-001	登记申请	1	买卖合同	44	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:04.117592+00	2026-05-07 16:09:04.1176+00	f	\N	买卖合同
59	LIST-002	登记申请	1	买卖合同	44	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:04.12362+00	2026-05-07 16:09:04.123628+00	f	\N	买卖合同
60	FILTER-001	登记申请	1	买卖合同	45	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:04.143874+00	2026-05-07 16:09:04.143883+00	f	\N	买卖合同
61	FILTER-002	登记申请	1	买卖合同	45	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:04.157172+00	2026-05-07 16:09:04.15718+00	f	\N	买卖合同
62	BATCH-001	登记申请	1	买卖合同	46	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:04.183062+00	2026-05-07 16:09:04.183071+00	f	\N	买卖合同
63	BATCH-002	登记申请	1	买卖合同	47	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:04.188803+00	2026-05-07 16:09:04.188812+00	f	\N	买卖合同
64	TYPE-001	登记申请	1	买卖合同	48	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:04.204369+00	2026-05-07 16:09:04.204377+00	f	\N	买卖合同
66	PAGE-000	登记申请	1	买卖合同	49	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:04.225664+00	2026-05-07 16:09:04.225671+00	f	\N	买卖合同
67	PAGE-001	登记申请	1	买卖合同	49	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:04.23018+00	2026-05-07 16:09:04.230188+00	f	\N	买卖合同
68	PAGE-002	登记申请	1	买卖合同	49	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:04.235287+00	2026-05-07 16:09:04.235295+00	f	\N	买卖合同
69	PAGE-003	登记申请	1	买卖合同	49	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:04.240373+00	2026-05-07 16:09:04.240381+00	f	\N	买卖合同
70	PAGE-004	登记申请	1	买卖合同	49	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:04.245325+00	2026-05-07 16:09:04.245333+00	f	\N	买卖合同
71	DETAIL-001	登记申请	1	买卖合同	50	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:04.261014+00	2026-05-07 16:09:04.261023+00	f	\N	买卖合同
72	DELETE-001	登记申请	1	买卖合同	51	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:04.276982+00	2026-05-07 16:09:04.295139+00	t	2026-05-07 16:09:04.295139	买卖合同
73	BATCH-DELETE-001	登记申请	1	买卖合同	52	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:04.317729+00	2026-05-07 16:09:04.337398+00	t	2026-05-07 16:09:04.337398	买卖合同
75	BIZ-001	登记申请	1	买卖合同	61	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:22.870918+00	2026-05-07 16:09:22.870925+00	f	\N	买卖合同
76	LIST-001	登记申请	1	买卖合同	62	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:22.882367+00	2026-05-07 16:09:22.882374+00	f	\N	买卖合同
77	LIST-002	登记申请	1	买卖合同	62	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:22.886472+00	2026-05-07 16:09:22.886479+00	f	\N	买卖合同
78	FILTER-001	登记申请	1	买卖合同	63	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:22.901175+00	2026-05-07 16:09:22.901182+00	f	\N	买卖合同
79	FILTER-002	登记申请	1	买卖合同	63	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:22.904445+00	2026-05-07 16:09:22.904452+00	f	\N	买卖合同
80	BATCH-001	登记申请	1	买卖合同	64	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:22.919739+00	2026-05-07 16:09:22.919746+00	f	\N	买卖合同
81	BATCH-002	登记申请	1	买卖合同	65	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:22.923+00	2026-05-07 16:09:22.923007+00	f	\N	买卖合同
82	TYPE-001	登记申请	1	买卖合同	66	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:22.936823+00	2026-05-07 16:09:22.936831+00	f	\N	买卖合同
84	PAGE-000	登记申请	1	买卖合同	67	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:22.954884+00	2026-05-07 16:09:22.954892+00	f	\N	买卖合同
85	PAGE-001	登记申请	1	买卖合同	67	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:22.959135+00	2026-05-07 16:09:22.959143+00	f	\N	买卖合同
86	PAGE-002	登记申请	1	买卖合同	67	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:22.962835+00	2026-05-07 16:09:22.962842+00	f	\N	买卖合同
87	PAGE-003	登记申请	1	买卖合同	67	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:22.966211+00	2026-05-07 16:09:22.966217+00	f	\N	买卖合同
88	PAGE-004	登记申请	1	买卖合同	67	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:22.969674+00	2026-05-07 16:09:22.969692+00	f	\N	买卖合同
89	DETAIL-001	登记申请	1	买卖合同	68	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:22.98138+00	2026-05-07 16:09:22.981387+00	f	\N	买卖合同
90	DELETE-001	登记申请	1	买卖合同	69	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:22.99368+00	2026-05-07 16:09:23.004735+00	t	2026-05-07 16:09:23.004735	买卖合同
91	BATCH-DELETE-001	登记申请	1	买卖合同	70	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:23.02187+00	2026-05-07 16:09:23.028005+00	t	2026-05-07 16:09:23.028005	买卖合同
93	CHROME-SOFT-1778170453172	登记申请	1	买卖合同	73	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:14:13.204182+00	2026-05-07 16:14:13.218427+00	t	2026-05-07 16:14:13.218427	买卖合同
94	CHROME-SOURCE-1778170716204	登记申请	1	买卖合同	74	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:18:36.217255+00	2026-05-07 16:18:36.225894+00	t	2026-05-07 16:18:36.225894	买卖合同
95	BIZ-001	登记申请	1	买卖合同	81	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:40:55.647601+00	2026-05-08 00:40:55.647608+00	f	\N	买卖合同
96	LIST-001	登记申请	1	买卖合同	82	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:40:55.660578+00	2026-05-08 00:40:55.660585+00	f	\N	买卖合同
97	LIST-002	登记申请	1	买卖合同	82	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:40:55.665702+00	2026-05-08 00:40:55.66571+00	f	\N	买卖合同
98	FILTER-001	登记申请	1	买卖合同	83	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:40:55.682434+00	2026-05-08 00:40:55.682441+00	f	\N	买卖合同
99	FILTER-002	登记申请	1	买卖合同	83	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:40:55.686242+00	2026-05-08 00:40:55.68625+00	f	\N	买卖合同
100	BATCH-001	登记申请	1	买卖合同	84	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:40:55.702685+00	2026-05-08 00:40:55.702692+00	f	\N	买卖合同
101	BATCH-002	登记申请	1	买卖合同	85	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:40:55.70615+00	2026-05-08 00:40:55.706157+00	f	\N	买卖合同
102	TYPE-001	登记申请	1	买卖合同	86	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:40:55.71977+00	2026-05-08 00:40:55.719781+00	f	\N	买卖合同
104	PAGE-000	登记申请	1	买卖合同	87	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:40:55.73745+00	2026-05-08 00:40:55.737458+00	f	\N	买卖合同
105	PAGE-001	登记申请	1	买卖合同	87	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:40:55.741763+00	2026-05-08 00:40:55.74177+00	f	\N	买卖合同
106	PAGE-002	登记申请	1	买卖合同	87	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:40:55.746277+00	2026-05-08 00:40:55.746286+00	f	\N	买卖合同
121	TYPE-001	登记申请	1	买卖合同	105	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:53:18.165397+00	2026-05-08 00:53:18.165406+00	f	\N	买卖合同
123	PAGE-000	登记申请	1	买卖合同	106	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:53:18.183521+00	2026-05-08 00:53:18.183528+00	f	\N	买卖合同
124	PAGE-001	登记申请	1	买卖合同	106	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:53:18.187193+00	2026-05-08 00:53:18.1872+00	f	\N	买卖合同
125	PAGE-002	登记申请	1	买卖合同	106	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:53:18.190707+00	2026-05-08 00:53:18.190713+00	f	\N	买卖合同
126	PAGE-003	登记申请	1	买卖合同	106	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:53:18.194657+00	2026-05-08 00:53:18.194664+00	f	\N	买卖合同
127	PAGE-004	登记申请	1	买卖合同	106	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:53:18.198281+00	2026-05-08 00:53:18.198289+00	f	\N	买卖合同
128	DETAIL-001	登记申请	1	买卖合同	107	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:53:18.211493+00	2026-05-08 00:53:18.211501+00	f	\N	买卖合同
129	DELETE-001	登记申请	1	买卖合同	108	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:53:18.225309+00	2026-05-08 00:53:18.237695+00	t	2026-05-08 00:53:18.237695	买卖合同
130	BATCH-DELETE-001	登记申请	1	买卖合同	109	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:53:18.255624+00	2026-05-08 00:53:18.262245+00	t	2026-05-08 00:53:18.262245	买卖合同
162	BIZ-001	登记申请	1	买卖合同	136	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:09:09.841544+00	2026-05-09 18:09:09.841552+00	f	\N	买卖合同
163	LIST-001	登记申请	1	买卖合同	137	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:09:09.859233+00	2026-05-09 18:09:09.859242+00	f	\N	买卖合同
166	FILTER-002	登记申请	1	买卖合同	138	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:09:09.902294+00	2026-05-09 18:09:09.902303+00	f	\N	买卖合同
168	BATCH-002	登记申请	1	买卖合同	140	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:09:09.976533+00	2026-05-09 18:09:09.976541+00	f	\N	买卖合同
169	TYPE-001	登记申请	1	买卖合同	141	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:09:10.018536+00	2026-05-09 18:09:10.018545+00	f	\N	买卖合同
172	PAGE-001	登记申请	1	买卖合同	142	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:09:10.062043+00	2026-05-09 18:09:10.062053+00	f	\N	买卖合同
174	PAGE-003	登记申请	1	买卖合同	142	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:09:10.074773+00	2026-05-09 18:09:10.074781+00	f	\N	买卖合同
178	BATCH-DELETE-001	登记申请	1	买卖合同	145	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:09:10.193848+00	2026-05-09 18:09:10.205458+00	t	2026-05-09 18:09:10.205458	买卖合同
31	TYPE-002	登记申请	1	产权证	15	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:19.242851+00	2026-05-07 16:08:19.242861+00	f	\N	产权证
49	TYPE-002	登记申请	1	产权证	33	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:08:45.782053+00	2026-05-07 16:08:45.782062+00	f	\N	产权证
170	TYPE-002	登记申请	1	产权证	141	\N	\N	1100	0	f	PENDING	\N	null	2026-05-09 18:09:10.02834+00	2026-05-09 18:09:10.028355+00	f	\N	产权证
65	TYPE-002	登记申请	1	产权证	48	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:04.209581+00	2026-05-07 16:09:04.209589+00	f	\N	产权证
83	TYPE-002	登记申请	1	产权证	66	\N	\N	1100	0	f	PENDING	\N	null	2026-05-07 16:09:22.941115+00	2026-05-07 16:09:22.941122+00	f	\N	产权证
103	TYPE-002	登记申请	1	产权证	86	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:40:55.724115+00	2026-05-08 00:40:55.724123+00	f	\N	产权证
122	TYPE-002	登记申请	1	产权证	105	\N	\N	1100	0	f	PENDING	\N	null	2026-05-08 00:53:18.170006+00	2026-05-08 00:53:18.170014+00	f	\N	产权证
138	TMP_1778342961390	临时档案	1	现权证	\N	\N	\N	1100	1	t	FAILED	\N	null	2026-05-09 16:09:21.424137+00	2026-05-09 16:09:21.424154+00	f	\N	现权证
40	UPDATE-001	登记申请	1	更新后的档案类型	21	\N	\N	1100	5	f	PENDING	\N	null	2026-05-07 16:08:19.411326+00	2026-05-07 16:08:19.411334+00	f	\N	更新后的档案类型
179	UPDATE-001	登记申请	1	更新后的档案类型	147	\N	\N	1100	5	f	PENDING	\N	null	2026-05-09 18:09:10.267443+00	2026-05-09 18:09:10.267452+00	f	\N	更新后的档案类型
74	UPDATE-001	登记申请	1	更新后的档案类型	54	\N	\N	1100	5	f	PENDING	\N	null	2026-05-07 16:09:04.386381+00	2026-05-07 16:09:04.386404+00	f	\N	更新后的档案类型
92	UPDATE-001	登记申请	1	更新后的档案类型	72	\N	\N	1100	5	f	PENDING	\N	null	2026-05-07 16:09:23.059551+00	2026-05-07 16:09:23.059558+00	f	\N	更新后的档案类型
112	UPDATE-001	登记申请	1	更新后的档案类型	92	\N	\N	1100	5	f	PENDING	\N	null	2026-05-08 00:40:55.860004+00	2026-05-08 00:40:55.860011+00	f	\N	更新后的档案类型
131	UPDATE-001	登记申请	1	更新后的档案类型	111	\N	\N	1100	5	f	PENDING	\N	null	2026-05-08 00:53:18.294463+00	2026-05-08 00:53:18.294471+00	f	\N	更新后的档案类型
2	BUS2024001002	MAINTENANCE	2	MAINTENANCE_CONTRACT	1	ARCH2024001002	2024年维修合同002号	1100	3	t	COMPLETED	\N	{"contract_no": "BDC20240300002"}	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	f	\N	MAINTENANCE_CONTRACT
3	BUS2024001003	MAINTENANCE	2	MAINTENANCE_CONTRACT	1	ARCH2024001003	2024年维修合同003号	1100	4	t	PROCESSING	\N	{"contract_no": "BDC20240300003"}	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	f	\N	MAINTENANCE_CONTRACT
1	BUS2024001001	MAINTENANCE	2	MAINTENANCE_CONTRACT	1	ARCH2024001001	2024年维修合同001号	1100	5	t	COMPLETED	\N	{"contract_no": "BDC20240300001"}	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	f	\N	MAINTENANCE_CONTRACT
5	ID20240001	ID_CARD	3	ID_CARD	3	ID20240001	身份证001	2020	1	t	COMPLETED	\N	{"name": "张三"}	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	f	\N	ID_CARD
113	E2E-1778201225132	test_contract	1	test_contract	93	\N	软删除测试档案-1778201225132	1100	0	f	PENDING	\N	{"e2e": true}	2026-05-08 00:47:05.171045+00	2026-05-08 00:47:05.183541+00	t	2026-05-08 00:47:05.183541	test_contract
\.


--
-- Data for Name: bdc_archive_batch; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_archive_batch (id, batch_no, batch_name, division_id, data_source_id, data_source_sql_id, source_type, archive_type, query_conditions, total_count, status, created_by, created_at, updated_at, category, is_deleted, deleted_at, archive_type_name, processed_count, success_count, failed_count, no_file_count, last_progress_at) FROM stdin;
4	BATCH-2EBC32B14D00	测试批次	1	\N	\N	1100	\N	null	10	PENDING	\N	2026-05-07 16:08:18.938727+00	2026-05-07 16:08:18.938738+00	registered	f	\N	\N	0	0	0	0	\N
5	TEST-ca5cefa8	测试批次1	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:18.99353+00	2026-05-07 16:08:18.993542+00	registered	f	\N	\N	0	0	0	0	\N
6	TEST-15838fa5	测试批次2	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:19.002492+00	2026-05-07 16:08:19.002501+00	registered	f	\N	\N	0	0	0	0	\N
9	TEST-083a28a4	详情测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:19.11335+00	2026-05-07 16:08:19.113359+00	registered	f	\N	\N	0	0	0	0	\N
10	TEST-3d867da9	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:19.129581+00	2026-05-07 16:08:19.12959+00	registered	f	\N	\N	0	0	0	0	\N
11	TEST-9cc47d54	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:19.148397+00	2026-05-07 16:08:19.148405+00	registered	f	\N	\N	0	0	0	0	\N
12	TEST-edde26c4	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:19.17503+00	2026-05-07 16:08:19.175039+00	registered	f	\N	\N	0	0	0	0	\N
13	TEST-7d774ff5	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:19.200722+00	2026-05-07 16:08:19.200733+00	registered	f	\N	\N	0	0	0	0	\N
14	TEST-00f54288	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:19.20585+00	2026-05-07 16:08:19.205859+00	registered	f	\N	\N	0	0	0	0	\N
15	TEST-cf68dfc2	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:19.231111+00	2026-05-07 16:08:19.23112+00	registered	f	\N	\N	0	0	0	0	\N
16	TEST-b1ff5b64	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:19.255851+00	2026-05-07 16:08:19.255859+00	registered	f	\N	\N	0	0	0	0	\N
17	TEST-20f84273	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:19.29902+00	2026-05-07 16:08:19.299029+00	registered	f	\N	\N	0	0	0	0	\N
18	TEST-54dca8f7	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:19.320249+00	2026-05-07 16:08:19.320258+00	registered	f	\N	\N	0	0	0	0	\N
19	TEST-e508d772	删除测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:19.360287+00	2026-05-07 16:08:19.372335+00	registered	t	2026-05-07 16:08:19.372335	\N	0	0	0	0	\N
20	TEST-bcfbb913	更新后批次名称	1	\N	\N	1100	\N	null	100	PENDING	\N	2026-05-07 16:08:19.391441+00	2026-05-07 16:08:19.39145+00	registered	f	\N	\N	0	0	0	0	\N
21	TEST-8916b5f6	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:19.406744+00	2026-05-07 16:08:19.406753+00	registered	f	\N	\N	0	0	0	0	\N
22	BATCH-E7FB303E76FC	测试批次	1	\N	\N	1100	\N	null	10	PENDING	\N	2026-05-07 16:08:45.395807+00	2026-05-07 16:08:45.395818+00	registered	f	\N	\N	0	0	0	0	\N
23	TEST-82ed61be	测试批次1	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:45.430645+00	2026-05-07 16:08:45.430656+00	registered	f	\N	\N	0	0	0	0	\N
24	TEST-d2bc06f0	测试批次2	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:45.440797+00	2026-05-07 16:08:45.440807+00	registered	f	\N	\N	0	0	0	0	\N
27	TEST-ce1d25c4	详情测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:45.594562+00	2026-05-07 16:08:45.594572+00	registered	f	\N	\N	0	0	0	0	\N
28	TEST-7fad788c	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:45.615777+00	2026-05-07 16:08:45.615787+00	registered	f	\N	\N	0	0	0	0	\N
29	TEST-d23940f3	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:45.640933+00	2026-05-07 16:08:45.640942+00	registered	f	\N	\N	0	0	0	0	\N
30	TEST-ca62c100	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:45.685433+00	2026-05-07 16:08:45.685443+00	registered	f	\N	\N	0	0	0	0	\N
31	TEST-d8fb7624	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:45.713993+00	2026-05-07 16:08:45.714003+00	registered	f	\N	\N	0	0	0	0	\N
32	TEST-08a23249	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:45.721503+00	2026-05-07 16:08:45.721513+00	registered	f	\N	\N	0	0	0	0	\N
33	TEST-bf02430e	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:45.766847+00	2026-05-07 16:08:45.766884+00	registered	f	\N	\N	0	0	0	0	\N
34	TEST-979aab0a	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:45.800992+00	2026-05-07 16:08:45.801002+00	registered	f	\N	\N	0	0	0	0	\N
35	TEST-8da2029a	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:45.866132+00	2026-05-07 16:08:45.86614+00	registered	f	\N	\N	0	0	0	0	\N
36	TEST-09e491dc	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:08:45.890802+00	2026-05-07 16:08:45.890812+00	registered	f	\N	\N	0	0	0	0	\N
37	BATCH-952B2EF68B86	测试批次	1	\N	\N	1100	\N	null	10	PENDING	\N	2026-05-07 16:09:03.94691+00	2026-05-07 16:09:03.946936+00	registered	f	\N	\N	0	0	0	0	\N
38	TEST-bb31dcca	测试批次1	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:03.973342+00	2026-05-07 16:09:03.973351+00	registered	f	\N	\N	0	0	0	0	\N
39	TEST-fd497fda	测试批次2	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:03.978447+00	2026-05-07 16:09:03.978455+00	registered	f	\N	\N	0	0	0	0	\N
42	TEST-eb2cb568	详情测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:04.086797+00	2026-05-07 16:09:04.086805+00	registered	f	\N	\N	0	0	0	0	\N
43	TEST-5b065ef6	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:04.098724+00	2026-05-07 16:09:04.098733+00	registered	f	\N	\N	0	0	0	0	\N
44	TEST-ae65c2c1	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:04.11353+00	2026-05-07 16:09:04.113538+00	registered	f	\N	\N	0	0	0	0	\N
45	TEST-3876a411	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:04.137567+00	2026-05-07 16:09:04.137575+00	registered	f	\N	\N	0	0	0	0	\N
46	TEST-25fa5a1a	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:04.171639+00	2026-05-07 16:09:04.171649+00	registered	f	\N	\N	0	0	0	0	\N
47	TEST-66da6f83	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:04.177705+00	2026-05-07 16:09:04.177713+00	registered	f	\N	\N	0	0	0	0	\N
48	TEST-570de4e8	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:04.200141+00	2026-05-07 16:09:04.200149+00	registered	f	\N	\N	0	0	0	0	\N
49	TEST-ed340868	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:04.221003+00	2026-05-07 16:09:04.221012+00	registered	f	\N	\N	0	0	0	0	\N
50	TEST-6f12c69f	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:04.256493+00	2026-05-07 16:09:04.256502+00	registered	f	\N	\N	0	0	0	0	\N
51	TEST-9639dc95	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:04.27299+00	2026-05-07 16:09:04.272999+00	registered	f	\N	\N	0	0	0	0	\N
52	TEST-e0f4a69b	删除测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:04.313408+00	2026-05-07 16:09:04.337398+00	registered	t	2026-05-07 16:09:04.337398	\N	0	0	0	0	\N
53	TEST-723fd6b1	更新后批次名称	1	\N	\N	1100	\N	null	100	PENDING	\N	2026-05-07 16:09:04.362464+00	2026-05-07 16:09:04.362472+00	registered	f	\N	\N	0	0	0	0	\N
54	TEST-68490999	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:04.381165+00	2026-05-07 16:09:04.381173+00	registered	f	\N	\N	0	0	0	0	\N
55	BATCH-72909C86BFEF	测试批次	1	\N	\N	1100	\N	null	10	PENDING	\N	2026-05-07 16:09:22.730154+00	2026-05-07 16:09:22.730164+00	registered	f	\N	\N	0	0	0	0	\N
40	TEST-f2cc52fb	买卖合同批次	1	\N	\N	1100	买卖合同	null	0	PENDING	\N	2026-05-07 16:09:04.050782+00	2026-05-07 16:09:04.05079+00	registered	f	\N	买卖合同	0	0	0	0	\N
56	TEST-e815cc27	测试批次1	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:22.754728+00	2026-05-07 16:09:22.754735+00	registered	f	\N	\N	0	0	0	0	\N
57	TEST-e8f032d4	测试批次2	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:22.760747+00	2026-05-07 16:09:22.760755+00	registered	f	\N	\N	0	0	0	0	\N
60	TEST-9ceaf14a	详情测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:22.856716+00	2026-05-07 16:09:22.856724+00	registered	f	\N	\N	0	0	0	0	\N
61	TEST-5e62c831	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:22.866866+00	2026-05-07 16:09:22.866874+00	registered	f	\N	\N	0	0	0	0	\N
62	TEST-411a1f81	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:22.879245+00	2026-05-07 16:09:22.879253+00	registered	f	\N	\N	0	0	0	0	\N
63	TEST-e04f95df	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:22.898172+00	2026-05-07 16:09:22.898179+00	registered	f	\N	\N	0	0	0	0	\N
64	TEST-07d80e89	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:22.913359+00	2026-05-07 16:09:22.913367+00	registered	f	\N	\N	0	0	0	0	\N
65	TEST-fd76076f	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:22.916642+00	2026-05-07 16:09:22.91665+00	registered	f	\N	\N	0	0	0	0	\N
66	TEST-22708045	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:22.933042+00	2026-05-07 16:09:22.93305+00	registered	f	\N	\N	0	0	0	0	\N
67	TEST-5569dbd5	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:22.951452+00	2026-05-07 16:09:22.95146+00	registered	f	\N	\N	0	0	0	0	\N
68	TEST-7f5754c7	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:22.97796+00	2026-05-07 16:09:22.977967+00	registered	f	\N	\N	0	0	0	0	\N
69	TEST-13ba335a	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:22.990891+00	2026-05-07 16:09:22.990898+00	registered	f	\N	\N	0	0	0	0	\N
70	TEST-5be01fc4	删除测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:23.018546+00	2026-05-07 16:09:23.028005+00	registered	t	2026-05-07 16:09:23.028005	\N	0	0	0	0	\N
71	TEST-ced90f84	更新后批次名称	1	\N	\N	1100	\N	null	100	PENDING	\N	2026-05-07 16:09:23.04406+00	2026-05-07 16:09:23.044069+00	registered	f	\N	\N	0	0	0	0	\N
72	TEST-fe0ddb55	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-07 16:09:23.056653+00	2026-05-07 16:09:23.05666+00	registered	f	\N	\N	0	0	0	0	\N
73	BATCH-AE8B011F9744	Chrome软删除批次-1778170453172	1	\N	\N	1100	\N	null	1	PENDING	\N	2026-05-07 16:14:13.177042+00	2026-05-07 16:14:13.177053+00	registered	f	\N	\N	0	0	0	0	\N
74	BATCH-EF856CF79C40	Chrome源码批次-1778170716204	1	\N	\N	1100	\N	null	1	PENDING	\N	2026-05-07 16:18:36.207382+00	2026-05-07 16:18:36.207391+00	registered	f	\N	\N	0	0	0	0	\N
75	BATCH-743C6549FA9A	测试批次	1	\N	\N	1100	\N	null	10	PENDING	\N	2026-05-08 00:40:55.492958+00	2026-05-08 00:40:55.492969+00	registered	f	\N	\N	0	0	0	0	\N
76	TEST-e6906b2e	测试批次1	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:40:55.522678+00	2026-05-08 00:40:55.522688+00	registered	f	\N	\N	0	0	0	0	\N
77	TEST-3afd4916	测试批次2	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:40:55.528577+00	2026-05-08 00:40:55.528585+00	registered	f	\N	\N	0	0	0	0	\N
80	TEST-ea90be77	详情测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:40:55.629934+00	2026-05-08 00:40:55.629942+00	registered	f	\N	\N	0	0	0	0	\N
81	TEST-9a3af40f	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:40:55.642726+00	2026-05-08 00:40:55.642735+00	registered	f	\N	\N	0	0	0	0	\N
82	TEST-03f52480	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:40:55.656535+00	2026-05-08 00:40:55.656542+00	registered	f	\N	\N	0	0	0	0	\N
83	TEST-cc678dfb	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:40:55.678752+00	2026-05-08 00:40:55.67876+00	registered	f	\N	\N	0	0	0	0	\N
84	TEST-0b85872c	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:40:55.69606+00	2026-05-08 00:40:55.696071+00	registered	f	\N	\N	0	0	0	0	\N
85	TEST-5de5e84a	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:40:55.699447+00	2026-05-08 00:40:55.699454+00	registered	f	\N	\N	0	0	0	0	\N
86	TEST-44083f6e	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:40:55.716433+00	2026-05-08 00:40:55.716441+00	registered	f	\N	\N	0	0	0	0	\N
87	TEST-cc36ce50	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:40:55.733988+00	2026-05-08 00:40:55.733995+00	registered	f	\N	\N	0	0	0	0	\N
88	TEST-1b743c96	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:40:55.767731+00	2026-05-08 00:40:55.76774+00	registered	f	\N	\N	0	0	0	0	\N
89	TEST-f34b3ee2	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:40:55.786607+00	2026-05-08 00:40:55.786615+00	registered	f	\N	\N	0	0	0	0	\N
90	TEST-2232f91d	删除测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:40:55.817323+00	2026-05-08 00:40:55.826834+00	registered	t	2026-05-08 00:40:55.826834	\N	0	0	0	0	\N
91	TEST-b77803e1	更新后批次名称	1	\N	\N	1100	\N	null	100	PENDING	\N	2026-05-08 00:40:55.841684+00	2026-05-08 00:40:55.841692+00	registered	f	\N	\N	0	0	0	0	\N
92	TEST-12aacb67	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:40:55.856497+00	2026-05-08 00:40:55.856504+00	registered	f	\N	\N	0	0	0	0	\N
94	BATCH-8C841E6050CF	测试批次	1	\N	\N	1100	\N	null	10	PENDING	\N	2026-05-08 00:53:17.956012+00	2026-05-08 00:53:17.956022+00	registered	f	\N	\N	0	0	0	0	\N
95	TEST-1841ecbd	测试批次1	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:53:17.980254+00	2026-05-08 00:53:17.980261+00	registered	f	\N	\N	0	0	0	0	\N
96	TEST-68d9551d	测试批次2	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:53:17.984322+00	2026-05-08 00:53:17.98433+00	registered	f	\N	\N	0	0	0	0	\N
99	TEST-20028dd4	详情测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:53:18.081603+00	2026-05-08 00:53:18.081615+00	registered	f	\N	\N	0	0	0	0	\N
100	TEST-e113ee76	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:53:18.091948+00	2026-05-08 00:53:18.091956+00	registered	f	\N	\N	0	0	0	0	\N
101	TEST-f4c90cd9	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:53:18.104089+00	2026-05-08 00:53:18.104096+00	registered	f	\N	\N	0	0	0	0	\N
102	TEST-fa75f2eb	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:53:18.124295+00	2026-05-08 00:53:18.124302+00	registered	f	\N	\N	0	0	0	0	\N
103	TEST-d9ad9f14	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:53:18.141576+00	2026-05-08 00:53:18.141584+00	registered	f	\N	\N	0	0	0	0	\N
104	TEST-8b9c3be5	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:53:18.144814+00	2026-05-08 00:53:18.144822+00	registered	f	\N	\N	0	0	0	0	\N
105	TEST-e64f667d	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:53:18.16173+00	2026-05-08 00:53:18.161737+00	registered	f	\N	\N	0	0	0	0	\N
106	TEST-778cf3a3	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:53:18.180073+00	2026-05-08 00:53:18.180083+00	registered	f	\N	\N	0	0	0	0	\N
107	TEST-28f003b1	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:53:18.207551+00	2026-05-08 00:53:18.20756+00	registered	f	\N	\N	0	0	0	0	\N
108	TEST-2554816e	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:53:18.221964+00	2026-05-08 00:53:18.221973+00	registered	f	\N	\N	0	0	0	0	\N
109	TEST-080619a2	删除测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:53:18.252403+00	2026-05-08 00:53:18.262245+00	registered	t	2026-05-08 00:53:18.262245	\N	0	0	0	0	\N
111	TEST-5ede11bd	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-08 00:53:18.291196+00	2026-05-08 00:53:18.291206+00	registered	f	\N	\N	0	0	0	0	\N
110	TEST-36417e78	更新后批次名称	1	\N	\N	1100	\N	null	0	PROCESSING	\N	2026-05-08 00:53:18.278902+00	2026-05-08 00:53:18.278909+00	registered	f	\N	\N	0	0	0	0	\N
112	BATCH-861809B7AC2E	测试批次	1	\N	\N	1100	\N	null	10	PENDING	\N	2026-05-09 18:06:04.671224+00	2026-05-09 18:06:04.671235+00	registered	f	\N	\N	0	0	0	0	\N
113	TEST-5b5df378	测试批次1	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:06:04.701651+00	2026-05-09 18:06:04.701661+00	registered	f	\N	\N	0	0	0	0	\N
114	TEST-42df5786	测试批次2	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:06:04.708+00	2026-05-09 18:06:04.708009+00	registered	f	\N	\N	0	0	0	0	\N
117	TEST-0851cea1	详情测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:06:04.816765+00	2026-05-09 18:06:04.816773+00	registered	f	\N	\N	0	0	0	0	\N
118	TEST-7eddaca1	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:06:04.831938+00	2026-05-09 18:06:04.831949+00	registered	f	\N	\N	0	0	0	0	\N
119	TEST-741dc8ed	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:06:04.848367+00	2026-05-09 18:06:04.848375+00	registered	f	\N	\N	0	0	0	0	\N
120	TEST-042db823	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:06:04.877325+00	2026-05-09 18:06:04.877332+00	registered	f	\N	\N	0	0	0	0	\N
121	TEST-3f5df258	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:06:04.89986+00	2026-05-09 18:06:04.899869+00	registered	f	\N	\N	0	0	0	0	\N
122	TEST-e2fb524e	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:06:04.904495+00	2026-05-09 18:06:04.904503+00	registered	f	\N	\N	0	0	0	0	\N
123	TEST-337375ee	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:06:04.927093+00	2026-05-09 18:06:04.927101+00	registered	f	\N	\N	0	0	0	0	\N
124	TEST-ca534c22	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:06:04.949767+00	2026-05-09 18:06:04.949775+00	registered	f	\N	\N	0	0	0	0	\N
125	TEST-23e9950e	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:06:04.989525+00	2026-05-09 18:06:04.989533+00	registered	f	\N	\N	0	0	0	0	\N
126	TEST-62e06db2	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:06:05.007279+00	2026-05-09 18:06:05.007287+00	registered	f	\N	\N	0	0	0	0	\N
127	TEST-64d7672a	删除测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:06:05.047384+00	2026-05-09 18:06:05.059691+00	registered	t	2026-05-09 18:06:05.059691	\N	0	0	0	0	\N
128	TEST-d9a3b507	更新后批次名称	1	\N	\N	1100	\N	null	100	PENDING	\N	2026-05-09 18:06:05.081737+00	2026-05-09 18:06:05.081745+00	registered	f	\N	\N	0	0	0	0	\N
129	TEST-733ae37a	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:06:05.098812+00	2026-05-09 18:06:05.09882+00	registered	f	\N	\N	0	0	0	0	\N
130	BATCH-925C8ECFD910	测试批次	1	\N	\N	1100	\N	null	10	PENDING	\N	2026-05-09 18:09:09.635098+00	2026-05-09 18:09:09.635111+00	registered	f	\N	\N	0	0	0	0	\N
131	TEST-0cd93e18	测试批次1	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:09:09.669589+00	2026-05-09 18:09:09.669598+00	registered	f	\N	\N	0	0	0	0	\N
132	TEST-028a3405	测试批次2	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:09:09.676052+00	2026-05-09 18:09:09.67606+00	registered	f	\N	\N	0	0	0	0	\N
135	TEST-fbbaa04f	详情测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:09:09.817388+00	2026-05-09 18:09:09.817396+00	registered	f	\N	\N	0	0	0	0	\N
136	TEST-05bdb7ae	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:09:09.835144+00	2026-05-09 18:09:09.835164+00	registered	f	\N	\N	0	0	0	0	\N
137	TEST-d02fc893	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:09:09.853619+00	2026-05-09 18:09:09.853629+00	registered	f	\N	\N	0	0	0	0	\N
138	TEST-f8470be2	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:09:09.888932+00	2026-05-09 18:09:09.888941+00	registered	f	\N	\N	0	0	0	0	\N
139	TEST-8fc27f5c	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:09:09.915331+00	2026-05-09 18:09:09.915339+00	registered	f	\N	\N	0	0	0	0	\N
140	TEST-1f2b11da	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:09:09.920573+00	2026-05-09 18:09:09.920583+00	registered	f	\N	\N	0	0	0	0	\N
141	TEST-7d3858ad	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:09:10.008774+00	2026-05-09 18:09:10.008784+00	registered	f	\N	\N	0	0	0	0	\N
142	TEST-7a371a95	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:09:10.050208+00	2026-05-09 18:09:10.050217+00	registered	f	\N	\N	0	0	0	0	\N
143	TEST-79d19a29	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:09:10.104008+00	2026-05-09 18:09:10.104018+00	registered	f	\N	\N	0	0	0	0	\N
144	TEST-72173a94	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:09:10.132672+00	2026-05-09 18:09:10.132681+00	registered	f	\N	\N	0	0	0	0	\N
145	TEST-d1169482	删除测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:09:10.186756+00	2026-05-09 18:09:10.205458+00	registered	t	2026-05-09 18:09:10.205458	\N	0	0	0	0	\N
146	TEST-1cddfc55	更新后批次名称	1	\N	\N	1100	\N	null	100	PENDING	\N	2026-05-09 18:09:10.234259+00	2026-05-09 18:09:10.234267+00	registered	f	\N	\N	0	0	0	0	\N
147	TEST-173ddc0a	测试批次	1	\N	\N	1100	\N	null	0	PENDING	\N	2026-05-09 18:09:10.260461+00	2026-05-09 18:09:10.260471+00	registered	f	\N	\N	0	0	0	0	\N
133	TEST-3c438a98	买卖合同批次	1	\N	\N	1100	买卖合同	null	0	PENDING	\N	2026-05-09 18:09:09.77122+00	2026-05-09 18:09:09.771229+00	registered	f	\N	买卖合同	0	0	0	0	\N
150	TEST-ARCHIVE-001	测试-档案获取-001	2	\N	\N	manual	\N	\N	0	active	\N	2026-05-11 15:54:01.700649+00	2026-05-11 15:54:01.700649+00	registered	f	\N	\N	0	0	0	0	\N
148	E2E-BATCH-20260509181756	E2E全流程测试批次-20260509181756	1	\N	\N	1100	CURRENT_CERT	{"scenario" : "fullflow", "operator" : "codex", "trace_id" : "20260509181756"}	0	READY	1	2026-05-09 18:17:56.054409+00	2026-05-09 18:17:56.054409+00	registered	f	\N	现权证	0	0	0	0	\N
2	BATCH2024002	2024年第二批买卖合同数据	2	\N	\N	1100	SALES_CONTRACT	{"year": 2024}	0	PROCESSING	1	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	registered	f	\N	买卖合同	0	0	0	0	\N
115	TEST-6f3187f3	买卖合同批次	1	\N	\N	1100	买卖合同	null	0	PENDING	\N	2026-05-09 18:06:04.778293+00	2026-05-09 18:06:04.778317+00	registered	f	\N	买卖合同	0	0	0	0	\N
97	TEST-c14007e8	买卖合同批次	1	\N	\N	1100	买卖合同	null	0	PENDING	\N	2026-05-08 00:53:18.04759+00	2026-05-08 00:53:18.047601+00	registered	f	\N	买卖合同	0	0	0	0	\N
78	TEST-f14be428	买卖合同批次	1	\N	\N	1100	买卖合同	null	0	PENDING	\N	2026-05-08 00:40:55.594735+00	2026-05-08 00:40:55.594743+00	registered	f	\N	买卖合同	0	0	0	0	\N
58	TEST-3ba8595d	买卖合同批次	1	\N	\N	1100	买卖合同	null	0	PENDING	\N	2026-05-07 16:09:22.823438+00	2026-05-07 16:09:22.823446+00	registered	f	\N	买卖合同	0	0	0	0	\N
25	TEST-731e8711	买卖合同批次	1	\N	\N	1100	买卖合同	null	0	PENDING	\N	2026-05-07 16:08:45.535583+00	2026-05-07 16:08:45.53564+00	registered	f	\N	买卖合同	0	0	0	0	\N
7	TEST-7fd54f96	买卖合同批次	1	\N	\N	1100	买卖合同	null	0	PENDING	\N	2026-05-07 16:08:19.073979+00	2026-05-07 16:08:19.073988+00	registered	f	\N	买卖合同	0	0	0	0	\N
134	TEST-d5adccd7	产权证批次	1	\N	\N	1100	产权证	null	0	PENDING	\N	2026-05-09 18:09:09.779486+00	2026-05-09 18:09:09.779494+00	registered	f	\N	产权证	0	0	0	0	\N
116	TEST-ce302ef8	产权证批次	1	\N	\N	1100	产权证	null	0	PENDING	\N	2026-05-09 18:06:04.785481+00	2026-05-09 18:06:04.78549+00	registered	f	\N	产权证	0	0	0	0	\N
98	TEST-45d48811	产权证批次	1	\N	\N	1100	产权证	null	0	PENDING	\N	2026-05-08 00:53:18.054367+00	2026-05-08 00:53:18.054375+00	registered	f	\N	产权证	0	0	0	0	\N
79	TEST-d1d61b85	产权证批次	1	\N	\N	1100	产权证	null	0	PENDING	\N	2026-05-08 00:40:55.60108+00	2026-05-08 00:40:55.601087+00	registered	f	\N	产权证	0	0	0	0	\N
59	TEST-0b693413	产权证批次	1	\N	\N	1100	产权证	null	0	PENDING	\N	2026-05-07 16:09:22.829576+00	2026-05-07 16:09:22.829584+00	registered	f	\N	产权证	0	0	0	0	\N
41	TEST-5bed0de2	产权证批次	1	\N	\N	1100	产权证	null	0	PENDING	\N	2026-05-07 16:09:04.057494+00	2026-05-07 16:09:04.057503+00	registered	f	\N	产权证	0	0	0	0	\N
26	TEST-0b843a78	产权证批次	1	\N	\N	1100	产权证	null	0	PENDING	\N	2026-05-07 16:08:45.547226+00	2026-05-07 16:08:45.547239+00	registered	f	\N	产权证	0	0	0	0	\N
8	TEST-94f70ded	产权证批次	1	\N	\N	1100	产权证	null	0	PENDING	\N	2026-05-07 16:08:19.080847+00	2026-05-07 16:08:19.080856+00	registered	f	\N	产权证	0	0	0	0	\N
1	BATCH2024001	2024年第一批维修合同数据	2	\N	\N	1100	MAINTENANCE_CONTRACT	{"year": 2024}	0	COMPLETED	1	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	registered	f	\N	MAINTENANCE_CONTRACT	0	0	0	0	\N
3	BATCH2024003	朝阳区身份证数据	3	\N	\N	2020	ID_CARD	{"status": "valid"}	0	PROCESSING	1	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	registered	f	\N	ID_CARD	0	0	0	0	\N
93	BATCH-01C4E7420A45	全流程软删除测试-1778201225132	1	\N	\N	1100	test_contract	{"e2e": true}	0	PENDING	\N	2026-05-08 00:47:05.137326+00	2026-05-08 00:47:05.137337+00	registered	f	\N	test_contract	0	0	0	0	\N
151	BATCH-TEST-001	档案文件测试批次	2	\N	\N	1910	\N	\N	0	COMPLETED	\N	2026-05-12 15:32:32.451069+00	2026-05-12 15:32:32.451069+00	registered	f	\N	\N	0	0	0	0	\N
\.


--
-- Data for Name: bdc_archive_file; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_archive_file (id, archive_id, file_uuid, file_name, file_path, file_size, file_type, page_number, width, height, dpi, is_preprocessed, preprocess_params, storage_location, created_at, updated_at, is_deleted, deleted_at, division_id, instid, itemid, itemname, showname, pageno, imgno, cred_id, cred_name, ocr_img_type, dyid, img_urls, ocr_type, has_task, img_width, img_height, batch_no) FROM stdin;
1	1	file-uuid-001	合同001_第1页.jpg	/archive/2024/03/001_1.jpg	1024000	jpg	1	2480	3508	300	t	\N	minio	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
2	1	file-uuid-002	合同001_第2页.jpg	/archive/2024/03/001_2.jpg	980000	jpg	2	2480	3508	300	t	\N	minio	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
3	2	file-uuid-003	合同002_第1页.jpg	/archive/2024/03/002_1.jpg	1050000	jpg	1	2480	3508	300	t	\N	minio	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
4	5	file-uuid-004	身份证001.jpg	/archive/2024/03/id_001.jpg	520000	jpg	1	2480	3508	300	t	\N	minio	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
5	6	840366eb-fc82-4a44-bc40-f442943e5bf5	房屋性质-商品房-出售登记表.pdf	preprocessed/a69e628b76e94cf085ebd4e84d29961c.jpg	318063	pdf	1	\N	\N	\N	t	{"preprocess_type": "pdf_to_image", "dpi": 150, "quality": null, "page_count": 1, "original_size": 318063, "processed_size": 273815}	minio	2026-04-24 17:00:18.973311+00	2026-04-24 17:00:18.973321+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
6	7	d18bc724-a02a-4f73-854a-8b9343912e2a	房屋性质-商品房-出售登记表.pdf	preprocessed/4ad5dc21bbbb408d819908d4d97e31b9.jpg	318063	pdf	1	\N	\N	\N	t	{"preprocess_type": "pdf_to_image", "dpi": 150, "quality": null, "page_count": 1, "original_size": 318063, "processed_size": 273815}	minio	2026-04-24 17:04:15.440736+00	2026-04-24 17:04:15.440747+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
7	8	27770617-161d-441b-8916-bba874a2e995	房屋性质-商品房-出售登记表2.png	archives/8/28e06f664c054c1897646cc576055e8b.png	224070	png	1	\N	\N	\N	f	null	minio	2026-04-24 17:12:49.875419+00	2026-04-24 17:12:49.87543+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
8	9	213d5bd9-14a0-4e61-b2ad-e0ce4ec6db12	房屋性质-商品房-出售登记表.pdf	preprocessed/cf7071fde66e492cb553134433eb01c0.jpg	318063	pdf	1	\N	\N	\N	t	{"preprocess_type": "pdf_to_image", "dpi": 150, "quality": null, "page_count": 1, "original_size": 318063, "processed_size": 273815}	minio	2026-04-24 17:20:44.047789+00	2026-04-24 17:20:44.0478+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
9	10	0b2f9d83-1344-406e-90a8-291d53703a6b	房屋性质-商品房-出售登记表.pdf	preprocessed/45fee2741d0c491c83db7aae6d4de1ad.jpg	318063	pdf	1	\N	\N	\N	t	{"preprocess_type": "pdf_to_image", "dpi": 150, "quality": null, "page_count": 1, "original_size": 318063, "processed_size": 273815}	minio	2026-04-24 17:45:20.025047+00	2026-04-24 17:45:20.025059+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
10	11	f5dc9eaf-7490-4e02-837f-2116d3c28d95	房屋性质-商品房-出售登记表.pdf	preprocessed/11d27e1852214d48b8d6f793151906ee.jpg	318063	pdf	1	\N	\N	\N	t	{"preprocess_type": "pdf_to_image", "dpi": 150, "quality": null, "page_count": 1, "original_size": 318063, "processed_size": 273815}	minio	2026-04-24 17:56:50.271836+00	2026-04-24 17:56:50.271848+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
11	12	f671512f-ff17-487f-9076-10f431cdbe7b	房屋性质-商品房-出售登记表2.png	archives/12/e721d080ecab4ee5ab931d657b8b9d69.png	224070	png	1	\N	\N	\N	f	null	minio	2026-04-24 18:04:27.904626+00	2026-04-24 18:04:27.904656+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
12	13	daadf76f-b065-423c-90b0-73b6831beddc	房屋性质-商品房-出售登记表.pdf	preprocessed/23406cbbeab44dd8af7097979e8eb914.jpg	318063	pdf	1	\N	\N	\N	t	{"preprocess_type": "pdf_to_image", "dpi": 150, "quality": null, "page_count": 1, "original_size": 318063, "processed_size": 273815}	minio	2026-04-25 02:51:22.734182+00	2026-04-25 02:51:22.734194+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
13	14	93e16290-2482-4b71-85fb-5ff753147d1d	微信图片_20260427170521_1781_28.png	archives/14/26c06f62c585434294dbf5290b02e089.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-07 01:10:29.763561+00	2026-05-07 01:10:29.763573+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
14	15	d02ca2cf-a863-4a7b-9e7f-373c5f58ce1a	微信图片_20260427170521_1781_28.png	archives/15/657672f91e7042dc9db6e0f377dd5e03.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-07 06:32:45.65284+00	2026-05-07 06:32:45.652854+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
15	16	6e456084-73ec-4e7b-a306-776cd286b96d	微信图片_20260427170521_1781_28.png	archives/16/8aeb9c27eea043aeb92cd1c8e61a2512.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-07 06:36:26.917922+00	2026-05-07 06:36:26.917936+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
16	17	b75c11dc-5cfd-4a01-8137-cb3d05d468df	微信图片_20260427170521_1781_28.png	archives/17/e217ea75fb0f47d48d756bca6603d94b.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-07 08:00:12.021264+00	2026-05-07 08:00:12.02128+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
17	18	ce48c962-8707-427b-bc20-10e025f3c858	微信图片_20260427170521_1781_28.png	archives/18/6a3c4167ba3042078d74b943a180a628.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-07 08:02:32.992415+00	2026-05-07 08:02:32.992428+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
18	19	1fd6769a-1ee7-4b6a-bc6b-32fb41bee460	微信图片_20260427170521_1781_28.png	archives/19/11d419d7b7b948fab4546052850c505d.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-07 08:05:54.580694+00	2026-05-07 08:05:54.580707+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
19	20	6685ec4c-0e28-42cb-86a1-d1088c79b6be	微信图片_20260427170521_1781_28.png	archives/20/5cede924ca114da08c892c5f8af65703.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-07 08:11:05.704604+00	2026-05-07 08:11:05.704617+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
20	21	ced2d1bb-90bc-43a0-ae54-1d3eb582b1ab	微信图片_20260427170521_1781_28.png	archives/21/65a9020bffef499b94d7992fc87913a2.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-07 08:12:05.184292+00	2026-05-07 08:12:05.184305+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
21	22	00f6533b-24d1-4238-b275-89e0c3921e88	微信图片_20260427170521_1781_28.png	archives/22/e9a7d9ba07ab47d18d85589f2c99794a.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-07 08:16:02.669882+00	2026-05-07 08:16:02.669895+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
22	38	DELETE-FILE-001	delete-file.pdf	\N	\N	\N	1	\N	\N	\N	f	null	\N	2026-05-07 16:08:19.331628+00	2026-05-07 16:08:19.34462+00	t	2026-05-07 16:08:19.34462	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
24	72	DELETE-FILE-65ac24cb133342139b028bc3d1770835	delete-file.pdf	\N	\N	\N	1	\N	\N	\N	f	null	\N	2026-05-07 16:09:04.282538+00	2026-05-07 16:09:04.295139+00	t	2026-05-07 16:09:04.295139	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
25	90	DELETE-FILE-906f74fc8fbb442e88a422abc2afd12d	delete-file.pdf	\N	\N	\N	1	\N	\N	\N	f	null	\N	2026-05-07 16:09:22.996135+00	2026-05-07 16:09:23.004735+00	t	2026-05-07 16:09:23.004735	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
26	110	DELETE-FILE-5cb7873e6d4f4531a9d4256eb84d41fd	delete-file.pdf	\N	\N	\N	1	\N	\N	\N	f	null	\N	2026-05-08 00:40:55.793438+00	2026-05-08 00:40:55.803775+00	t	2026-05-08 00:40:55.803775	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
27	129	DELETE-FILE-3083812aaf344c429ee83b723e234d4d	delete-file.pdf	\N	\N	\N	1	\N	\N	\N	f	null	\N	2026-05-08 00:53:18.228327+00	2026-05-08 00:53:18.237695+00	t	2026-05-08 00:53:18.237695	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
28	132	cc27bc1f-cb34-4e74-b19d-68e8c1a7904b	微信图片_20260427170521_1781_28.png	archives/132/fbf5f6f207e04d958b65719c8045a477.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-08 04:00:58.862508+00	2026-05-08 04:00:58.862532+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
29	133	6fb44c52-ac83-4b83-a669-443e46ab0efe	京办_20260424180701.png	archives/133/af60639b69004a7c99489851070b725f.png	34384	png	1	\N	\N	\N	f	null	minio	2026-05-08 09:54:10.294439+00	2026-05-08 09:54:10.294451+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
30	134	97b7db50-da56-48bf-93b6-adf37e936058	微信图片_20260427170521_1781_28.png	archives/134/8958c812fec04755b7d4a876c6aa587e.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-08 09:55:57.54801+00	2026-05-08 09:55:57.548026+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
31	135	4d687c4f-b257-4e9a-8bbe-2b2f83a4e2e7	微信图片_20260427170521_1781_28.png	archives/135/c7ec43d0e1df4871a3ca7c449015cebc.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-08 10:06:14.807036+00	2026-05-08 10:06:14.807049+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
32	136	6588b488-fa7d-433d-820f-47b09964eba9	微信图片_20260427170521_1781_28.png	archives/136/bd6541d1c9a047f9856e4672c1e88937.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-08 11:07:01.443077+00	2026-05-08 11:07:01.443089+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
33	137	778a89ea-5e7c-43a9-bb6d-cbf68ab11db1	微信图片_20260427170521_1781_28.png	archives/137/baad501ffd5a42139b13d128a0860734.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-08 11:07:42.836368+00	2026-05-08 11:07:42.836379+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
34	138	986a0ec7-ce7d-4342-9395-9d1b5f7eeb01	微信图片_20260427170521_1781_28.png	archives/138/966a40179af44f619d509879782d159b.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-09 16:09:21.500414+00	2026-05-09 16:09:21.500473+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
35	139	7c668fdf-a271-46dd-98d2-d7d2ff016791	京办_20260424180701.png	archives/139/d2fa21492d064721a31c40b8da06c766.png	34384	png	1	\N	\N	\N	f	null	minio	2026-05-09 16:11:55.391086+00	2026-05-09 16:11:55.391098+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
36	140	f17279ca-bfc1-4343-affa-235db44a2dec	微信图片_20260427170521_1781_28.png	archives/140/d1c900ee9d604b379b2604588c9c061d.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-09 16:12:50.343804+00	2026-05-09 16:12:50.343816+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
37	141	127ef1f4-9536-469f-895e-396e7d26af93	微信图片_20260427170521_1781_28.png	archives/141/a04eabf61b6c4f8b9f9872f6aa27019e.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-09 16:29:41.036446+00	2026-05-09 16:29:41.036456+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
39	143	be7ded0c-fd95-4cfb-baed-4e2eae0de6c6	微信图片_20260427170521_1781_28.png	archives/143/5912e4ac92594ae2b77e9b65b1da337c.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-09 17:01:49.194265+00	2026-05-09 17:01:49.194277+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
38	142	c1f87a47-a6d3-4115-b760-0f5905bd36a0	微信图片_20260427170521_1781_28.png	archives/142/efa2d39fa1ea475080a21d7b541b3a70.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-09 16:29:53.714619+00	2026-05-09 16:29:53.714633+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
40	159	DELETE-FILE-c6a75d8a59f349cebd82be506e3565b7	delete-file.pdf	\N	\N	\N	1	\N	\N	\N	f	null	\N	2026-05-09 18:06:05.017079+00	2026-05-09 18:06:05.028479+00	t	2026-05-09 18:06:05.028479	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
41	177	DELETE-FILE-17d95e7d36f04e52957172519172368b	delete-file.pdf	\N	\N	\N	1	\N	\N	\N	f	null	\N	2026-05-09 18:09:10.145856+00	2026-05-09 18:09:10.161417+00	t	2026-05-09 18:09:10.161417	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
42	180	e2e-20260509181756-p1	现权证_第1页.png	/e2e/fullflow/20260509181756/page-1.png	523112	image/png	1	2480	3508	300	t	\N	minio	2026-05-09 18:17:56.054409+00	2026-05-09 18:17:56.054409+00	f	\N	1	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
43	180	e2e-20260509181756-p2	现权证_第2页.png	/e2e/fullflow/20260509181756/page-2.png	498877	image/png	2	2480	3508	300	t	\N	minio	2026-05-09 18:17:56.054409+00	2026-05-09 18:17:56.054409+00	f	\N	1	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
44	181	291be8f8-9abc-4176-b1e8-2e9e0c24813d	微信图片_20260427170521_1781_28.png	archives/181/3110f083cbd04b1f81fc6893e0e36d5b.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-10 02:28:34.410851+00	2026-05-10 02:28:34.410862+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
45	182	6d428922-cc37-47ff-b6f4-daabe3b80fb3	微信图片_20260427170521_1781_28.png	archives/182/7128a1165dc5418dbffc198e7a0bd0b8.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-10 02:31:32.073181+00	2026-05-10 02:31:32.073192+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
46	183	0ea5b25c-24ee-4d58-9ded-b3e78e46ffe7	微信图片_20260427170521_1781_28.png	archives/183/bfb9d801d6a84df5845b5537aabc98bc.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-10 02:58:26.622707+00	2026-05-10 02:58:26.622718+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
47	184	2beb0597-46d2-44d0-a7e5-39f258b6bbf2	微信图片_20260427170521_1781_28.png	archives/184/a124a4c6a80a48089a474c85f891293b.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-10 02:58:39.713455+00	2026-05-10 02:58:39.713468+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
48	185	ca4b1ca8-a639-42f8-9de7-7d50912efd1a	微信图片_20260427170521_1781_28.png	archives/185/bdb4f3e1085a4c2dbc3190db8eea3733.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-10 07:14:25.539901+00	2026-05-10 07:14:25.539913+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
49	186	81812ab1-ebd9-4a4b-a4d5-8aec629567a3	微信图片_20260427170521_1781_28.png	archives/186/94290394b76848fb8eff17ed3a4bd7e4.png	268493	png	1	\N	\N	\N	f	null	minio	2026-05-10 07:15:42.661888+00	2026-05-10 07:15:42.661905+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
50	187	160791bb-8624-4bcf-a65d-1aed8b1f4a6a	买卖合同-1.png	preprocessed/3ee8e8afab894767ae28bad9d98cb155.png	279784	png	1	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 279784, "processed_size": 84961}	minio	2026-05-11 16:20:53.32154+00	2026-05-11 16:20:53.321554+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
51	187	886a9683-eee4-4f6b-a9d3-f4754228765e	买卖合同-1.png	preprocessed/cdcd80c935064abcb60d7590295375df.png	279784	png	2	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 279784, "processed_size": 84961}	minio	2026-05-11 16:21:16.119064+00	2026-05-11 16:21:16.119077+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
52	187	0497a295-bb4f-4da9-a244-a121823d58c2	买卖合同-2.png	preprocessed/1882ea82616f49abb395989656be459a.png	262406	png	3	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 262406, "processed_size": 74753}	minio	2026-05-11 16:21:16.158271+00	2026-05-11 16:21:16.158281+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
53	188	e22ab287-06da-46bd-b1e1-68db9266f6d2	买卖合同-1.png	preprocessed/83088c2cc3f54ad7a3b0fba87cab2807.png	279784	png	1	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 279784, "processed_size": 84961}	minio	2026-05-11 16:21:16.193158+00	2026-05-11 16:21:16.193168+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
56	189	879876a0-a37d-461a-97de-5047ca479ac6	房屋登记表-2.jpeg	preprocessed/d0191063539c451e9ba1f1e5cb6f90e2.jpeg	186595	jpeg	2	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 186595, "processed_size": 110722}	minio	2026-05-11 16:21:16.289006+00	2026-05-11 16:21:16.289017+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
59	190	2de1c05e-ceee-4f70-b46d-f0974bc1671b	不动产登记申请书-1.jpeg	preprocessed/c57818d9d65b40f89343415894b0e82e.jpeg	55202	jpeg	1	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 55202, "processed_size": 54700}	minio	2026-05-11 16:21:16.383461+00	2026-05-11 16:21:16.383471+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
62	191	0231a14b-c891-4ee9-8466-811b57a91116	不动产登记申请书-4.jpeg	preprocessed/6643e29f17a54e3d85888c12bc119298.jpeg	429173	jpeg	1	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 429173, "processed_size": 134652}	minio	2026-05-11 16:21:16.532686+00	2026-05-11 16:21:16.532697+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
65	192	02e8ad34-97d3-4dd3-93c4-4bdc1b410ebf	领证凭证-1.png	preprocessed/af09b7494b084891ad64b406bb6b6c95.png	95247	png	1	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 95247, "processed_size": 56924}	minio	2026-05-11 16:21:16.632781+00	2026-05-11 16:21:16.632792+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
54	188	5990be72-9992-4eef-9269-ee60e2182bb8	买卖合同-2.png	preprocessed/c0bd3a763d8c4ec1985c8cd1781b9f63.png	262406	png	2	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 262406, "processed_size": 74753}	minio	2026-05-11 16:21:16.227076+00	2026-05-11 16:21:16.227086+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
57	189	41cf11fa-8d0a-460d-84fe-f48d9472eebd	房屋登记表-3.jpeg	preprocessed/9d7bacaffdf4476dbc49f6d2813be3ea.jpeg	324046	jpeg	3	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 324046, "processed_size": 145946}	minio	2026-05-11 16:21:16.323678+00	2026-05-11 16:21:16.323689+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
60	190	8eea480d-f973-4ea8-a1bf-866e6df1866a	不动产登记申请书-2.jpeg	preprocessed/c5767a47810f457f9e68a6bfeb4f2851.jpeg	1416308	jpeg	2	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 1416308, "processed_size": 155036}	minio	2026-05-11 16:21:16.44806+00	2026-05-11 16:21:16.448072+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
63	191	91ccfc07-c855-41f0-966a-e57cbdc3fa28	不动产登记申请书-5.jpeg	preprocessed/3b3d772de6584e76978c79b04881e135.jpeg	381900	jpeg	2	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 381900, "processed_size": 124628}	minio	2026-05-11 16:21:16.56858+00	2026-05-11 16:21:16.568591+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
66	192	1ab6b6fe-0627-49ba-96d1-6c7d8ea8a111	领证凭证-2.png	preprocessed/02eb61e926e3488d8d146b151e38ef07.png	87790	png	2	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 87790, "processed_size": 36500}	minio	2026-05-11 16:21:16.66203+00	2026-05-11 16:21:16.662039+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
55	189	26887f5b-2aed-4196-b5f3-c9b41f7f0c64	房屋登记表-1.jpeg	preprocessed/5e0e7b4be23342878cb24f3c1b798cca.jpeg	76968	jpeg	1	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 76968, "processed_size": 78710}	minio	2026-05-11 16:21:16.257936+00	2026-05-11 16:21:16.257945+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
67	193	bbeab496-64b4-44d3-b7c5-6a42ef1a2063	审批书.png	preprocessed/c39cf4d72d9d4c03b1b2c8ad8f9c4bf9.png	254126	png	1	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 254126, "processed_size": 113768}	minio	2026-05-11 16:21:16.693992+00	2026-05-11 16:21:16.694003+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
58	189	55e27d20-055c-4c3d-a74d-1e95e34cb255	房屋登记表-4.jpeg	preprocessed/cf8ff7e0cb454e43a31322f98afdbc02.jpeg	89403	jpeg	4	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 89403, "processed_size": 60066}	minio	2026-05-11 16:21:16.353036+00	2026-05-11 16:21:16.353047+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
61	190	b2cce9c4-230a-4063-9898-f74a88073374	不动产登记申请书-3.jpeg	preprocessed/f04ce65fbf9844a986ba6b449c09fa26.jpeg	776138	jpeg	3	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 776138, "processed_size": 139547}	minio	2026-05-11 16:21:16.497295+00	2026-05-11 16:21:16.497306+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
64	191	21afb9db-9521-4360-b484-febab9dc3a4c	不动产登记申请书-6.jpeg	preprocessed/b5ef079a530845eb9dbd5336e4660d0d.jpeg	265074	jpeg	3	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 265074, "processed_size": 121346}	minio	2026-05-11 16:21:16.602672+00	2026-05-11 16:21:16.602683+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
68	194	028db182-1288-45c6-8eb0-1030e84fe4cb	受理通知书-1.png	preprocessed/5493fa2c07f64e408ba954ab3f692b2d.png	170297	png	1	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 170297, "processed_size": 59072}	minio	2026-05-11 16:21:16.724708+00	2026-05-11 16:21:16.724719+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
69	194	e8f311dd-1147-463a-8e8f-d667dfa5f95a	受理通知书-2.png	preprocessed/05242d68903647708b476cb88777ae11.png	170297	png	2	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 170297, "processed_size": 59072}	minio	2026-05-11 16:21:16.756863+00	2026-05-11 16:21:16.756873+00	f	\N	0	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
70	195	a4079c59-a2e6-406b-9035-aa454b82827f	不动产登记申请书-1.jpeg	preprocessed/76b2a7ec2051496e9308b3972f5f5a89.jpeg	55202	image/jpeg	1	\N	\N	\N	t	{"preprocess_type": "all", "dpi": null, "quality": null, "page_count": 1, "original_size": 55202, "processed_size": 54700}	minio	2026-05-12 15:37:13.562392+00	2026-05-12 15:37:13.562392+00	f	\N	2	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
71	196	a79785bc-58e4-47b4-8bce-58f40d676779	不动产登记申请书-2.jpeg	preprocessed/3a26de6dbabe484abe7baa1743977e15.jpeg	1416308	image/jpeg	1	\N	\N	\N	t	{"preprocess_type": "image", "page_count": 1, "original_size": 1416308, "processed_size": 155036, "compression_strategy": "lossless"}	minio	2026-05-12 15:37:13.562392+00	2026-05-12 15:37:13.562392+00	f	\N	2	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
72	197	95497412-fb6b-4c7b-8e3e-8a90050f6f24	不动产登记申请书-3.jpeg	preprocessed/b2b151e1bf5e4b009853f138b026a767.jpeg	776138	image/jpeg	1	\N	\N	\N	t	{"preprocess_type": "image", "page_count": 1, "original_size": 776138, "processed_size": 139547, "compression_strategy": "visually_lossless"}	minio	2026-05-12 15:37:13.562392+00	2026-05-12 15:37:13.562392+00	f	\N	2	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
73	198	1eca9a33-6986-470a-868c-d3acb4397a9d	不动产登记申请书-4.jpeg	preprocessed/823bbb7d2dcd4ec38fc21ef3787228ba.jpeg	429173	image/jpeg	1	\N	\N	\N	t	{"preprocess_type": "image", "page_count": 1, "original_size": 429173, "processed_size": 134652, "compression_strategy": "visually_lossless"}	minio	2026-05-12 15:37:13.562392+00	2026-05-12 15:37:13.562392+00	f	\N	2	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
74	199	c3edba2a-6af2-47fe-aa2c-85d15cfba551	不动产登记申请书-5.jpeg	preprocessed/2595727812d14c02a1be84b453f8073c.jpeg	381900	image/jpeg	1	\N	\N	\N	t	{"preprocess_type": "image", "page_count": 1, "original_size": 381900, "processed_size": 124628, "compression_strategy": "visually_lossless"}	minio	2026-05-12 15:37:13.562392+00	2026-05-12 15:37:13.562392+00	f	\N	2	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
75	200	2f8256a0-aa8d-449b-81ed-44643cff0571	不动产登记申请书-6.jpeg	preprocessed/4300b22e759746e9a5c78d33a6420f08.jpeg	265074	image/jpeg	1	\N	\N	\N	t	{"preprocess_type": "image", "page_count": 1, "original_size": 265074, "processed_size": 121346, "compression_strategy": "visually_lossless"}	minio	2026-05-12 15:37:13.562392+00	2026-05-12 15:37:13.562392+00	f	\N	2	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
76	201	00b557c1-0f0c-4059-a372-c97dc81cb212	房屋登记表-1.jpeg	preprocessed/89a448dbe0854018b3becd5a47392688.jpeg	76968	image/jpeg	1	\N	\N	\N	t	{"preprocess_type": "image", "page_count": 1, "original_size": 76968, "processed_size": 78710, "compression_strategy": "visually_lossless"}	minio	2026-05-12 15:37:13.562392+00	2026-05-12 15:37:13.562392+00	f	\N	2	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
77	202	f03e8f5e-67bb-43f3-8291-dfb997b99ad1	房屋登记表-2.jpeg	preprocessed/06346fcbb4774f9085858902eca6dad8.jpeg	186595	image/jpeg	1	\N	\N	\N	t	{"preprocess_type": "image", "page_count": 1, "original_size": 186595, "processed_size": 110722, "compression_strategy": "visually_lossless"}	minio	2026-05-12 15:37:13.562392+00	2026-05-12 15:37:13.562392+00	f	\N	2	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
78	203	154a25f3-1cc8-4f74-b4b9-235c7919f1ae	房屋登记表-3.jpeg	preprocessed/9bc43de95b6045f5a976525c496b1ac4.jpeg	324046	image/jpeg	1	\N	\N	\N	t	{"preprocess_type": "image", "page_count": 1, "original_size": 324046, "processed_size": 145946, "compression_strategy": "visually_lossless"}	minio	2026-05-12 15:37:13.562392+00	2026-05-12 15:37:13.562392+00	f	\N	2	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
79	204	7c7184fb-ff2d-4842-94fd-73c3d8e598ff	房屋登记表-4.jpeg	preprocessed/f8b9d761438b49faa76626a9029a8b54.jpeg	89403	image/jpeg	1	\N	\N	\N	t	{"preprocess_type": "image", "page_count": 1, "original_size": 89403, "processed_size": 60066, "compression_strategy": "visually_lossless"}	minio	2026-05-12 15:37:13.562392+00	2026-05-12 15:37:13.562392+00	f	\N	2	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
80	205	03d971cd-0d14-41d5-928d-0f72254dfdbc	领证凭证-1.png	preprocessed/61720d563f6e47cd9c3cf21a5f6044c4.png	95247	image/png	1	\N	\N	\N	t	{"preprocess_type": "image", "page_count": 1, "original_size": 95247, "processed_size": 56924, "compression_strategy": "visually_lossless"}	minio	2026-05-12 15:37:13.562392+00	2026-05-12 15:37:13.562392+00	f	\N	2	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
81	206	26413e14-c28d-492d-b965-c82a88e21c6f	领证凭证-2.png	preprocessed/568769d593374b06bd2f8d41f0bebe04.png	87790	image/png	1	\N	\N	\N	t	{"preprocess_type": "image", "page_count": 1, "original_size": 87790, "processed_size": 36500, "compression_strategy": "visually_lossless"}	minio	2026-05-12 15:37:13.562392+00	2026-05-12 15:37:13.562392+00	f	\N	2	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
82	207	9c1440ba-caa5-413d-8e4c-3519d5c0d47d	买卖合同-1.png	preprocessed/b84e9364faaf4f3cb75f1ade47844bbc.png	279784	image/png	1	\N	\N	\N	t	{"preprocess_type": "image", "page_count": 1, "original_size": 279784, "processed_size": 84961, "compression_strategy": "visually_lossless"}	minio	2026-05-12 15:37:13.562392+00	2026-05-12 15:37:13.562392+00	f	\N	2	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
83	208	e14e85cc-fe4b-4a96-89bd-9c3e565d10a0	买卖合同-2.png	preprocessed/4e0d28a85eb548798a5b577a24046414.png	262406	image/png	1	\N	\N	\N	t	{"preprocess_type": "image", "page_count": 1, "original_size": 262406, "processed_size": 74753, "compression_strategy": "visually_lossless"}	minio	2026-05-12 15:37:13.562392+00	2026-05-12 15:37:13.562392+00	f	\N	2	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
88	209	6903df58-a5e6-46a1-8243-6a03d557402f	审批书.png	preprocessed/2192a52fcb274cc08653f286b0d897d9.png	254126	image/png	1	\N	\N	\N	t	{"preprocess_type": "image", "page_count": 1, "original_size": 254126, "processed_size": 113768, "compression_strategy": "visually_lossless"}	minio	2026-05-12 15:37:39.848514+00	2026-05-12 15:37:39.848514+00	f	\N	2	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
84	210	93a5e4a8-5eaa-4c43-b65f-c12444eebfed	受理凭证-1.png	preprocessed/074ef7a5a9a14cac886a33833e0aacaf.png	304651	image/png	1	\N	\N	\N	t	{"preprocess_type": "image", "page_count": 1, "original_size": 304651, "processed_size": 69345, "compression_strategy": "visually_lossless"}	minio	2026-05-12 15:37:13.562392+00	2026-05-12 15:37:13.562392+00	f	\N	2	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
85	211	444d01ab-e7d2-4c95-b5ff-08afc9ba37c6	受理通知书-1.png	preprocessed/ca0448e1429b425ca0f817fa9311c754.png	170297	image/png	1	\N	\N	\N	t	{"preprocess_type": "image", "page_count": 1, "original_size": 170297, "processed_size": 59072, "compression_strategy": "visually_lossless"}	minio	2026-05-12 15:37:13.562392+00	2026-05-12 15:37:13.562392+00	f	\N	2	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
86	212	d5858462-d606-4808-a1ff-cf0d6dbf5c19	受理通知书-2.png	preprocessed/1f25df61a3ce46f38677cfb9d387a434.png	170297	image/png	1	\N	\N	\N	t	{"preprocess_type": "image", "page_count": 1, "original_size": 170297, "processed_size": 59072, "compression_strategy": "visually_lossless"}	minio	2026-05-12 15:37:13.562392+00	2026-05-12 15:37:13.562392+00	f	\N	2	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
87	213	f76ac387-03ef-4d53-8048-f9f3f61a1121	原权证-1.png	preprocessed/64481b1acfb14fbda19764145de42e6e.png	1488594	image/png	1	\N	\N	\N	t	{"preprocess_type": "image", "page_count": 1, "original_size": 1488594, "processed_size": 211585, "compression_strategy": "visually_lossless"}	minio	2026-05-12 15:37:13.562392+00	2026-05-12 15:37:13.562392+00	f	\N	2	\N	\N	\N	\N	0	0	\N	\N	\N	\N	\N	\N	f	\N	\N	\N
\.


--
-- Data for Name: bdc_archive_type; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_archive_type (id, type_code, type_name, category, parent_code, match_keywords, match_logic, priority, sort_order, is_public, division_id, is_active, created_by, created_at, updated_at, exclude_keywords) FROM stdin;
1	SURVEY_REPORT	测绘报告	测绘类	\N	{"测绘报告": 0}	fuzzy	1	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
2	HOUSE_REGISTRATION	房屋登记表	登记类	\N	{"房屋登记表": 0, "登记表": 1}	fuzzy	2	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
3	PROPERTY_SURVEY	不动产权籍调查材料	权籍类	\N	{"权籍调查": 0, "权籍材料": 1}	fuzzy	3	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
4	COMPLETION_CERT	竣工验收证	验收类	\N	{"竣工验收证": 0}	fuzzy	4	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
5	COMPLETION备案	竣工验收备案表	验收类	\N	{"竣工验收备案": 0, "备案表": 1}	fuzzy	5	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
6	REGISTER_APPLICATION	不动产登记申请书	申请书类	\N	{"登记申请书": 0, "不动产登记申请": 1}	fuzzy	6	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
7	ACCEPTANCE_VOUCHER	受理凭证	凭证类	\N	{"受理凭证": 0}	fuzzy	7	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
8	COLLECT_VOUCHER	领证凭证	凭证类	\N	{"领证凭证": 0}	fuzzy	8	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
9	ACCEPTANCE_NOTICE	受理通知书	通知类	\N	{"受理通知书": 0}	fuzzy	9	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
10	APPROVAL_DOC	审批书	审批类	\N	{"审批书": 0}	fuzzy	10	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
11	MORTGAGE_CERT	他项权证	权证类	\N	{"他项权证": 0}	fuzzy	11	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
12	AUDIT Opinion	审核意见表	审核类	\N	{"审核意见表": 0, "审核意见": 1}	fuzzy	12	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
13	ORIGINAL_CERT	原权证	权证类	\N	{"原权证": 0}	fuzzy	13	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
15	CURRENT_CERT	现权证	权证类	\N	{"现权证": 0}	fuzzy	15	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
16	CO_OWNERSHIP_AGREEMENT	共有房屋持证协议	协议类	\N	{"共有房屋持证协议": 0, "持证协议": 1}	fuzzy	16	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
17	SURVEY_RESULT	测绘成果	测绘类	\N	{"测绘成果": 0}	fuzzy	17	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
18	TRANSFER_CONTRACT	出让合同	合同类	\N	{"出让合同": 0}	fuzzy	18	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
19	CADASTRAL_SURVEY	地籍调查表	权籍类	\N	{"地籍调查表": 0}	fuzzy	19	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
20	PROPERTY_CERT	不动产权证书	权证类	\N	{"不动产权证书": 0, "产权证": 1}	fuzzy	20	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
21	CADASTRAL_MEASURE	地籍测量成果	测量类	\N	{"地籍测量成果": 0, "测量成果": 1}	fuzzy	21	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
22	CADASTRAL_INVESTIGATION	权籍调查	权籍类	\N	{"权籍调查": 0}	fuzzy	22	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
23	MANAGEMENT_AUTH	管理授权书	授权类	\N	{"管理授权书": 0, "授权书": 1}	fuzzy	23	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	\N
14	SALES_CONTRACT	买卖合同	合同类	\N	{"买卖合同": 0, "销售合同": 1}	fuzzy	14	0	t	\N	f	\N	2026-05-07 02:26:38.066448+00	2026-05-22 15:10:17.917335+00	{"变更": 0, "补充": 1, "解除": 2}
24	djsqs	登记申请书	\N	\N	\N	any	0	10	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
25	xfwqz	现权证	\N	\N	\N	any	0	20	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
26	yfwqz	原权证	\N	\N	\N	any	0	30	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
27	mmht	买卖合同	\N	\N	\N	any	0	40	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
28	sltz	受理通知	\N	\N	\N	any	0	50	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
29	slpz	受理凭证	\N	\N	\N	any	0	60	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
30	lzpz	领证凭证	\N	\N	\N	any	0	70	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
31	txqz	他项权证	\N	\N	\N	any	0	80	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
32	crht	出让合同	\N	\N	\N	any	0	90	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
33	djdcb	地籍调查表	\N	\N	\N	any	0	100	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
34	fwdjb	房屋登记表	\N	\N	\N	any	0	110	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
35	qz	权证	\N	\N	\N	any	0	120	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
36	qs	契税	\N	\N	\N	any	0	130	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
37	sps	审批书	\N	\N	\N	any	0	140	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
38	shyj	审核意见	\N	\N	\N	any	0	150	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
39	tddjsqs	土地登记申请书	\N	\N	\N	any	0	160	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
40	tdspb	土地审批表	\N	\N	\N	any	0	170	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
41	xtdz	现土地证	\N	\N	\N	any	0	180	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
42	ytdz	原土地证	\N	\N	\N	any	0	190	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
43	chbg	测绘报告	\N	\N	\N	any	0	200	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
44	chcg	测绘成果	\N	\N	\N	any	0	210	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
45	fesm	份额说明	\N	\N	\N	any	0	220	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
46	gyfwczxy	共有房屋持证协议	\N	\N	\N	any	0	230	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
47	jgysbab	竣工验收备案表	\N	\N	\N	any	0	240	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
48	jgysz	竣工验收证	\N	\N	\N	any	0	250	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
49	mfsfzm	买房身份证明	\N	\N	\N	any	0	260	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
50	qjdc	权籍调查	\N	\N	\N	any	0	270	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
51	fjjsb	房价计算表	\N	\N	\N	any	0	280	t	\N	t	\N	2026-05-22 15:10:17.917335+00	2026-05-22 15:10:17.917335+00	\N
\.


--
-- Data for Name: bdc_audit_log; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_audit_log (id, user_id, division_id, operation, resource_type, resource_id, request_url, request_method, request_params, response_status, error_message, ip_address, user_agent, duration_ms, created_at) FROM stdin;
\.


--
-- Data for Name: bdc_business_field; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_business_field (id, field_code, field_name, field_type, field_category, description, validation_rule, example_value, is_enum, enum_values, enum_description, is_public, division_id, is_active, sort_order, created_by, created_at, updated_at) FROM stdin;
26	test_field	测试字段	text	\N	\N	\N	\N	f	null	\N	t	\N	f	0	1	2026-05-07 15:35:32.600213+00	2026-05-07 15:35:32.600222+00
3	certificate_no	不动产权证号	text	权证及业务	不动产权证号	\N	\N	f	\N	\N	t	\N	t	3	\N	2026-05-07 02:05:53.973148+00	2026-05-07 02:05:53.973148+00
6	owner_name	房屋所有权人	text	房屋	房屋所有权人姓名	\N	\N	f	\N	\N	t	\N	t	6	\N	2026-05-07 02:06:07.801259+00	2026-05-07 02:06:07.801259+00
7	registration_date	登记时间	datetime	权证及业务	登记时间	\N	\N	f	\N	\N	t	\N	t	7	\N	2026-05-07 02:06:07.801259+00	2026-05-07 02:06:07.801259+00
8	registrar	登簿人	text	权证及业务	登簿人	\N	\N	f	\N	\N	t	\N	t	8	\N	2026-05-07 02:06:07.801259+00	2026-05-07 02:06:07.801259+00
9	location	坐落	text	房屋	房屋坐落地址	\N	\N	f	\N	\N	t	\N	t	9	\N	2026-05-07 02:06:07.801259+00	2026-05-07 02:06:07.801259+00
11	document_no	证件号	text	权利人	证件号码	\N	\N	f	\N	\N	t	\N	t	11	\N	2026-05-07 02:06:08.733141+00	2026-05-07 02:06:08.733141+00
16	land_use_term	宗地使用期限	text	土地	宗地使用期限	\N	\N	f	\N	\N	t	\N	t	17	\N	2026-05-07 02:06:42.116702+00	2026-05-07 02:06:42.116702+00
18	land_right_type	宗地权利类型	text	土地	宗地权利类型	\N	\N	f	\N	\N	t	\N	t	19	\N	2026-05-07 02:06:57.74176+00	2026-05-07 02:06:57.74176+00
19	land_use	宗地用途	text	土地	宗地用途	\N	\N	f	\N	\N	t	\N	t	20	\N	2026-05-07 02:06:57.74176+00	2026-05-07 02:06:57.74176+00
20	issuing_right_holder	发证权利人	text	权利人	发证权利人	\N	\N	f	\N	\N	t	\N	t	21	\N	2026-05-07 02:06:57.74176+00	2026-05-07 02:06:57.74176+00
21	issuing_purpose	发证用途	text	权证及业务	发证用途	\N	\N	f	\N	\N	t	\N	t	22	\N	2026-05-07 02:06:57.74176+00	2026-05-07 02:06:57.74176+00
22	issuing_area	发证面积	number	权证及业务	发证面积	\N	\N	f	\N	\N	t	\N	t	23	\N	2026-05-07 02:07:09.572838+00	2026-05-07 02:07:09.572838+00
23	certificate_number	证号	text	权证及业务	证号	\N	\N	f	\N	\N	t	\N	t	24	\N	2026-05-07 02:07:09.572838+00	2026-05-07 02:07:09.572838+00
24	issuing_date	发证时间	date	权证及业务	发证时间	\N	\N	f	\N	\N	t	\N	t	25	\N	2026-05-07 02:07:09.572838+00	2026-05-07 02:07:09.572838+00
5	current_certificate_no	现不动产权证号	text	权证及业务	不动产权证号	\N	\N	f	\N	\N	t	\N	t	50	\N	2026-05-07 02:05:53.973148+00	2026-05-07 02:05:53.973148+00
1	building_area	建筑面积	text	房屋	房屋建筑面积	\N	\N	f	\N	\N	t	\N	t	1	\N	2026-05-07 02:05:42.998556+00	2026-05-07 02:05:42.998556+00
4	original_certificate_no	原不动产权证号	text	权证及业务	不动产权证号	\N	\N	f	\N	\N	t	\N	t	4	\N	2026-05-07 02:05:53.973148+00	2026-05-07 02:05:53.973148+00
10	document_type	证件种类	text	权利人	证件种类	\N	\N	t	null	身份证/户口簿/护照/军官证	t	\N	t	10	\N	2026-05-07 02:06:08.733141+00	2026-05-07 02:06:08.733141+00
12	co_ownership	房屋共有情况	text	房屋	房屋共有情况	\N	\N	t	null	独立所有/共同所有/按份所有	t	\N	t	12	\N	2026-05-07 02:06:23.091142+00	2026-05-07 02:06:23.091142+00
2	completion_date	竣工日期	date	房屋	建成年份或竣工日期	\N	2024-01-01	f	\N	\N	t	\N	t	2	\N	2026-05-07 02:05:53.973148+00	2026-05-07 02:05:53.973148+00
13	building_structure	房屋结构	text	房屋	房屋结构	\N	\N	t	null	钢筋混凝土/砖混/钢结构/木结构	t	\N	t	14	\N	2026-05-07 02:06:41.07294+00	2026-05-07 02:06:41.07294+00
14	total_floors	总层数	text	房屋	房屋总层数	\N	\N	f	\N	\N	t	\N	t	15	\N	2026-05-07 02:06:42.116702+00	2026-05-07 02:06:42.116702+00
17	land_right_nature	宗地权利性质	text	土地	宗地权利性质	\N	\N	t	null	出让/划拨/租赁/入股	t	\N	t	18	\N	2026-05-07 02:06:56.754361+00	2026-05-07 02:06:56.754361+00
15	floor_level	所在层	text	权证及业务	所在层数	\N	\N	f	\N	\N	t	\N	t	16	\N	2026-05-07 02:06:42.116702+00	2026-05-07 02:06:42.116702+00
25	co_ownership_type	共有情况	text	权证及业务	共有情况	\N	\N	t	null	单独所有/共同共有/按份共有	t	\N	t	26	\N	2026-05-07 02:07:10.361479+00	2026-05-07 02:07:10.361479+00
\.


--
-- Data for Name: bdc_business_source; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_business_source (id, batch_id, business_id, business_type, datasource, dyid, maintype_id, maintype_name, subtype_id, subtype_name, is_archive_gen, division_id, source_data, created_at, updated_at, is_deleted, deleted_at, batch_no, bizno, main_type_name, is_finish, legacy_source_id) FROM stdin;
1	1	BIZ2024001001	MAINTENANCE	1100	DY2024001001	MT001	维修合同	ST001	家用维修	t	2	{"source": "oracle"}	2026-05-06 16:45:44.988479+00	2026-05-06 16:45:44.988479+00	f	\N	\N	\N	\N	f	\N
2	1	BIZ2024001002	MAINTENANCE	1100	DY2024001002	MT001	维修合同	ST001	商用维修	t	2	{"source": "oracle"}	2026-05-06 16:45:55.955127+00	2026-05-06 16:45:55.955127+00	f	\N	\N	\N	\N	f	\N
3	1	BIZ2024001003	MAINTENANCE	1100	DY2024001003	MT001	维修合同	ST002	防水维修	t	2	{"source": "oracle"}	2026-05-06 16:45:55.955127+00	2026-05-06 16:45:55.955127+00	f	\N	\N	\N	\N	f	\N
4	2	BIZ2024002001	SALES	1100	DY2024002001	MT002	买卖合同	ST003	二手房交易	t	2	{"source": "oracle"}	2026-05-06 16:45:55.955127+00	2026-05-06 16:45:55.955127+00	f	\N	\N	\N	\N	f	\N
5	2	BIZ2024002002	SALES	1100	DY2024002002	MT002	买卖合同	ST003	新房交易	t	2	{"source": "oracle"}	2026-05-06 16:45:55.955127+00	2026-05-06 16:45:55.955127+00	f	\N	\N	\N	\N	f	\N
6	2	BIZ2024002003	SALES	2020	DY2024002003	MT002	买卖合同	ST004	商业地产	t	2	{"source": "oracle"}	2026-05-06 16:45:55.955127+00	2026-05-06 16:45:55.955127+00	f	\N	\N	\N	\N	f	\N
7	2	BIZ2024002004	SALES	1910	DY2024002004	MT002	买卖合同	ST005	宅基地	t	2	{"source": "http"}	2026-05-06 16:45:55.955127+00	2026-05-06 16:45:55.955127+00	f	\N	\N	\N	\N	f	\N
8	3	BIZ2024003001	ID_CARD	2020	DY2024003001	MT003	身份证	ST006	居民身份证	t	3	{"source": "oracle"}	2026-05-06 16:45:55.955127+00	2026-05-06 16:45:55.955127+00	f	\N	\N	\N	\N	f	\N
9	3	BIZ2024003002	ID_CARD	2020	DY2024003002	MT003	身份证	ST006	居民身份证	t	3	{"source": "oracle"}	2026-05-06 16:45:55.955127+00	2026-05-06 16:45:55.955127+00	f	\N	\N	\N	\N	f	\N
10	150	BIZ001	登记类	1910	DY001	\N	合同类	\N	买卖合同	f	2	{"test_db": "bdc_test", "table": "test_biz_main"}	2026-05-11 15:54:46.315758+00	2026-05-11 15:54:46.315758+00	f	\N	\N	\N	\N	f	\N
11	150	BIZ002	登记类	1910	DY002	\N	合同类	\N	买卖合同	f	2	{"test_db": "bdc_test", "table": "test_biz_main"}	2026-05-11 15:54:46.315758+00	2026-05-11 15:54:46.315758+00	f	\N	\N	\N	\N	f	\N
12	150	BIZ003	登记类	1910	DY003	\N	权证类	\N	房屋登记表	f	2	{"test_db": "bdc_test", "table": "test_biz_main"}	2026-05-11 15:54:46.315758+00	2026-05-11 15:54:46.315758+00	f	\N	\N	\N	\N	f	\N
13	150	BIZ004	登记类	1910	DY004	\N	申请类	\N	不动产登记申请书	f	2	{"test_db": "bdc_test", "table": "test_biz_main"}	2026-05-11 15:54:46.315758+00	2026-05-11 15:54:46.315758+00	f	\N	\N	\N	\N	f	\N
14	150	BIZ005	登记类	1910	DY005	\N	申请类	\N	不动产登记申请书	f	2	{"test_db": "bdc_test", "table": "test_biz_main"}	2026-05-11 15:54:46.315758+00	2026-05-11 15:54:46.315758+00	f	\N	\N	\N	\N	f	\N
15	150	BIZ006	登记类	1910	DY006	\N	凭证类	\N	领证凭证	f	2	{"test_db": "bdc_test", "table": "test_biz_main"}	2026-05-11 15:54:46.315758+00	2026-05-11 15:54:46.315758+00	f	\N	\N	\N	\N	f	\N
16	150	BIZ007	登记类	1910	DY007	\N	审批类	\N	审批书	f	2	{"test_db": "bdc_test", "table": "test_biz_main"}	2026-05-11 15:54:46.315758+00	2026-05-11 15:54:46.315758+00	f	\N	\N	\N	\N	f	\N
17	150	BIZ008	登记类	1910	DY008	\N	通知书类	\N	受理通知书	f	2	{"test_db": "bdc_test", "table": "test_biz_main"}	2026-05-11 15:54:46.315758+00	2026-05-11 15:54:46.315758+00	f	\N	\N	\N	\N	f	\N
\.


--
-- Data for Name: bdc_data_source; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_data_source (id, name, division_id, is_public, db_type, host, port, database_name, username, password_enc, connection_url, schema_name, is_active, last_test_at, last_test_status, created_by, created_at, updated_at, fetch_url, fetch_headers, fetch_cookies, fetch_timeout, fetch_retry_count, fetch_retry_delay) FROM stdin;
1	海淀Oracle主库	2	t	oracle	192.168.1.101	1521	HDGIS	gis_read	encrypted_pass	\N	\N	t	\N	\N	1	2026-05-07 00:50:25.771887+00	2026-05-07 00:50:25.771887+00	\N	\N	\N	30	3	2
2	朝阳Oracle备库	3	t	oracle	192.168.1.102	1521	CYGIS	gis_read	encrypted_pass	\N	\N	t	\N	\N	1	2026-05-07 00:50:40.875391+00	2026-05-07 00:50:40.875391+00	\N	\N	\N	30	3	2
3	北京Oracle1100	1	t	oracle	192.168.1.110	1521	BZ1100	system	encrypted_pass	\N	\N	t	\N	\N	1	2026-05-07 00:50:40.875391+00	2026-05-07 00:50:40.875391+00	\N	\N	\N	30	3	2
4	FTP档案服务器	2	t	mysql	192.168.1.200	3306	archive_ftp	ftp_user	encrypted_pass	\N	\N	t	\N	\N	1	2026-05-07 00:50:40.875391+00	2026-05-07 00:50:40.875391+00	\N	\N	\N	30	3	2
5	本地postgresql库	\N	t	postgresql	localhost	5432	bdc_aiop	postgres	postgres	\N	public	t	2026-05-22 08:01:04.513842+00	SUCCESS	1	2026-05-10 12:18:53.381788+00	2026-05-10 12:18:53.381795+00	\N	null	\N	30	3	2
\.


--
-- Data for Name: bdc_data_source_sql; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_data_source_sql (id, data_source_id, source_type, archive_type, sql_template, params_schema, result_schema, description, is_active, created_at, updated_at, division_id) FROM stdin;
1	1	1100	SALES_CONTRACT	SELECT * FROM v_sales_contract WHERE biz_year = :year	{"year": "integer"}	\N	买卖合同数据查询	t	2026-05-07 00:50:50.909971+00	2026-05-07 00:50:50.909971+00	0
2	1	1100	MAINTENANCE_CONTRACT	SELECT * FROM v_maintenance WHERE district_id = :district	{"district": "string"}	\N	维修合同数据查询	t	2026-05-07 00:50:50.909971+00	2026-05-07 00:50:50.909971+00	0
3	2	2020	ID_CARD	SELECT * FROM id_images WHERE status = :status	{"status": "string"}	\N	身份证数据查询	t	2026-05-07 00:50:50.909971+00	2026-05-07 00:50:50.909971+00	0
4	3	1100	MORTGAGE_CONTRACT	SELECT * FROM v_mortgage WHERE create_date > :start_date	{"start_date": "date"}	\N	抵押合同数据查询	t	2026-05-07 00:50:50.909971+00	2026-05-07 00:50:50.909971+00	0
\.


--
-- Data for Name: bdc_division; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_division (id, division_code, division_name, parent_id, level, is_active, sort_order, created_at, updated_at, is_deleted, deleted_at) FROM stdin;
1	BJ	北京市	\N	1	t	1	2026-04-24 14:06:57.274795+00	2026-04-24 14:06:57.274795+00	f	\N
2	HD	海淀区	1	2	t	1	2026-04-24 14:06:57.274795+00	2026-04-24 14:06:57.274795+00	f	\N
3	CY	朝阳区	1	2	t	2	2026-04-24 14:06:57.274795+00	2026-04-24 14:06:57.274795+00	f	\N
4	SJ	石景山区	1	2	t	3	2026-04-24 14:06:57.274795+00	2026-04-24 14:06:57.274795+00	f	\N
5	FT	通州区	1	2	t	4	2026-04-24 14:06:57.274795+00	2026-04-24 14:06:57.274795+00	f	\N
6	CP	昌平区	1	2	t	5	2026-04-24 14:06:57.274795+00	2026-04-24 14:06:57.274795+00	f	\N
\.


--
-- Data for Name: bdc_field_conflict; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_field_conflict (id, business_id, division_id, field_name, conflict_values, selected_value, selected_source, select_reason, manual_override, override_user_id, audit_log, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: bdc_interface_config; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_interface_config (id, interface_code, interface_name, interface_type, endpoint_url, request_method, request_headers, auth_type, auth_config, timeout_seconds, retry_count, is_active, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: bdc_menu; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_menu (id, name, code, path, component, icon, order_num, menu_type, parent_id, is_visible, is_cache, is_affix, description, created_at, updated_at, is_deleted, deleted_at) FROM stdin;
1	数据治理	data-governance	/data-governance	\N	\N	1	directory	\N	t	f	f	\N	2026-04-24 16:09:35.892013+00	2026-04-24 16:09:35.892013+00	f	\N
2	系统管理	system	/system	\N	\N	2	directory	\N	t	f	f	\N	2026-04-24 16:09:35.892013+00	2026-04-24 16:09:35.892013+00	f	\N
9	统计分析	statistics	/data-governance/statistics	/systems/data_governance/statistics/pages/DashboardPage	\N	7	menu	1	t	f	f	\N	2026-04-24 16:10:01.434101+00	2026-04-24 16:10:01.434101+00	f	\N
4	数据源管理	datasource	/data-governance/data-source	/systems/data_governance/datasource/pages/DataSourcePage	\N	2	menu	1	t	f	f	\N	2026-04-24 16:10:01.434101+00	2026-04-24 16:10:01.434101+00	f	\N
5	档案批次	archive-batch	/data-governance/archive-batch	/systems/data_governance/archive/pages/BatchListPage	\N	3	menu	1	t	f	f	\N	2026-04-24 16:10:01.434101+00	2026-04-24 16:10:01.434101+00	f	\N
8	OCR任务	ocr-task	/data-governance/ocr/tasks	/systems/data_governance/ocr/pages/TaskListPage	\N	6	menu	1	t	f	f	\N	2026-04-24 16:10:01.434101+00	2026-04-24 16:10:01.434101+00	f	\N
10	用户管理	user	/admin/users	/pages/SystemUserPage	\N	1	menu	2	t	f	f	\N	2026-04-24 16:10:01.434101+00	2026-04-24 16:10:01.434101+00	f	\N
11	用户组管理	user-group	/admin/user-group	/pages/SystemUserGroupPage	\N	2	menu	2	t	f	f	\N	2026-04-24 16:10:01.434101+00	2026-04-24 16:10:01.434101+00	f	\N
12	角色管理	role	/admin/roles	/pages/SystemRolePage	\N	3	menu	2	t	f	f	\N	2026-04-24 16:10:01.434101+00	2026-04-24 16:10:01.434101+00	f	\N
13	权限管理	permission	/admin/permissions	/pages/SystemPermissionPage	\N	4	menu	2	t	f	f	\N	2026-04-24 16:10:01.434101+00	2026-04-24 16:10:01.434101+00	f	\N
14	菜单管理	menu	/admin/menus	/pages/SystemMenuPage	\N	5	menu	2	t	f	f	\N	2026-04-24 16:10:01.434101+00	2026-04-24 16:10:01.434101+00	f	\N
15	区县管理	division	/admin/divisions	/pages/SystemDivisionPage	\N	6	menu	2	t	f	f	\N	2026-04-24 16:10:01.434101+00	2026-04-24 16:10:01.434101+00	f	\N
6	档案管理	archive	/data-governance/archive	/systems/data_governance/archive/pages/ArchiveListPage	\N	4	menu	1	t	f	f	\N	2026-04-24 16:10:01.434101+00	2026-04-24 16:10:01.434101+00	f	\N
3	模版工作台	template-workbench	/data-governance/template-validation	/systems/data_governance/template/pages/TemplateValidationPage	\N	1	menu	1	t	f	f	\N	2026-04-24 16:10:01.434101+00	2026-04-24 16:10:01.434101+00	f	\N
7	OCR模板	ocr-template	/data-governance/template	/systems/data_governance/template/pages/TemplateListPage	\N	5	menu	1	t	f	f	\N	2026-04-24 16:10:01.434101+00	2026-04-24 16:10:01.434101+00	f	\N
16	业务字段	business-field	/data-governance/business-field	/systems/data_governance/field/pages/BusinessFieldListPage	\N	8	menu	1	t	f	f	\N	2026-05-07 02:15:57.039967+00	2026-05-07 02:15:57.039967+00	f	\N
17	档案类型	archive-type	/data-governance/archive-type	/systems/data_governance/archive-type/pages/ArchiveTypeListPage	\N	9	menu	1	t	f	f	\N	2026-05-07 02:16:26.088094+00	2026-05-07 02:16:26.088094+00	f	\N
18	审阅工作台	ocr-review-workbench	/data-governance/ocr/review-workbench	/systems/data_governance/ocr/pages/ReviewWorkbenchPage	FileText	7	menu	1	t	f	f	OCR识别结果审阅工作台	2026-05-09 03:02:34.972685+00	2026-05-09 03:02:34.972685+00	f	\N
\.


--
-- Data for Name: bdc_ocr_model; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_ocr_model (id, model_name, provider, endpoint_url, request_headers, auth_type, auth_config, timeout_seconds, is_active, created_at, updated_at, division_id) FROM stdin;
4	paddleocr-vl1.5	paddleocr	http://localhost:8860/ocr	{"Content-Type": "application/json"}	\N	\N	90	t	2026-04-24 15:37:06.868047+00	2026-04-24 15:37:06.868047+00	0
5	ceyuan-ocr-v1.0	ceyuan	http://ceyuan-ocr.internal/api/v1/recognize	{"Content-Type": "application/json"}	\N	\N	180	t	2026-04-24 15:37:06.868047+00	2026-04-24 15:37:06.868047+00	0
3	glm-ocr:latest	custom	http://localhost:8003/v1/ocr	{"Content-Type": "application/json"}	\N	\N	120	t	2026-04-24 15:37:06.868047+00	2026-05-09 16:57:38.960377+00	0
6	qwen2.5vl:7b	ollama	http://host.docker.internal:11434	{}	none	\N	120	t	2026-05-12 14:26:12.822576+00	2026-05-12 14:26:12.822576+00	0
\.


--
-- Data for Name: bdc_ocr_result; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_ocr_result (id, subtask_id, business_id, business_type, division_id, archive_id, archive_type, archive_code, archive_file_uuids, template_version_id, ocr_result_json, parse_status, parse_error, audit_status, audit_type, audit_rule, audited_by, audited_at, audit_comment, is_synced, synced_at, sync_fail_reason, created_at, updated_at, ocr_template_id, bizid, dyid, img_type, imgno, datasource, img_urls, img_urls_n, batch_no, is_processed, img_ids, img_uuids, img_batch) FROM stdin;
1	1	BUS2024001001	MAINTENANCE	2	1	MAINTENANCE_CONTRACT	ARCH2024001001	["file-uuid-001", "file-uuid-002"]	1	{"raw_text": "合同编号: BDC20240300001", "contract_no": "BDC20240300001"}	completed	\N	APPROVED	auto	\N	\N	\N	\N	f	\N	\N	2026-04-24 14:08:21.637709+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
2	1	BUS2024001001	MAINTENANCE	2	1	MAINTENANCE_CONTRACT	ARCH2024001001	["file-uuid-001", "file-uuid-002"]	1	{"raw_text": "签订日期: 2024-03-15", "contract_date": "2024-03-15"}	completed	\N	APPROVED	auto	\N	\N	\N	\N	f	\N	\N	2026-04-24 14:08:21.637709+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
3	4	ID20240001	ID_CARD	3	5	ID_CARD	ID20240001	["file-uuid-004"]	2	{"name": "张三", "raw_text": "姓名: 张三"}	completed	\N	APPROVED	auto	\N	\N	\N	\N	f	\N	\N	2026-04-24 14:08:21.637709+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
4	22	BIZ-1778250950102	VALIDATION	0	136	UNKNOWN	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "房屋所有权人", "field_value": "X京房权证海字第076442号"}, {"confidence": null, "field_name": "共有情况", "field_value": "按份共有"}, {"confidence": null, "field_name": "房屋坐落", "field_value": "海淀区清琴麓苑168号楼-1至3层101"}, {"confidence": null, "field_name": "登记时间", "field_value": "2009-03-30"}, {"confidence": null, "field_name": "坐落", "field_value": "海淀区清琴麓苑168号楼-1至3层101"}, {"confidence": null, "field_name": "房屋共有情况", "field_value": "按份共有"}, {"confidence": null, "field_name": "规划用途", "field_value": "住宅"}], "raw_json": {"坐落": "海淀区清琴麓苑168号楼-1至3层101", "共有情况": "按份共有", "土地状况": {"地号": "", "土地使用年限": "", "土地使用权取得方式": ""}, "房屋坐落": "海淀区清琴麓苑168号楼-1至3层101", "房屋状况": {"其他": "", "总层数": "3(-1)", "建筑面积(m²)": "360.50", "套内建筑面积(m²)": "343.64"}, "登记时间": "2009-03-30", "规划用途": "住宅", "房屋共有情况": "按份共有", "房屋所有权人": "X京房权证海字第076442号"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-08 14:37:18.275145+00	2026-05-08 14:37:18.275151+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
5	21	BIZ-1778250740229	VALIDATION	0	136	UNKNOWN	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "房屋所有权人", "field_value": "X京房权证海字第076442号"}, {"confidence": null, "field_name": "共有情况", "field_value": "按份共有"}, {"confidence": null, "field_name": "房屋坐落", "field_value": "海淀区清琴麓苑168号楼-1至3层101"}, {"confidence": null, "field_name": "登记时间", "field_value": "2009-03-30"}, {"confidence": null, "field_name": "坐落", "field_value": "海淀区清琴麓苑168号楼-1至3层101"}, {"confidence": null, "field_name": "房屋共有情况", "field_value": "按份共有"}, {"confidence": null, "field_name": "规划用途", "field_value": "住宅"}], "raw_json": {"坐落": "海淀区清琴麓苑168号楼-1至3层101", "共有情况": "按份共有", "土地状况": {"地号": "", "土地使用年限": "", "土地使用权取得方式": ""}, "房屋坐落": "海淀区清琴麓苑168号楼-1至3层101", "房屋状况": {"其他": "", "总层数": "3(-1)", "建筑面积(m²)": "360.50", "套内建筑面积(m²)": "343.64"}, "登记时间": "2009-03-30", "规划用途": "住宅", "房屋共有情况": "按份共有", "房屋所有权人": "X京房权证海字第076442号"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-08 14:37:18.273047+00	2026-05-08 14:37:18.273055+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
6	23	BIZ-1778251498627	VALIDATION	0	136	UNKNOWN	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "房屋所有权人", "field_value": "X京房权证海字第076442号"}, {"confidence": null, "field_name": "共有情况", "field_value": "按份共有"}, {"confidence": null, "field_name": "房屋坐落", "field_value": "海淀区清琴麓苑168号楼-1至3层101"}, {"confidence": null, "field_name": "登记时间", "field_value": "2009-03-30"}, {"confidence": null, "field_name": "坐落", "field_value": "海淀区清琴麓苑168号楼-1至3层101"}, {"confidence": null, "field_name": "房屋共有情况", "field_value": "按份共有"}, {"confidence": null, "field_name": "规划用途", "field_value": "住宅"}], "raw_json": {"坐落": "海淀区清琴麓苑168号楼-1至3层101", "共有情况": "按份共有", "土地状况": {"地号": "", "土地使用年限": "", "土地使用权取得方式": ""}, "房屋坐落": "海淀区清琴麓苑168号楼-1至3层101", "房屋状况": {"其他": "", "总层数": "3(-1)", "建筑面积(m²)": "360.50", "套内建筑面积(m²)": "343.64"}, "登记时间": "2009-03-30", "规划用途": "住宅", "房屋共有情况": "按份共有", "房屋所有权人": "X京房权证海字第076442号"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-08 14:45:10.077975+00	2026-05-08 14:45:10.077988+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
7	24	BIZ-1778251706563	VALIDATION	0	136	UNKNOWN	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "房屋所有权人", "field_value": "X京房权证海字第076442号"}, {"confidence": null, "field_name": "共有情况", "field_value": "按份共有"}, {"confidence": null, "field_name": "房屋坐落", "field_value": "海淀区清琴麓苑168号楼-1至3层101"}, {"confidence": null, "field_name": "登记时间", "field_value": "2009-03-30"}, {"confidence": null, "field_name": "坐落", "field_value": "海淀区清琴麓苑168号楼-1至3层101"}, {"confidence": null, "field_name": "房屋共有情况", "field_value": "按份共有"}, {"confidence": null, "field_name": "规划用途", "field_value": "住宅"}], "raw_json": {"坐落": "海淀区清琴麓苑168号楼-1至3层101", "共有情况": "按份共有", "土地状况": {"地号": "", "土地使用年限": "", "土地使用权取得方式": ""}, "房屋坐落": "海淀区清琴麓苑168号楼-1至3层101", "房屋状况": {"其他": "", "总层数": "3(-1)", "建筑面积(m²)": "360.50", "套内建筑面积(m²)": "343.64"}, "登记时间": "2009-03-30", "规划用途": "住宅", "房屋共有情况": "按份共有", "房屋所有权人": "X京房权证海字第076442号"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-08 14:48:30.18186+00	2026-05-08 14:48:30.181867+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
8	25	BIZ-1778251726232	VALIDATION	0	136	UNKNOWN	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "房屋所有权人", "field_value": "X京房权证海字第076442号"}, {"confidence": null, "field_name": "共有情况", "field_value": "按份共有"}, {"confidence": null, "field_name": "房屋坐落", "field_value": "海淀区清琴麓苑168号楼-1至3层101"}, {"confidence": null, "field_name": "登记时间", "field_value": "2009-03-30"}, {"confidence": null, "field_name": "坐落", "field_value": "海淀区清琴麓苑168号楼-1至3层101"}, {"confidence": null, "field_name": "房屋共有情况", "field_value": "按份共有"}, {"confidence": null, "field_name": "规划用途", "field_value": "住宅"}], "raw_json": {"坐落": "海淀区清琴麓苑168号楼-1至3层101", "共有情况": "按份共有", "土地状况": {"地号": "", "土地使用年限": "", "土地使用权取得方式": ""}, "房屋坐落": "海淀区清琴麓苑168号楼-1至3层101", "房屋状况": {"其他": "", "总层数": "3(-1)", "建筑面积(m²)": "360.50", "套内建筑面积(m²)": "343.64"}, "登记时间": "2009-03-30", "规划用途": "住宅", "房屋共有情况": "按份共有", "房屋所有权人": "X京房权证海字第076442号"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-08 14:48:49.66496+00	2026-05-08 14:48:49.664967+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
9	26	BIZ-1778251804125	VALIDATION	0	136	UNKNOWN	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "房屋所有权人", "field_value": "X京房权证海字第076442号"}, {"confidence": null, "field_name": "共有情况", "field_value": "按份共有"}, {"confidence": null, "field_name": "房屋坐落", "field_value": "海淀区清琴麓苑168号楼-1至3层101"}, {"confidence": null, "field_name": "登记时间", "field_value": "2009-03-30"}, {"confidence": null, "field_name": "坐落", "field_value": "海淀区清琴麓苑168号楼-1至3层101"}, {"confidence": null, "field_name": "房屋共有情况", "field_value": "按份共有"}, {"confidence": null, "field_name": "规划用途", "field_value": "住宅"}], "raw_json": {"坐落": "海淀区清琴麓苑168号楼-1至3层101", "共有情况": "按份共有", "土地状况": {"地号": "", "土地使用年限": "", "土地使用权取得方式": ""}, "房屋坐落": "海淀区清琴麓苑168号楼-1至3层101", "房屋状况": {"其他": "", "总层数": "3(-1)", "建筑面积(m²)": "360.50", "套内建筑面积(m²)": "343.64"}, "登记时间": "2009-03-30", "规划用途": "住宅", "房屋共有情况": "按份共有", "房屋所有权人": "X京房权证海字第076442号"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-08 14:50:07.866779+00	2026-05-08 14:50:07.866787+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
10	27	BIZ-1778258755470	VALIDATION	0	136	UNKNOWN	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "房屋所有权人", "field_value": "X京房权证海字第076442号"}, {"confidence": null, "field_name": "共有情况", "field_value": "按份共有"}, {"confidence": null, "field_name": "房屋坐落", "field_value": "海淀区清琴麓苑168号楼-1至3层101"}, {"confidence": null, "field_name": "登记时间", "field_value": "2009-03-30"}, {"confidence": null, "field_name": "坐落", "field_value": "海淀区清琴麓苑168号楼-1至3层101"}, {"confidence": null, "field_name": "房屋共有情况", "field_value": "按份共有"}, {"confidence": null, "field_name": "规划用途", "field_value": "住宅"}], "raw_json": {"坐落": "海淀区清琴麓苑168号楼-1至3层101", "共有情况": "按份共有", "土地状况": {"地号": "", "土地使用年限": "", "土地使用权取得方式": ""}, "房屋坐落": "海淀区清琴麓苑168号楼-1至3层101", "房屋状况": {"其他": "", "总层数": "3(-1)", "建筑面积(m²)": "360.50", "套内建筑面积(m²)": "343.64"}, "登记时间": "2009-03-30", "规划用途": "住宅", "房屋共有情况": "按份共有", "房屋所有权人": "X京房权证海字第076442号"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-08 16:46:06.423612+00	2026-05-08 16:46:06.423627+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
11	1	BIZ-REVIEW-001	SALES	2	4	SALES_CONTRACT	AR-SALES-0001	{}	\N	{"坐落": {"bbox": [100, 120, 300, 180], "name": "座落", "page": 1, "value": "海淀区测试路1号"}, "房屋信息": [{"楼幢号": {"bbox": [90, 430, 150, 470], "name": "楼号或幢号", "page": 1, "value": "3-1"}, "建筑面积": {"bbox": [360, 430, 430, 470], "name": "建筑面积(m2)", "page": 1, "value": "89.6"}}], "房屋所有权人": {"bbox": [120, 200, 260, 240], "name": "所有权人", "page": 1, "value": "张三"}}	completed	\N	pending	manual	\N	\N	\N	\N	f	\N	\N	2026-05-09 03:02:34.972685+00	2026-05-09 03:02:34.972685+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
17	42	BIZ-1778405239319	VALIDATION	0	186	UNKNOWN	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "房屋所有权人", "field_value": "X京房权证海字第076442号"}, {"confidence": null, "field_name": "共有情况", "field_value": "按份共有"}, {"confidence": null, "field_name": "房屋坐落", "field_value": "海淀区清琴麓苑168号楼-1至3层101"}, {"confidence": null, "field_name": "登记时间", "field_value": "2009-03-30"}, {"confidence": null, "field_name": "房屋性质", "field_value": ""}, {"confidence": null, "field_name": "规划用途", "field_value": "住宅"}], "raw_json": {"共有情况": "按份共有", "土地状况": {"地号": "", "土地使用年限": "", "土地使用权取得方式": ""}, "房屋坐落": "海淀区清琴麓苑168号楼-1至3层101", "房屋性质": "", "房屋状况": {"其他": "", "总层数": "3(-1)", "建筑面积(m²)": "360.50", "套内建筑面积(m²)": "343.64"}, "登记时间": "2009-03-30", "规划用途": "住宅", "房屋所有权人": "X京房权证海字第076442号"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-10 09:27:22.366831+00	2026-05-10 09:27:22.36684+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
12	34	BIZ-1778346109371	VALIDATION	0	143	UNKNOWN	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "房屋所有权人", "field_value": "X京房权证海字第076442号"}, {"confidence": null, "field_name": "共有情况", "field_value": "按份共有"}, {"confidence": null, "field_name": "房屋坐落", "field_value": "海淀区清琴麓苑168号楼-1至3层101"}, {"confidence": null, "field_name": "登记时间", "field_value": "2009-03-30"}, {"confidence": null, "field_name": "坐落", "field_value": "海淀区清琴麓苑168号楼-1至3层101"}, {"confidence": null, "field_name": "证件种类", "field_value": "不动产权证"}, {"confidence": null, "field_name": "证件号", "field_value": "X京房权证海字第076442号"}, {"confidence": null, "field_name": "房屋共有情况", "field_value": "按份共有"}, {"confidence": null, "field_name": "房屋结构", "field_value": "住宅"}], "raw_json": {"坐落": "海淀区清琴麓苑168号楼-1至3层101", "证件号": "X京房权证海字第076442号", "共有情况": "按份共有", "房屋坐落": "海淀区清琴麓苑168号楼-1至3层101", "房屋结构": "住宅", "登记时间": "2009-03-30", "证件种类": "不动产权证", "房屋共有情况": "按份共有", "房屋所有权人": "X京房权证海字第076442号"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-09 17:02:02.334966+00	2026-05-09 17:02:02.334979+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
13	35	BIZ-E2E-20260509181756	不动产登记	1	180	CURRENT_CERT	ARCH-E2E-20260509181756	["e2e-20260509181756-p1", "e2e-20260509181756-p2"]	30	{"坐落": "海淀区测试路1号", "证号": "京(2026)海不动产权第1234567号", "登记时间": "2026-05-10", "房屋所有权人": "张三"}	success	\N	pending	manual	\N	\N	\N	\N	f	\N	\N	2026-05-09 18:17:56.054409+00	\N	8	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
14	36	BIZ-1778397342856	VALIDATION	0	186	UNKNOWN	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "房屋所有权人", "field_value": "X京房权证海字第076442号"}, {"confidence": null, "field_name": "共有情况", "field_value": "按份共有"}, {"confidence": null, "field_name": "房屋坐落", "field_value": "海淀区清琴麓苑168号楼-1至3层101"}, {"confidence": null, "field_name": "登记时间", "field_value": "2009-03-30"}, {"confidence": null, "field_name": "坐落", "field_value": "海淀区清琴麓苑168号楼-1至3层101"}, {"confidence": null, "field_name": "房屋共有情况", "field_value": "按份共有"}, {"confidence": null, "field_name": "总层数", "field_value": "3(-1)"}, {"confidence": null, "field_name": "建筑面积", "field_value": "360.50"}, {"confidence": null, "field_name": "套内建筑面积", "field_value": "343.64"}, {"confidence": null, "field_name": "其他", "field_value": ""}], "raw_json": {"其他": "", "坐落": "海淀区清琴麓苑168号楼-1至3层101", "总层数": "3(-1)", "共有情况": "按份共有", "土地状况": {"地号": "", "土地使用年限": "", "土地使用权取得方式": ""}, "建筑面积": "360.50", "房屋坐落": "海淀区清琴麓苑168号楼-1至3层101", "登记时间": "2009-03-30", "套内建筑面积": "343.64", "房屋共有情况": "按份共有", "房屋所有权人": "X京房权证海字第076442号"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-10 07:15:54.215164+00	2026-05-10 07:15:54.215194+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
15	40	BIZ-1778404939488	VALIDATION	0	186	UNKNOWN	\N	null	\N	{"bboxes": [], "fields": [], "raw_json": {"土地状况": {"地号": "", "土地使用年限": "", "土地使用权取得方式": ""}, "房屋状况": {"其他": "", "总层数": "3(-1)", "建筑面积(m²)": "360.50", "套内建筑面积(m²)": "343.64"}}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-10 09:22:31.339646+00	2026-05-10 09:22:31.33966+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
16	41	BIZ-1778405107761	VALIDATION	0	186	UNKNOWN	\N	null	\N	{"bboxes": [], "fields": [], "raw_json": {"土地状况": {"地号": "", "土地使用年限": "", "土地使用权取得方式": ""}, "房屋状况": {"其他": "", "总层数": "3(-1)", "建筑面积(m²)": "360.50", "套内建筑面积(m²)": "343.64"}}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-10 09:25:09.549153+00	2026-05-10 09:25:09.549162+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
18	45	BIZ-187	VALIDATION	2	187	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "北京市存量房屋买卖合同\\n\\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\\n\\n出卖人 ：马铃\\n国籍：中国\\n证件类型：居民身份证 证号：110104195203221647\\n出生日期：1952年3月22日，性别：女\\n通讯地址：北京市东城区安外西河沿12楼2门1107号\\n邮政编码：100000 联系电话：15652371256\\n\\n买受人 ：钱立荣\\n国籍：中国\\n证件类型：居民身份证 证号：110101196605162032\\n出生日期：1966年5月16日，性别：男\\n通讯地址：北京市东城区水电东场188号\\n邮政编码：100000 联系电话：13520848213\\n\\n第一条 房屋基本情况\\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河\\n\\nXF781632\\nBF——2016——0120 合同编号：XF781632\\n\\n北京市商品房现房买卖合同\\n（商业、办公等非住宅类）\\n2014022601801\\n\\n出卖人：北京华海金宝房地产开发有限公司\\n买受人：北京昱置房地产有限公司\\n房屋所有权证号：X京房权证东港澳台字第009768号\\n房屋坐落：东城区金宝街92号-2层8022\\n\\n北京市住房和城乡建设委员会\\n北京市工商行政管理局\\n二〇一六年十二月修订\\n\\n打印日期：2018年09月18日"}], "raw_json": {"text": "北京市存量房屋买卖合同\\n\\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\\n\\n出卖人 ：马铃\\n国籍：中国\\n证件类型：居民身份证 证号：110104195203221647\\n出生日期：1952年3月22日，性别：女\\n通讯地址：北京市东城区安外西河沿12楼2门1107号\\n邮政编码：100000 联系电话：15652371256\\n\\n买受人 ：钱立荣\\n国籍：中国\\n证件类型：居民身份证 证号：110101196605162032\\n出生日期：1966年5月16日，性别：男\\n通讯地址：北京市东城区水电东场188号\\n邮政编码：100000 联系电话：13520848213\\n\\n第一条 房屋基本情况\\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河\\n\\nXF781632\\nBF——2016——0120 合同编号：XF781632\\n\\n北京市商品房现房买卖合同\\n（商业、办公等非住宅类）\\n2014022601801\\n\\n出卖人：北京华海金宝房地产开发有限公司\\n买受人：北京昱置房地产有限公司\\n房屋所有权证号：X京房权证东港澳台字第009768号\\n房屋坐落：东城区金宝街92号-2层8022\\n\\n北京市住房和城乡建设委员会\\n北京市工商行政管理局\\n二〇一六年十二月修订\\n\\n打印日期：2018年09月18日"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 01:02:11.697895+00	2026-05-12 01:02:11.697912+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
19	46	BIZ-188	VALIDATION	2	188	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "北京市存量房屋买卖合同\\n\\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\\n\\n出卖人：马铃\\n国籍：中国\\n证件类型：居民身份证 证号：110104195203221647\\n出生日期：1952年3月22日，性别：女\\n通讯地址：北京市东城区安外西河沿12楼2门1107号\\n邮政编码：100000 联系电话：15652371256\\n\\n买受人：钱立荣\\n国籍：中国\\n证件类型：居民身份证 证号：110101196605162032\\n出生日期：1966年5月16日，性别：男\\n通讯地址：北京市东城区水电东场188号\\n邮政编码：100000 联系电话：13520848213\\n\\n第一条 房屋基本情况\\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河"}], "raw_json": {"text": "北京市存量房屋买卖合同\\n\\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\\n\\n出卖人：马铃\\n国籍：中国\\n证件类型：居民身份证 证号：110104195203221647\\n出生日期：1952年3月22日，性别：女\\n通讯地址：北京市东城区安外西河沿12楼2门1107号\\n邮政编码：100000 联系电话：15652371256\\n\\n买受人：钱立荣\\n国籍：中国\\n证件类型：居民身份证 证号：110101196605162032\\n出生日期：1966年5月16日，性别：男\\n通讯地址：北京市东城区水电东场188号\\n邮政编码：100000 联系电话：13520848213\\n\\n第一条 房屋基本情况\\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 01:02:25.215558+00	2026-05-12 01:02:25.215566+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
20	47	BIZ-189	VALIDATION	2	189	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "北京市房屋登记表（楼房）\\n\\n共2页第1页\\n测绘日期2001年8月3日\\n\\n座落 海淀区阜成路北6号楼\\n产权人 陈颖\\n房屋用途 住宅\\n楼房基地面积(m²)\\n另有院落(m²)\\n\\n楼号或幢号 层楼 部位及房号 结构建成年份(代) 间数 建筑面积(m²) 使用面积(m²) 备注\\n6号 5 1 34门1层1号砖混 1963 55.85 2.64 39.92\\n本页小计 55.85 2.64 39.92\\n总计 55.85 2.64 39.92\\n\\n附记：另有号房 间建筑面积 m²与邻户共有共用不在以上间数以内。\\n\\n备注 K=1.333\\n\\n测绘日期 2001年10月15日\\n填表人：杨友保\\n检查人：王德浩\\n北京市房地产勘察测绘所"}], "raw_json": {"text": "北京市房屋登记表（楼房）\\n\\n共2页第1页\\n测绘日期2001年8月3日\\n\\n座落 海淀区阜成路北6号楼\\n产权人 陈颖\\n房屋用途 住宅\\n楼房基地面积(m²)\\n另有院落(m²)\\n\\n楼号或幢号 层楼 部位及房号 结构建成年份(代) 间数 建筑面积(m²) 使用面积(m²) 备注\\n6号 5 1 34门1层1号砖混 1963 55.85 2.64 39.92\\n本页小计 55.85 2.64 39.92\\n总计 55.85 2.64 39.92\\n\\n附记：另有号房 间建筑面积 m²与邻户共有共用不在以上间数以内。\\n\\n备注 K=1.333\\n\\n测绘日期 2001年10月15日\\n填表人：杨友保\\n检查人：王德浩\\n北京市房地产勘察测绘所"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 01:02:45.500994+00	2026-05-12 01:02:45.501007+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
21	48	BIZ-190	VALIDATION	2	190	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "房屋所有权转移登记申请书\\n\\n业务编号：10047327 申请编号：37181768\\n\\n审查事项注记\\n年 月 日 简要注记事项 注记人\\n\\n所有权证号 海弘成字第216177号 共有权证号\\n发证日期 2002年12月10日 领证人 发证人\\n\\n房屋状况\\n楼(幢)号 部位及房号 建筑结构 层数 所在楼层 建筑面积 套内建筑面积 户型或面数 房屋规划用途\\n26号楼 1门东909 钢筋混凝土结构 12 9 43 一室一厅 住宅\\n\\n成交总价 人民币38355元 单价 人民币元/建筑平米 汇率 1 契税额 契税单据号 购房时间 2012-3-30\\n\\n权利人角色 权利人名称 权利人性质 份额 证件名称 证件号码 联系方式 联系地址\\n转出方 北京市海淀区房屋土地经营管理中心 100% 组织机构代码 76011868-5 68344093 北京市海淀区日家\\n转出方案托代理人 付春辉 本市城镇居民 身份证 110224198312140023 68344093 海淀区日家\\n转入方 爱爱英 本市城镇居民 身份证 110108195912175443 68345988 日家区日家\\n转入方案托代理人 邓逊 本市城镇居民 身份证 110108198305028817 62106630 双榆树东里甲20号\\n\\n本申请表格所填写内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\\n卖房人(转让方)(签字或盖章):\\n或代理人(签字或盖章):付春光\\n买房人(受让方)(签字或盖章):22外\\n申请日期:2011\\n\\n本页由申请人填写"}], "raw_json": {"text": "房屋所有权转移登记申请书\\n\\n业务编号：10047327 申请编号：37181768\\n\\n审查事项注记\\n年 月 日 简要注记事项 注记人\\n\\n所有权证号 海弘成字第216177号 共有权证号\\n发证日期 2002年12月10日 领证人 发证人\\n\\n房屋状况\\n楼(幢)号 部位及房号 建筑结构 层数 所在楼层 建筑面积 套内建筑面积 户型或面数 房屋规划用途\\n26号楼 1门东909 钢筋混凝土结构 12 9 43 一室一厅 住宅\\n\\n成交总价 人民币38355元 单价 人民币元/建筑平米 汇率 1 契税额 契税单据号 购房时间 2012-3-30\\n\\n权利人角色 权利人名称 权利人性质 份额 证件名称 证件号码 联系方式 联系地址\\n转出方 北京市海淀区房屋土地经营管理中心 100% 组织机构代码 76011868-5 68344093 北京市海淀区日家\\n转出方案托代理人 付春辉 本市城镇居民 身份证 110224198312140023 68344093 海淀区日家\\n转入方 爱爱英 本市城镇居民 身份证 110108195912175443 68345988 日家区日家\\n转入方案托代理人 邓逊 本市城镇居民 身份证 110108198305028817 62106630 双榆树东里甲20号\\n\\n本申请表格所填写内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\\n卖房人(转让方)(签字或盖章):\\n或代理人(签字或盖章):付春光\\n买房人(受让方)(签字或盖章):22外\\n申请日期:2011\\n\\n本页由申请人填写"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 01:03:09.056951+00	2026-05-12 01:03:09.056962+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
25	52	BIZ-194	VALIDATION	2	194	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "北京市不动产登记受理通知书\\n\\n业务类型\\n转移登记\\n业务编号\\n2016101906950\\n\\n业务细类\\n赠与\\n\\n申请人(权利人)\\n张秀请\\n申请人(义务人)\\n张希贤\\n\\n代理人\\n代理人\\n\\n坐落\\n海淀区甘家口19号楼6层6-06\\n\\n权属证书(登记证明)号\\nX京房权证海字第416062号\\n登记费\\n80\\n\\n申请材料\\n\\n序号\\n材料名称\\n证件类型\\n\\n1\\n不动产登记申请书\\n原件\\n\\n2\\n申请人身份证明\\n复印件\\n\\n3\\n不动产权权利证书\\n原件\\n\\n4\\n赠与合同\\n原件\\n\\n5\\n契检案或成交枪凭证\\n复印件\\n\\n6\\n婚姻关系证明\\n复印件\\n\\n7\\n家庭成员情况申报表\\n原件\\n\\n8\\n户口簿\\n复印件\\n\\n申请人(权利人)或代理人\\n王秀请\\n申请人(义务人)或代理人\\n张希贤\\n\\n受理人(签字)\\n王秀请\\n受理日期\\n2016-10-19\\n\\n以下内容有领证人在领证时填写\\n\\n证书证明类别\\n权属证书(登记证明)号\\n领证人(签字)\\n领证人(签字)\\n联系方式\\n领证时间\\n发证人\\n\\n王秀请\\n13520224082\\n2016.10.19\\n\\n北京市不动产登记受理通知书\\n\\n不用回号，65号窗口至8号窗口缴费 刷卡缴费 57号窗口至60窗口领证。"}], "raw_json": {"text": "北京市不动产登记受理通知书\\n\\n业务类型\\n转移登记\\n业务编号\\n2016101906950\\n\\n业务细类\\n赠与\\n\\n申请人(权利人)\\n张秀请\\n申请人(义务人)\\n张希贤\\n\\n代理人\\n代理人\\n\\n坐落\\n海淀区甘家口19号楼6层6-06\\n\\n权属证书(登记证明)号\\nX京房权证海字第416062号\\n登记费\\n80\\n\\n申请材料\\n\\n序号\\n材料名称\\n证件类型\\n\\n1\\n不动产登记申请书\\n原件\\n\\n2\\n申请人身份证明\\n复印件\\n\\n3\\n不动产权权利证书\\n原件\\n\\n4\\n赠与合同\\n原件\\n\\n5\\n契检案或成交枪凭证\\n复印件\\n\\n6\\n婚姻关系证明\\n复印件\\n\\n7\\n家庭成员情况申报表\\n原件\\n\\n8\\n户口簿\\n复印件\\n\\n申请人(权利人)或代理人\\n王秀请\\n申请人(义务人)或代理人\\n张希贤\\n\\n受理人(签字)\\n王秀请\\n受理日期\\n2016-10-19\\n\\n以下内容有领证人在领证时填写\\n\\n证书证明类别\\n权属证书(登记证明)号\\n领证人(签字)\\n领证人(签字)\\n联系方式\\n领证时间\\n发证人\\n\\n王秀请\\n13520224082\\n2016.10.19\\n\\n北京市不动产登记受理通知书\\n\\n不用回号，65号窗口至8号窗口缴费 刷卡缴费 57号窗口至60窗口领证。"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 01:04:02.394295+00	2026-05-12 01:04:02.394303+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
26	53	BIZ-187	VALIDATION	2	187	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "北京市存量房屋买卖合同\\n\\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\\n\\n出卖人 ：马铃\\n国籍：中国\\n证件类型：居民身份证 证号：110104195203221647\\n出生日期：1952年3月22日，性别：女\\n通讯地址：北京市东城区安外西河沿12楼2门1107号\\n邮政编码：100000 联系电话：15652371256\\n\\n买受人 ：钱立荣\\n国籍：中国\\n证件类型：居民身份证 证号：110101196605162032\\n出生日期：1966年5月16日，性别：男\\n通讯地址：北京市东城区水电东场188号\\n邮政编码：100000 联系电话：13520848213\\n\\n第一条 房屋基本情况\\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河\\n\\nXF781632\\nBF——2016——0120 合同编号：XF781632\\n\\n北京市商品房现房买卖合同\\n（商业、办公等非住宅类）\\n2014022601801\\n\\n出卖人：北京华海金宝房地产开发有限公司\\n买受人：北京昱置房地产有限公司\\n房屋所有权证号：X京房权证东港澳台字第009768号\\n房屋坐落：东城区金宝街92号-2层8022\\n\\n北京市住房和城乡建设委员会\\n北京市工商行政管理局\\n二〇一六年十二月修订\\n\\n打印日期：2018年09月18日"}], "raw_json": {"text": "北京市存量房屋买卖合同\\n\\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\\n\\n出卖人 ：马铃\\n国籍：中国\\n证件类型：居民身份证 证号：110104195203221647\\n出生日期：1952年3月22日，性别：女\\n通讯地址：北京市东城区安外西河沿12楼2门1107号\\n邮政编码：100000 联系电话：15652371256\\n\\n买受人 ：钱立荣\\n国籍：中国\\n证件类型：居民身份证 证号：110101196605162032\\n出生日期：1966年5月16日，性别：男\\n通讯地址：北京市东城区水电东场188号\\n邮政编码：100000 联系电话：13520848213\\n\\n第一条 房屋基本情况\\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河\\n\\nXF781632\\nBF——2016——0120 合同编号：XF781632\\n\\n北京市商品房现房买卖合同\\n（商业、办公等非住宅类）\\n2014022601801\\n\\n出卖人：北京华海金宝房地产开发有限公司\\n买受人：北京昱置房地产有限公司\\n房屋所有权证号：X京房权证东港澳台字第009768号\\n房屋坐落：东城区金宝街92号-2层8022\\n\\n北京市住房和城乡建设委员会\\n北京市工商行政管理局\\n二〇一六年十二月修订\\n\\n打印日期：2018年09月18日"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 04:52:05.827553+00	2026-05-12 04:52:05.827559+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
30	57	BIZ-191	VALIDATION	2	191	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "房屋所有权转移登记申请书\\n\\n业务编号：8144040\\n申请编号：29587171\\n\\n房屋坐落\\n东城区崇文门外大街5号5-2幢14层1616\\n图号\\nI-2-1-34(3)\\n地号\\nI-2-1-34(3)\\n\\n原房屋所有权证号\\nX京房权证崇字第023159号\\n\\n变更内容\\n夫妻更名\\n\\n房屋状况\\n幢号\\n房号\\n结构\\n层数\\n层数\\n用途\\n间数或套数\\n建筑面积\\n2楼\\n5单元1505\\n钢筋混凝土结构\\n16(-2)\\n12\\n住宅\\n住宅\\n91.98㎡\\n/\\n\\n成交总价\\n人民币1943610元\\n单价\\n人民币19522元/建筑平方米\\n汇率\\n1\\n契税额\\n29154.15\\n契税单据号\\n(2005)京地税缴电专No1250129号\\n购房时间\\n2009-4-27\\n\\n权利人角色\\n权利人名称\\n权利人性质\\n份额\\n证件名称\\n证件号码\\n联系电话\\n联系地址\\n转出方\\n沈白\\n100%\\n身份证\\n110108197604113756\\n13910713413\\n北京市东城区朝内南小街18号楼9-1501\\n\\n转入方\\n沈白\\n共同共有\\n身份证\\n110108197604113756\\n13910713413\\n北京市东城区朝内南小街18号楼9-1501\\n\\n转入方共有人\\n高珊\\n共同共有\\n身份证\\n110101198111064562\\n13910388077\\n北京市东城区朝内南小街18号楼9-1501\\n\\n本申请表格所填内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\\n申请人(盖章或签名):\\n代理人(盖章或签名):\\n申请日期:\\n2009年07月22日\\n\\n本页由申请人填写"}], "raw_json": {"text": "房屋所有权转移登记申请书\\n\\n业务编号：8144040\\n申请编号：29587171\\n\\n房屋坐落\\n东城区崇文门外大街5号5-2幢14层1616\\n图号\\nI-2-1-34(3)\\n地号\\nI-2-1-34(3)\\n\\n原房屋所有权证号\\nX京房权证崇字第023159号\\n\\n变更内容\\n夫妻更名\\n\\n房屋状况\\n幢号\\n房号\\n结构\\n层数\\n层数\\n用途\\n间数或套数\\n建筑面积\\n2楼\\n5单元1505\\n钢筋混凝土结构\\n16(-2)\\n12\\n住宅\\n住宅\\n91.98㎡\\n/\\n\\n成交总价\\n人民币1943610元\\n单价\\n人民币19522元/建筑平方米\\n汇率\\n1\\n契税额\\n29154.15\\n契税单据号\\n(2005)京地税缴电专No1250129号\\n购房时间\\n2009-4-27\\n\\n权利人角色\\n权利人名称\\n权利人性质\\n份额\\n证件名称\\n证件号码\\n联系电话\\n联系地址\\n转出方\\n沈白\\n100%\\n身份证\\n110108197604113756\\n13910713413\\n北京市东城区朝内南小街18号楼9-1501\\n\\n转入方\\n沈白\\n共同共有\\n身份证\\n110108197604113756\\n13910713413\\n北京市东城区朝内南小街18号楼9-1501\\n\\n转入方共有人\\n高珊\\n共同共有\\n身份证\\n110101198111064562\\n13910388077\\n北京市东城区朝内南小街18号楼9-1501\\n\\n本申请表格所填内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\\n申请人(盖章或签名):\\n代理人(盖章或签名):\\n申请日期:\\n2009年07月22日\\n\\n本页由申请人填写"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 04:52:55.444614+00	2026-05-12 04:52:55.44462+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
22	49	BIZ-191	VALIDATION	2	191	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "房屋所有权转移登记申请书\\n\\n业务编号：8144040\\n申请编号：29587171\\n\\n房屋坐落\\n东城区崇文门外大街5号5-2幢14层1616\\n图号\\nI-2-1-34(3)\\n地号\\nI-2-1-34(3)\\n\\n原房屋所有权证号\\nX京房权证崇字第023159号\\n\\n变更内容\\n夫妻更名\\n\\n房屋状况\\n幢号\\n房号\\n结构\\n层数\\n层数\\n用途\\n间数或套数\\n建筑面积\\n2楼\\n5单元1505\\n钢筋混凝土结构\\n16(-2)\\n12\\n住宅\\n住宅\\n91.98㎡\\n/\\n\\n成交总价\\n人民币1943610元\\n单价\\n人民币19522元/建筑平方米\\n汇率\\n1\\n契税额\\n29154.15\\n契税单据号\\n(2005)京地税缴电专No1250129号\\n购房时间\\n2009-4-27\\n\\n权利人角色\\n权利人名称\\n权利人性质\\n份额\\n证件名称\\n证件号码\\n联系电话\\n联系地址\\n转出方\\n沈白\\n100%\\n身份证\\n110108197604113756\\n13910713413\\n北京市东城区朝内南小街18号楼9-1501\\n\\n转入方\\n沈白\\n共同共有\\n身份证\\n110108197604113756\\n13910713413\\n北京市东城区朝内南小街18号楼9-1501\\n\\n转入方共有人\\n高珊\\n共同共有\\n身份证\\n110101198111064562\\n13910388077\\n北京市东城区朝内南小街18号楼9-1501\\n\\n本申请表格所填内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\\n申请人(盖章或签名):\\n代理人(盖章或签名):\\n申请日期:\\n2009年07月22日\\n\\n本页由申请人填写"}], "raw_json": {"text": "房屋所有权转移登记申请书\\n\\n业务编号：8144040\\n申请编号：29587171\\n\\n房屋坐落\\n东城区崇文门外大街5号5-2幢14层1616\\n图号\\nI-2-1-34(3)\\n地号\\nI-2-1-34(3)\\n\\n原房屋所有权证号\\nX京房权证崇字第023159号\\n\\n变更内容\\n夫妻更名\\n\\n房屋状况\\n幢号\\n房号\\n结构\\n层数\\n层数\\n用途\\n间数或套数\\n建筑面积\\n2楼\\n5单元1505\\n钢筋混凝土结构\\n16(-2)\\n12\\n住宅\\n住宅\\n91.98㎡\\n/\\n\\n成交总价\\n人民币1943610元\\n单价\\n人民币19522元/建筑平方米\\n汇率\\n1\\n契税额\\n29154.15\\n契税单据号\\n(2005)京地税缴电专No1250129号\\n购房时间\\n2009-4-27\\n\\n权利人角色\\n权利人名称\\n权利人性质\\n份额\\n证件名称\\n证件号码\\n联系电话\\n联系地址\\n转出方\\n沈白\\n100%\\n身份证\\n110108197604113756\\n13910713413\\n北京市东城区朝内南小街18号楼9-1501\\n\\n转入方\\n沈白\\n共同共有\\n身份证\\n110108197604113756\\n13910713413\\n北京市东城区朝内南小街18号楼9-1501\\n\\n转入方共有人\\n高珊\\n共同共有\\n身份证\\n110101198111064562\\n13910388077\\n北京市东城区朝内南小街18号楼9-1501\\n\\n本申请表格所填内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\\n申请人(盖章或签名):\\n代理人(盖章或签名):\\n申请日期:\\n2009年07月22日\\n\\n本页由申请人填写"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 01:03:36.840759+00	2026-05-12 01:03:36.840766+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
27	54	BIZ-188	VALIDATION	2	188	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "北京市存量房屋买卖合同\\n\\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\\n\\n出卖人：马铃\\n国籍：中国\\n证件类型：居民身份证 证号：110104195203221647\\n出生日期：1952年3月22日，性别：女\\n通讯地址：北京市东城区安外西河沿12楼2门1107号\\n邮政编码：100000 联系电话：15652371256\\n\\n买受人：钱立荣\\n国籍：中国\\n证件类型：居民身份证 证号：110101196605162032\\n出生日期：1966年5月16日，性别：男\\n通讯地址：北京市东城区水电东场188号\\n邮政编码：100000 联系电话：13520848213\\n\\n第一条 房屋基本情况\\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河"}], "raw_json": {"text": "北京市存量房屋买卖合同\\n\\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\\n\\n出卖人：马铃\\n国籍：中国\\n证件类型：居民身份证 证号：110104195203221647\\n出生日期：1952年3月22日，性别：女\\n通讯地址：北京市东城区安外西河沿12楼2门1107号\\n邮政编码：100000 联系电话：15652371256\\n\\n买受人：钱立荣\\n国籍：中国\\n证件类型：居民身份证 证号：110101196605162032\\n出生日期：1966年5月16日，性别：男\\n通讯地址：北京市东城区水电东场188号\\n邮政编码：100000 联系电话：13520848213\\n\\n第一条 房屋基本情况\\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 04:52:13.550241+00	2026-05-12 04:52:13.550246+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
38	65	BIZ-191	VALIDATION	2	191	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "房屋所有权转移登记申请书\\n\\n业务编号：8144040\\n申请编号：29587171\\n\\n房屋坐落\\n东城区崇文门外大街5号5-2幢14层1616\\n图号\\nI-2-1-34(3)\\n地号\\nI-2-1-34(3)\\n\\n原房屋所有权证号\\nX京房权证崇字第023159号\\n\\n变更内容\\n夫妻更名\\n\\n房屋状况\\n幢号\\n房号\\n结构\\n层数\\n层数\\n用途\\n间数或套数\\n建筑面积\\n2楼\\n5单元1505\\n钢筋混凝土结构\\n16(-2)\\n12\\n住宅\\n住宅\\n91.98㎡\\n/\\n\\n成交总价\\n人民币1943610元\\n单价\\n人民币19522元/建筑平方米\\n汇率\\n1\\n契税额\\n29154.15\\n契税单据号\\n(2005)京地税缴电专No1250129号\\n购房时间\\n2009-4-27\\n\\n权利人角色\\n权利人名称\\n权利人性质\\n份额\\n证件名称\\n证件号码\\n联系电话\\n联系地址\\n转出方\\n沈白\\n100%\\n身份证\\n110108197604113756\\n13910713413\\n北京市东城区朝内南小街18号楼9-1501\\n\\n转入方\\n沈白\\n共同共有\\n身份证\\n110108197604113756\\n13910713413\\n北京市东城区朝内南小街18号楼9-1501\\n\\n转入方共有人\\n高珊\\n共同共有\\n身份证\\n110101198111064562\\n13910388077\\n北京市东城区朝内南小街18号楼9-1501\\n\\n本申请表格所填内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\\n申请人(盖章或签名):\\n代理人(盖章或签名):\\n申请日期:\\n2009年07月22日\\n\\n本页由申请人填写"}], "raw_json": {"text": "房屋所有权转移登记申请书\\n\\n业务编号：8144040\\n申请编号：29587171\\n\\n房屋坐落\\n东城区崇文门外大街5号5-2幢14层1616\\n图号\\nI-2-1-34(3)\\n地号\\nI-2-1-34(3)\\n\\n原房屋所有权证号\\nX京房权证崇字第023159号\\n\\n变更内容\\n夫妻更名\\n\\n房屋状况\\n幢号\\n房号\\n结构\\n层数\\n层数\\n用途\\n间数或套数\\n建筑面积\\n2楼\\n5单元1505\\n钢筋混凝土结构\\n16(-2)\\n12\\n住宅\\n住宅\\n91.98㎡\\n/\\n\\n成交总价\\n人民币1943610元\\n单价\\n人民币19522元/建筑平方米\\n汇率\\n1\\n契税额\\n29154.15\\n契税单据号\\n(2005)京地税缴电专No1250129号\\n购房时间\\n2009-4-27\\n\\n权利人角色\\n权利人名称\\n权利人性质\\n份额\\n证件名称\\n证件号码\\n联系电话\\n联系地址\\n转出方\\n沈白\\n100%\\n身份证\\n110108197604113756\\n13910713413\\n北京市东城区朝内南小街18号楼9-1501\\n\\n转入方\\n沈白\\n共同共有\\n身份证\\n110108197604113756\\n13910713413\\n北京市东城区朝内南小街18号楼9-1501\\n\\n转入方共有人\\n高珊\\n共同共有\\n身份证\\n110101198111064562\\n13910388077\\n北京市东城区朝内南小街18号楼9-1501\\n\\n本申请表格所填内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\\n申请人(盖章或签名):\\n代理人(盖章或签名):\\n申请日期:\\n2009年07月22日\\n\\n本页由申请人填写"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 07:06:58.299022+00	2026-05-12 07:06:58.299029+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
23	50	BIZ-192	VALIDATION	2	192	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "房地产交易与权属登记审批与发证表\\n\\n受理编号：2004005698\\n\\n申请人 王海燕\\n申请事项 夫妻更名 联系电话 88392768\\n案件 海淀区甘家口28号楼\\n\\n初审意见 同意办理。\\n\\n受理/初审人员 金鑫 受理/初审日期 2004-10-21\\n\\n审核意见\\n\\n审核人员 审核日期\\n\\n权证种类 产权证 权利人 王海燕 权证号码 京房海私更字第0001942号\\n\\n权证种类 权利人 权证号码\\n\\n制证人/发证人 赵剑虹 制证日期 2004-10-21\\n\\n领证人签字 王海燕 领证日期 2004-10-21\\n\\n备注 证书编号：02267939\\n\\n业务编号：3446980 受理编号：10365321 受理时间：2008-10-07\\n\\n权证类别 权证号 持证人\\n所有权证 X京房权证海字第057473号 陈明\\n发证人 邓素花\\n领证人\\n领证日期 2008年10月7日"}], "raw_json": {"text": "房地产交易与权属登记审批与发证表\\n\\n受理编号：2004005698\\n\\n申请人 王海燕\\n申请事项 夫妻更名 联系电话 88392768\\n案件 海淀区甘家口28号楼\\n\\n初审意见 同意办理。\\n\\n受理/初审人员 金鑫 受理/初审日期 2004-10-21\\n\\n审核意见\\n\\n审核人员 审核日期\\n\\n权证种类 产权证 权利人 王海燕 权证号码 京房海私更字第0001942号\\n\\n权证种类 权利人 权证号码\\n\\n制证人/发证人 赵剑虹 制证日期 2004-10-21\\n\\n领证人签字 王海燕 领证日期 2004-10-21\\n\\n备注 证书编号：02267939\\n\\n业务编号：3446980 受理编号：10365321 受理时间：2008-10-07\\n\\n权证类别 权证号 持证人\\n所有权证 X京房权证海字第057473号 陈明\\n发证人 邓素花\\n领证人\\n领证日期 2008年10月7日"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 01:03:44.798231+00	2026-05-12 01:03:44.798239+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
28	55	BIZ-189	VALIDATION	2	189	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "北京市房屋登记表（楼房）\\n\\n共2页第1页\\n测绘日期2001年8月3日\\n\\n座落 海淀区阜成路北6号楼\\n产权人 陈颖\\n房屋用途 住宅\\n楼房基地面积(m²)\\n另有院落(m²)\\n\\n楼号或幢号 层楼 部位及房号 结构建成年份(代) 间数 建筑面积(m²) 使用面积(m²) 备注\\n6号 5 1 34门1层1号砖混 1963 55.85 2.64 39.92\\n本页小计 55.85 2.64 39.92\\n总计 55.85 2.64 39.92\\n\\n附记：另有号房 间建筑面积 m²与邻户共有共用不在以上间数以内。\\n\\n备注 K=1.333\\n\\n测绘日期：2001年10月15日\\n填表人：杨友保\\n检查人：王德浩\\n北京市房地产勘察测绘所"}], "raw_json": {"text": "北京市房屋登记表（楼房）\\n\\n共2页第1页\\n测绘日期2001年8月3日\\n\\n座落 海淀区阜成路北6号楼\\n产权人 陈颖\\n房屋用途 住宅\\n楼房基地面积(m²)\\n另有院落(m²)\\n\\n楼号或幢号 层楼 部位及房号 结构建成年份(代) 间数 建筑面积(m²) 使用面积(m²) 备注\\n6号 5 1 34门1层1号砖混 1963 55.85 2.64 39.92\\n本页小计 55.85 2.64 39.92\\n总计 55.85 2.64 39.92\\n\\n附记：另有号房 间建筑面积 m²与邻户共有共用不在以上间数以内。\\n\\n备注 K=1.333\\n\\n测绘日期：2001年10月15日\\n填表人：杨友保\\n检查人：王德浩\\n北京市房地产勘察测绘所"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 04:52:25.378323+00	2026-05-12 04:52:25.37833+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
24	51	BIZ-193	VALIDATION	2	193	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "2.\\n\\n抵押情况\\n被担保债权数额\\n(最高债权数额)\\n债务履行期限\\n(债权确定期间)\\n\\n抵押物范围\\n抵押物面积\\n\\n地役权情况\\n需役地坐落\\n需役地不动产单元号\\n\\n申请登记原因\\n新建房屋买卖\\n\\n申请证书版式\\n■单一版 □集成版\\n申请分别持证\\n■是 □否\\n\\n备注\\n\\n本申请人对填写的上述内容及提交的申请材料的真实性负责。如有不实，申请人愿承担法律责任。\\n申请人（权利人签章）：\\n代理人（签章）：\\n2016年12月14日\\n申请人（义务人签章）：\\n代理人（签章）：\\n2016年12月14日\\n\\n不动产登记审批情况\\n(申请人请勿填写)\\n\\n初审\\n审查人：林松\\n2016年12月14日\\n\\n复审\\n审查人：王宇浩\\n2016年12月29日\\n\\n核定\\n核定人：\\n年 月 日\\n\\n登簿\\n登簿人：\\n王宇浩\\n登簿时间：\\n2016.12.29\\n\\n备注"}], "raw_json": {"text": "2.\\n\\n抵押情况\\n被担保债权数额\\n(最高债权数额)\\n债务履行期限\\n(债权确定期间)\\n\\n抵押物范围\\n抵押物面积\\n\\n地役权情况\\n需役地坐落\\n需役地不动产单元号\\n\\n申请登记原因\\n新建房屋买卖\\n\\n申请证书版式\\n■单一版 □集成版\\n申请分别持证\\n■是 □否\\n\\n备注\\n\\n本申请人对填写的上述内容及提交的申请材料的真实性负责。如有不实，申请人愿承担法律责任。\\n申请人（权利人签章）：\\n代理人（签章）：\\n2016年12月14日\\n申请人（义务人签章）：\\n代理人（签章）：\\n2016年12月14日\\n\\n不动产登记审批情况\\n(申请人请勿填写)\\n\\n初审\\n审查人：林松\\n2016年12月14日\\n\\n复审\\n审查人：王宇浩\\n2016年12月29日\\n\\n核定\\n核定人：\\n年 月 日\\n\\n登簿\\n登簿人：\\n王宇浩\\n登簿时间：\\n2016.12.29\\n\\n备注"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 01:03:53.631614+00	2026-05-12 01:03:53.631625+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
29	56	BIZ-190	VALIDATION	2	190	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "房屋所有权转移登记申请书\\n\\n业务编号：10047327 申请编号：37181768\\n\\n审查事项注记\\n年 月 日 简要注记事项 注记人\\n\\n所有权证号 海弘成字第216177号 共有权证号\\n发证日期 2002年12月10日 领证人 发证人\\n\\n房屋状况\\n楼(幢)号 部位及房号 建筑结构 层数 所在楼层 建筑面积 套内建筑面积 户型或面数 房屋规划用途\\n26号楼 1门东909 钢筋混凝土结构 12 9 43 一室一厅 住宅\\n\\n成交总价 人民币38355元 单价 人民币元/建筑平米 汇率 1 契税额 契税单据号 购房时间 2012-3-30\\n\\n权利人角色 权利人名称 权利人性质 份额 证件名称 证件号码 联系方式 联系地址\\n转出方 北京市海淀区房屋土地经营管理中心 100% 组织机构代码 76011868-5 68344093 北京市海淀区日家\\n转出方案托代理人 付春辉 本市城镇居民 身份证 110224198312140023 68344093 海淀区日家\\n转入方 爱爱英 本市城镇居民 身份证 110108195912175443 68345988 日家区日家\\n转入方案托代理人 邓逊 本市城镇居民 身份证 110108198305028817 62106630 双榆树东里甲20号\\n\\n本申请表格所填写内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\\n卖房人(转让方)(签字或盖章):\\n或代理人(签字或盖章):付春光\\n买房人(受让方)(签字或盖章):22孙\\n申请日期:2011\\n\\n本页由申请人填写"}], "raw_json": {"text": "房屋所有权转移登记申请书\\n\\n业务编号：10047327 申请编号：37181768\\n\\n审查事项注记\\n年 月 日 简要注记事项 注记人\\n\\n所有权证号 海弘成字第216177号 共有权证号\\n发证日期 2002年12月10日 领证人 发证人\\n\\n房屋状况\\n楼(幢)号 部位及房号 建筑结构 层数 所在楼层 建筑面积 套内建筑面积 户型或面数 房屋规划用途\\n26号楼 1门东909 钢筋混凝土结构 12 9 43 一室一厅 住宅\\n\\n成交总价 人民币38355元 单价 人民币元/建筑平米 汇率 1 契税额 契税单据号 购房时间 2012-3-30\\n\\n权利人角色 权利人名称 权利人性质 份额 证件名称 证件号码 联系方式 联系地址\\n转出方 北京市海淀区房屋土地经营管理中心 100% 组织机构代码 76011868-5 68344093 北京市海淀区日家\\n转出方案托代理人 付春辉 本市城镇居民 身份证 110224198312140023 68344093 海淀区日家\\n转入方 爱爱英 本市城镇居民 身份证 110108195912175443 68345988 日家区日家\\n转入方案托代理人 邓逊 本市城镇居民 身份证 110108198305028817 62106630 双榆树东里甲20号\\n\\n本申请表格所填写内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\\n卖房人(转让方)(签字或盖章):\\n或代理人(签字或盖章):付春光\\n买房人(受让方)(签字或盖章):22孙\\n申请日期:2011\\n\\n本页由申请人填写"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 04:52:38.917989+00	2026-05-12 04:52:38.917995+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
33	60	BIZ-194	VALIDATION	2	194	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "北京市不动产登记受理通知书\\n\\n业务类型\\n转移登记\\n业务编号\\n2016101906950\\n\\n业务细类\\n赠与\\n\\n申请人(权利人)\\n张秀请\\n申请人(义务人)\\n张希贤\\n\\n代理人\\n代理人\\n\\n坐落\\n海淀区甘家口19号楼6层6-06\\n\\n权属证书(登记证明)号\\nX京房权证海字第416062号\\n登记费\\n80\\n\\n申请材料\\n\\n序号\\n材料名称\\n证件类型\\n\\n1\\n不动产登记申请书\\n原件\\n\\n2\\n申请人身份证明\\n复印件\\n\\n3\\n不动产权权利证书\\n原件\\n\\n4\\n赠与合同\\n原件\\n\\n5\\n契检案或成交枪凭证\\n复印件\\n\\n6\\n婚姻关系证明\\n复印件\\n\\n7\\n家庭成员情况申报表\\n原件\\n\\n8\\n户口簿\\n复印件\\n\\n申请人(权利人)或代理人\\n王秀请\\n申请人(义务人)或代理人\\n张希贤\\n\\n受理人(签字)\\n王秀请\\n受理日期\\n2016-10-19\\n\\n以下内容有领证人在领证时填写\\n\\n证书证明类别\\n权属证书(登记证明)号\\n领证人(签字)\\n领证人(签字)\\n联系方式\\n领证时间\\n发证人\\n\\n王秀请\\n13520224082\\n2016.10.19\\n\\n北京市不动产登记受理通知书\\n\\n不用回号，65号窗口至8号窗口缴费 刷卡缴费 57号窗口至60窗口领证。"}], "raw_json": {"text": "北京市不动产登记受理通知书\\n\\n业务类型\\n转移登记\\n业务编号\\n2016101906950\\n\\n业务细类\\n赠与\\n\\n申请人(权利人)\\n张秀请\\n申请人(义务人)\\n张希贤\\n\\n代理人\\n代理人\\n\\n坐落\\n海淀区甘家口19号楼6层6-06\\n\\n权属证书(登记证明)号\\nX京房权证海字第416062号\\n登记费\\n80\\n\\n申请材料\\n\\n序号\\n材料名称\\n证件类型\\n\\n1\\n不动产登记申请书\\n原件\\n\\n2\\n申请人身份证明\\n复印件\\n\\n3\\n不动产权权利证书\\n原件\\n\\n4\\n赠与合同\\n原件\\n\\n5\\n契检案或成交枪凭证\\n复印件\\n\\n6\\n婚姻关系证明\\n复印件\\n\\n7\\n家庭成员情况申报表\\n原件\\n\\n8\\n户口簿\\n复印件\\n\\n申请人(权利人)或代理人\\n王秀请\\n申请人(义务人)或代理人\\n张希贤\\n\\n受理人(签字)\\n王秀请\\n受理日期\\n2016-10-19\\n\\n以下内容有领证人在领证时填写\\n\\n证书证明类别\\n权属证书(登记证明)号\\n领证人(签字)\\n领证人(签字)\\n联系方式\\n领证时间\\n发证人\\n\\n王秀请\\n13520224082\\n2016.10.19\\n\\n北京市不动产登记受理通知书\\n\\n不用回号，65号窗口至8号窗口缴费 刷卡缴费 57号窗口至60窗口领证。"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 04:53:14.800882+00	2026-05-12 04:53:14.800888+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
31	58	BIZ-192	VALIDATION	2	192	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "房地产交易与权属登记审批与发证表\\n\\n受理编号：2004005698\\n\\n申请人 王海燕\\n申请事项 夫妻更名 联系电话 88392768\\n案件 海淀区甘家口28号楼\\n\\n初审意见 同意办理。\\n\\n受理/初审人员 金鑫 受理/初审日期 2004-10-21\\n\\n审核意见\\n\\n审核人员 审核日期\\n\\n权证种类 产权证 权利人 王海燕 权证号码 京房海私更字第0001942号\\n\\n权证种类 权利人 权证号码\\n\\n制证人/发证人 赵剑虹 制证日期 2004-10-21\\n\\n领证人签字 王海燕 领证日期 2004-10-21\\n\\n备注 证书编号：02267939\\n\\n业务编号：3446980 受理编号：10365321 受理时间：2008-10-07\\n\\n权证类别 权证号 持证人\\n所有权证 X京房权证海字第057473号 陈明\\n发证人 邓素花\\n领证人\\n领证日期 2008年10月7日"}], "raw_json": {"text": "房地产交易与权属登记审批与发证表\\n\\n受理编号：2004005698\\n\\n申请人 王海燕\\n申请事项 夫妻更名 联系电话 88392768\\n案件 海淀区甘家口28号楼\\n\\n初审意见 同意办理。\\n\\n受理/初审人员 金鑫 受理/初审日期 2004-10-21\\n\\n审核意见\\n\\n审核人员 审核日期\\n\\n权证种类 产权证 权利人 王海燕 权证号码 京房海私更字第0001942号\\n\\n权证种类 权利人 权证号码\\n\\n制证人/发证人 赵剑虹 制证日期 2004-10-21\\n\\n领证人签字 王海燕 领证日期 2004-10-21\\n\\n备注 证书编号：02267939\\n\\n业务编号：3446980 受理编号：10365321 受理时间：2008-10-07\\n\\n权证类别 权证号 持证人\\n所有权证 X京房权证海字第057473号 陈明\\n发证人 邓素花\\n领证人\\n领证日期 2008年10月7日"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 04:53:01.51458+00	2026-05-12 04:53:01.514586+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
32	59	BIZ-193	VALIDATION	2	193	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "2.\\n\\n抵押情况\\n被担保债权数额\\n(最高债权数额)\\n债务履行期限\\n(债权确定期间)\\n\\n抵押物范围\\n抵押物面积\\n\\n地役权情况\\n需役地坐落\\n需役地不动产单元号\\n\\n申请登记原因\\n新建房屋买卖\\n\\n申请证书版式\\n■单一版 □集成版\\n申请分别持证\\n■是 □否\\n\\n备注\\n\\n本申请人对填写的上述内容及提交的申请材料的真实性负责。如有不实，申请人愿承担法律责任。\\n申请人（权利人签章）：\\n代理人（签章）：\\n2016年12月14日\\n申请人（义务人签章）：\\n代理人（签章）：\\n2016年12月14日\\n\\n不动产登记审批情况\\n(申请人请勿填写)\\n\\n初审\\n审查人：林松\\n2016年12月14日\\n\\n复审\\n审查人：王宇涵\\n2016年12月29日\\n\\n核定\\n核定人：\\n年 月 日\\n\\n登簿\\n登簿人：\\n王宇涵\\n登簿时间：\\n2016.12.29\\n\\n备注"}], "raw_json": {"text": "2.\\n\\n抵押情况\\n被担保债权数额\\n(最高债权数额)\\n债务履行期限\\n(债权确定期间)\\n\\n抵押物范围\\n抵押物面积\\n\\n地役权情况\\n需役地坐落\\n需役地不动产单元号\\n\\n申请登记原因\\n新建房屋买卖\\n\\n申请证书版式\\n■单一版 □集成版\\n申请分别持证\\n■是 □否\\n\\n备注\\n\\n本申请人对填写的上述内容及提交的申请材料的真实性负责。如有不实，申请人愿承担法律责任。\\n申请人（权利人签章）：\\n代理人（签章）：\\n2016年12月14日\\n申请人（义务人签章）：\\n代理人（签章）：\\n2016年12月14日\\n\\n不动产登记审批情况\\n(申请人请勿填写)\\n\\n初审\\n审查人：林松\\n2016年12月14日\\n\\n复审\\n审查人：王宇涵\\n2016年12月29日\\n\\n核定\\n核定人：\\n年 月 日\\n\\n登簿\\n登簿人：\\n王宇涵\\n登簿时间：\\n2016.12.29\\n\\n备注"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 04:53:08.421259+00	2026-05-12 04:53:08.421264+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
34	61	BIZ-187	VALIDATION	2	187	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "北京市存量房屋买卖合同\\n\\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\\n\\n出卖人 ：马铃\\n国籍：中国\\n证件类型：居民身份证 证号：110104195203221647\\n出生日期：1952年3月22日，性别：女\\n通讯地址：北京市东城区安外西河沿12楼2门1107号\\n邮政编码：100000 联系电话：15652371256\\n\\n买受人 ：钱立荣\\n国籍：中国\\n证件类型：居民身份证 证号：110101196605162032\\n出生日期：1966年5月16日，性别：男\\n通讯地址：北京市东城区水电东场188号\\n邮政编码：100000 联系电话：13520848213\\n\\n第一条 房屋基本情况\\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河\\n\\nXF781632\\nBF——2016——0120 合同编号：XF781632\\n\\n北京市商品房现房买卖合同\\n（商业、办公等非住宅类）\\n2014022601801\\n\\n出卖人：北京华海金宝房地产开发有限公司\\n买受人：北京昱置房地产有限公司\\n房屋所有权证号：X京房权证东港澳台字第009768号\\n房屋坐落：东城区金宝街92号-2层8022\\n\\n北京市住房和城乡建设委员会\\n北京市工商行政管理局\\n二〇一六年十二月修订\\n\\n打印日期：2018年09月18日"}], "raw_json": {"text": "北京市存量房屋买卖合同\\n\\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\\n\\n出卖人 ：马铃\\n国籍：中国\\n证件类型：居民身份证 证号：110104195203221647\\n出生日期：1952年3月22日，性别：女\\n通讯地址：北京市东城区安外西河沿12楼2门1107号\\n邮政编码：100000 联系电话：15652371256\\n\\n买受人 ：钱立荣\\n国籍：中国\\n证件类型：居民身份证 证号：110101196605162032\\n出生日期：1966年5月16日，性别：男\\n通讯地址：北京市东城区水电东场188号\\n邮政编码：100000 联系电话：13520848213\\n\\n第一条 房屋基本情况\\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河\\n\\nXF781632\\nBF——2016——0120 合同编号：XF781632\\n\\n北京市商品房现房买卖合同\\n（商业、办公等非住宅类）\\n2014022601801\\n\\n出卖人：北京华海金宝房地产开发有限公司\\n买受人：北京昱置房地产有限公司\\n房屋所有权证号：X京房权证东港澳台字第009768号\\n房屋坐落：东城区金宝街92号-2层8022\\n\\n北京市住房和城乡建设委员会\\n北京市工商行政管理局\\n二〇一六年十二月修订\\n\\n打印日期：2018年09月18日"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 07:06:07.404634+00	2026-05-12 07:06:07.404648+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
35	62	BIZ-188	VALIDATION	2	188	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "北京市存量房屋买卖合同\\n\\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\\n\\n出卖人：马铃\\n国籍：中国\\n证件类型：居民身份证 证号：110104195203221647\\n出生日期：1952年3月22日，性别：女\\n通讯地址：北京市东城区安外西河沿12楼2门1107号\\n邮政编码：100000 联系电话：15652371256\\n\\n买受人：钱立荣\\n国籍：中国\\n证件类型：居民身份证 证号：110101196605162032\\n出生日期：1966年5月16日，性别：男\\n通讯地址：北京市东城区水电东场188号\\n邮政编码：100000 联系电话：13520848213\\n\\n第一条 房屋基本情况\\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河"}], "raw_json": {"text": "北京市存量房屋买卖合同\\n\\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\\n\\n出卖人：马铃\\n国籍：中国\\n证件类型：居民身份证 证号：110104195203221647\\n出生日期：1952年3月22日，性别：女\\n通讯地址：北京市东城区安外西河沿12楼2门1107号\\n邮政编码：100000 联系电话：15652371256\\n\\n买受人：钱立荣\\n国籍：中国\\n证件类型：居民身份证 证号：110101196605162032\\n出生日期：1966年5月16日，性别：男\\n通讯地址：北京市东城区水电东场188号\\n邮政编码：100000 联系电话：13520848213\\n\\n第一条 房屋基本情况\\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 07:06:15.454418+00	2026-05-12 07:06:15.454424+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
36	63	BIZ-189	VALIDATION	2	189	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "北京市房屋登记表（楼房）\\n\\n共2页第1页\\n测绘日期2001年8月3日\\n\\n座落 海淀区阜成路北6号楼\\n产权人 陈颖\\n房屋用途 住宅\\n楼房基地面积(m²)\\n另有院落(m²)\\n\\n楼号或幢号 层楼 部位及房号 结构建成年份(代) 间数 建筑面积(m²) 使用面积(m²) 备注\\n6号 5 1 34门1层1号砖混 1963 55.85 2.64 39.92\\n本页小计 55.85 2.64 39.92\\n总计 55.85 2.64 39.92\\n\\n附记：另有号房 间建筑面积 m²与邻户共有共用不在以上间数以内。\\n\\n备注 K=1.333\\n\\n测绘日期：2001年10月15日\\n填表人：杨友保\\n检查人：王德浩\\n北京市房地产勘察测绘所"}], "raw_json": {"text": "北京市房屋登记表（楼房）\\n\\n共2页第1页\\n测绘日期2001年8月3日\\n\\n座落 海淀区阜成路北6号楼\\n产权人 陈颖\\n房屋用途 住宅\\n楼房基地面积(m²)\\n另有院落(m²)\\n\\n楼号或幢号 层楼 部位及房号 结构建成年份(代) 间数 建筑面积(m²) 使用面积(m²) 备注\\n6号 5 1 34门1层1号砖混 1963 55.85 2.64 39.92\\n本页小计 55.85 2.64 39.92\\n总计 55.85 2.64 39.92\\n\\n附记：另有号房 间建筑面积 m²与邻户共有共用不在以上间数以内。\\n\\n备注 K=1.333\\n\\n测绘日期：2001年10月15日\\n填表人：杨友保\\n检查人：王德浩\\n北京市房地产勘察测绘所"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 07:06:27.543802+00	2026-05-12 07:06:27.543808+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
37	64	BIZ-190	VALIDATION	2	190	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "房屋所有权转移登记申请书\\n\\n业务编号：10047327 申请编号：37181768\\n\\n审查事项注记\\n年 月 日 简要注记事项 注记人\\n\\n所有权证号 海弘成字第216177号 共有权证号\\n发证日期 2002年12月10日 领证人 发证人\\n\\n房屋状况\\n楼(幢)号 部位及房号 建筑结构 层数 所在楼层 建筑面积 套内建筑面积 户型或面数 房屋规划用途\\n26号楼 1门东909 钢筋混凝土结构 12 9 43 一室一厅 住宅\\n\\n成交总价 人民币38355元 单价 人民币元/建筑平米 汇率 1 契税额 契税单据号 购房时间 2012-3-30\\n\\n权利人角色 权利人名称 权利人性质 份额 证件名称 证件号码 联系方式 联系地址\\n转出方 北京市海淀区房屋土地经营管理中心 100% 组织机构代码 76011868-5 68344093 北京市海淀区日家\\n转出方案托代理人 付春辉 本市城镇居民 身份证 110224198312140023 68344093 海淀区日家\\n转入方 爱爱英 本市城镇居民 身份证 110108195912175443 68345988 日家区日家\\n转入方案托代理人 邓逊 本市城镇居民 身份证 110108198305028817 62106630 双榆树东里甲20号\\n\\n本申请表格所填写内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\\n卖房人(转让方)(签字或盖章):\\n或代理人(签字或盖章):付春光\\n买房人(受让方)(签字或盖章):22孙\\n申请日期:2011\\n\\n本页由申请人填写"}], "raw_json": {"text": "房屋所有权转移登记申请书\\n\\n业务编号：10047327 申请编号：37181768\\n\\n审查事项注记\\n年 月 日 简要注记事项 注记人\\n\\n所有权证号 海弘成字第216177号 共有权证号\\n发证日期 2002年12月10日 领证人 发证人\\n\\n房屋状况\\n楼(幢)号 部位及房号 建筑结构 层数 所在楼层 建筑面积 套内建筑面积 户型或面数 房屋规划用途\\n26号楼 1门东909 钢筋混凝土结构 12 9 43 一室一厅 住宅\\n\\n成交总价 人民币38355元 单价 人民币元/建筑平米 汇率 1 契税额 契税单据号 购房时间 2012-3-30\\n\\n权利人角色 权利人名称 权利人性质 份额 证件名称 证件号码 联系方式 联系地址\\n转出方 北京市海淀区房屋土地经营管理中心 100% 组织机构代码 76011868-5 68344093 北京市海淀区日家\\n转出方案托代理人 付春辉 本市城镇居民 身份证 110224198312140023 68344093 海淀区日家\\n转入方 爱爱英 本市城镇居民 身份证 110108195912175443 68345988 日家区日家\\n转入方案托代理人 邓逊 本市城镇居民 身份证 110108198305028817 62106630 双榆树东里甲20号\\n\\n本申请表格所填写内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\\n卖房人(转让方)(签字或盖章):\\n或代理人(签字或盖章):付春光\\n买房人(受让方)(签字或盖章):22孙\\n申请日期:2011\\n\\n本页由申请人填写"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 07:06:41.705202+00	2026-05-12 07:06:41.705208+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
41	68	BIZ-194	VALIDATION	2	194	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "北京市不动产登记受理通知书\\n\\n业务类型\\n转移登记\\n业务编号\\n2016101906950\\n\\n业务细类\\n赠与\\n\\n申请人(权利人)\\n张秀请\\n申请人(义务人)\\n张希贤\\n\\n代理人\\n代理人\\n\\n坐落\\n海淀区甘家口19号楼6层6-06\\n\\n权属证书(登记证明)号\\nX京房权证海字第416062号\\n登记费\\n80\\n\\n申请材料\\n\\n序号\\n材料名称\\n证件类型\\n\\n1\\n不动产登记申请书\\n原件\\n\\n2\\n申请人身份证明\\n复印件\\n\\n3\\n不动产权权利证书\\n原件\\n\\n4\\n赠与合同\\n原件\\n\\n5\\n契检案或成交枪凭证\\n复印件\\n\\n6\\n婚姻关系证明\\n复印件\\n\\n7\\n家庭成员情况申报表\\n原件\\n\\n8\\n户口簿\\n复印件\\n\\n申请人(权利人)或代理人\\n王秀请\\n申请人(义务人)或代理人\\n张希贤\\n\\n受理人(签字)\\n王秀请\\n受理日期\\n2016-10-19\\n\\n以下内容有领证人在领证时填写\\n\\n证书证明类别\\n权属证书(登记证明)号\\n领证人(签字)\\n领证人(签字)\\n联系方式\\n领证时间\\n发证人\\n\\n王秀请\\n13520224082\\n2016.10.19\\n\\n北京市不动产登记受理通知书\\n\\n不用回号，65号窗口至8号窗口缴费 刷卡缴费 57号窗口至60窗口领证。"}], "raw_json": {"text": "北京市不动产登记受理通知书\\n\\n业务类型\\n转移登记\\n业务编号\\n2016101906950\\n\\n业务细类\\n赠与\\n\\n申请人(权利人)\\n张秀请\\n申请人(义务人)\\n张希贤\\n\\n代理人\\n代理人\\n\\n坐落\\n海淀区甘家口19号楼6层6-06\\n\\n权属证书(登记证明)号\\nX京房权证海字第416062号\\n登记费\\n80\\n\\n申请材料\\n\\n序号\\n材料名称\\n证件类型\\n\\n1\\n不动产登记申请书\\n原件\\n\\n2\\n申请人身份证明\\n复印件\\n\\n3\\n不动产权权利证书\\n原件\\n\\n4\\n赠与合同\\n原件\\n\\n5\\n契检案或成交枪凭证\\n复印件\\n\\n6\\n婚姻关系证明\\n复印件\\n\\n7\\n家庭成员情况申报表\\n原件\\n\\n8\\n户口簿\\n复印件\\n\\n申请人(权利人)或代理人\\n王秀请\\n申请人(义务人)或代理人\\n张希贤\\n\\n受理人(签字)\\n王秀请\\n受理日期\\n2016-10-19\\n\\n以下内容有领证人在领证时填写\\n\\n证书证明类别\\n权属证书(登记证明)号\\n领证人(签字)\\n领证人(签字)\\n联系方式\\n领证时间\\n发证人\\n\\n王秀请\\n13520224082\\n2016.10.19\\n\\n北京市不动产登记受理通知书\\n\\n不用回号，65号窗口至8号窗口缴费 刷卡缴费 57号窗口至60窗口领证。"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 07:07:19.194384+00	2026-05-12 07:07:19.194389+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
39	66	BIZ-192	VALIDATION	2	192	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "房地产交易与权属登记审批与发证表\\n\\n受理编号：2004005698\\n\\n申请人 王海燕\\n申请事项 夫妻更名 联系电话 88392768\\n案件 海淀区甘家口28号楼\\n\\n初审意见 同意办理。\\n\\n受理/初审人员 金鑫 受理/初审日期 2004-10-21\\n\\n审核意见\\n\\n审核人员 审核日期\\n\\n权证种类 产权证 权利人 王海燕 权证号码 京房海私更字第0001942号\\n\\n权证种类 权利人 权证号码\\n\\n制证人/发证人 赵剑虹 制证日期 2004-10-21\\n\\n领证人签字 王海燕 领证日期 2004-10-21\\n\\n备注 证书编号：02267939\\n\\n业务编号：3446980 受理编号：10365321 受理时间：2008-10-07\\n\\n权证类别 权证号 持证人\\n所有权证 X京房权证海字第057473号 陈明\\n发证人 邓素花\\n领证人\\n领证日期 2008年10月7日"}], "raw_json": {"text": "房地产交易与权属登记审批与发证表\\n\\n受理编号：2004005698\\n\\n申请人 王海燕\\n申请事项 夫妻更名 联系电话 88392768\\n案件 海淀区甘家口28号楼\\n\\n初审意见 同意办理。\\n\\n受理/初审人员 金鑫 受理/初审日期 2004-10-21\\n\\n审核意见\\n\\n审核人员 审核日期\\n\\n权证种类 产权证 权利人 王海燕 权证号码 京房海私更字第0001942号\\n\\n权证种类 权利人 权证号码\\n\\n制证人/发证人 赵剑虹 制证日期 2004-10-21\\n\\n领证人签字 王海燕 领证日期 2004-10-21\\n\\n备注 证书编号：02267939\\n\\n业务编号：3446980 受理编号：10365321 受理时间：2008-10-07\\n\\n权证类别 权证号 持证人\\n所有权证 X京房权证海字第057473号 陈明\\n发证人 邓素花\\n领证人\\n领证日期 2008年10月7日"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 07:07:04.733061+00	2026-05-12 07:07:04.733068+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
42	69	BIZ-187	VALIDATION	2	187	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "北京市存量房屋买卖合同\\n\\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\\n\\n出卖人 ：马铃\\n国籍：中国\\n证件类型：居民身份证 证号：110104195203221647\\n出生日期：1952年3月22日，性别：女\\n通讯地址：北京市东城区安外西河沿12楼2门1107号\\n邮政编码：100000 联系电话：15652371256\\n\\n买受人 ：钱立荣\\n国籍：中国\\n证件类型：居民身份证 证号：110101196605162032\\n出生日期：1966年5月16日，性别：男\\n通讯地址：北京市东城区水电东场188号\\n邮政编码：100000 联系电话：13520848213\\n\\n第一条 房屋基本情况\\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河\\n\\nXF781632\\nBF——2016——0120 合同编号：XF781632\\n\\n北京市商品房现房买卖合同\\n（商业、办公等非住宅类）\\n2014022601801\\n\\n出卖人：北京华海金宝房地产开发有限公司\\n买受人：北京昱置房地产有限公司\\n房屋所有权证号：X京房权证东港澳台字第009768号\\n房屋坐落：东城区金宝街92号-2层8022\\n\\n北京市住房和城乡建设委员会\\n北京市工商行政管理局\\n二〇一六年十二月修订\\n\\n打印日期：2018年09月18日"}], "raw_json": {"text": "北京市存量房屋买卖合同\\n\\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\\n\\n出卖人 ：马铃\\n国籍：中国\\n证件类型：居民身份证 证号：110104195203221647\\n出生日期：1952年3月22日，性别：女\\n通讯地址：北京市东城区安外西河沿12楼2门1107号\\n邮政编码：100000 联系电话：15652371256\\n\\n买受人 ：钱立荣\\n国籍：中国\\n证件类型：居民身份证 证号：110101196605162032\\n出生日期：1966年5月16日，性别：男\\n通讯地址：北京市东城区水电东场188号\\n邮政编码：100000 联系电话：13520848213\\n\\n第一条 房屋基本情况\\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河\\n\\nXF781632\\nBF——2016——0120 合同编号：XF781632\\n\\n北京市商品房现房买卖合同\\n（商业、办公等非住宅类）\\n2014022601801\\n\\n出卖人：北京华海金宝房地产开发有限公司\\n买受人：北京昱置房地产有限公司\\n房屋所有权证号：X京房权证东港澳台字第009768号\\n房屋坐落：东城区金宝街92号-2层8022\\n\\n北京市住房和城乡建设委员会\\n北京市工商行政管理局\\n二〇一六年十二月修订\\n\\n打印日期：2018年09月18日"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 07:16:54.295957+00	2026-05-12 07:16:54.295972+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
40	67	BIZ-193	VALIDATION	2	193	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "2.\\n\\n抵押情况\\n被担保债权数额\\n(最高债权数额)\\n债务履行期限\\n(债权确定期间)\\n\\n抵押物范围\\n抵押物面积\\n\\n地役权情况\\n需役地坐落\\n需役地不动产单元号\\n\\n申请登记原因\\n新建房屋买卖\\n\\n申请证书版式\\n■单一版 □集成版\\n申请分别持证\\n■是 □否\\n\\n备注\\n\\n本申请人对填写的上述内容及提交的申请材料的真实性负责。如有不实，申请人愿承担法律责任。\\n申请人（权利人签章）：\\n代理人（签章）：\\n2016年12月14日\\n申请人（义务人签章）：\\n代理人（签章）：\\n2016年12月14日\\n\\n不动产登记审批情况\\n(申请人请勿填写)\\n\\n初审\\n审查人：林松\\n2016年12月14日\\n\\n复审\\n审查人：王宇涵\\n2016年12月29日\\n\\n核定\\n核定人：\\n年 月 日\\n\\n登簿\\n登簿人：\\n王宇涵\\n登簿时间：\\n2016.12.29\\n\\n备注"}], "raw_json": {"text": "2.\\n\\n抵押情况\\n被担保债权数额\\n(最高债权数额)\\n债务履行期限\\n(债权确定期间)\\n\\n抵押物范围\\n抵押物面积\\n\\n地役权情况\\n需役地坐落\\n需役地不动产单元号\\n\\n申请登记原因\\n新建房屋买卖\\n\\n申请证书版式\\n■单一版 □集成版\\n申请分别持证\\n■是 □否\\n\\n备注\\n\\n本申请人对填写的上述内容及提交的申请材料的真实性负责。如有不实，申请人愿承担法律责任。\\n申请人（权利人签章）：\\n代理人（签章）：\\n2016年12月14日\\n申请人（义务人签章）：\\n代理人（签章）：\\n2016年12月14日\\n\\n不动产登记审批情况\\n(申请人请勿填写)\\n\\n初审\\n审查人：林松\\n2016年12月14日\\n\\n复审\\n审查人：王宇涵\\n2016年12月29日\\n\\n核定\\n核定人：\\n年 月 日\\n\\n登簿\\n登簿人：\\n王宇涵\\n登簿时间：\\n2016.12.29\\n\\n备注"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 07:07:12.492773+00	2026-05-12 07:07:12.492784+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
43	70	BIZ-188	VALIDATION	2	188	MAINTENANCE_CONTRACT	\N	null	\N	{"bboxes": [], "fields": [{"confidence": null, "field_name": "text", "field_value": "北京市存量房屋买卖合同\\n\\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\\n\\n出卖人：马铃\\n国籍：中国\\n证件类型：居民身份证 证号：110104195203221647\\n出生日期：1952年3月22日，性别：女\\n通讯地址：北京市东城区安外西河沿12楼2门1107号\\n邮政编码：100000 联系电话：15652371256\\n\\n买受人：钱立荣\\n国籍：中国\\n证件类型：居民身份证 证号：110101196605162032\\n出生日期：1966年5月16日，性别：男\\n通讯地址：北京市东城区水电东场188号\\n邮政编码：100000 联系电话：13520848213\\n\\n第一条 房屋基本情况\\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河"}], "raw_json": {"text": "北京市存量房屋买卖合同\\n\\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\\n\\n出卖人：马铃\\n国籍：中国\\n证件类型：居民身份证 证号：110104195203221647\\n出生日期：1952年3月22日，性别：女\\n通讯地址：北京市东城区安外西河沿12楼2门1107号\\n邮政编码：100000 联系电话：15652371256\\n\\n买受人：钱立荣\\n国籍：中国\\n证件类型：居民身份证 证号：110101196605162032\\n出生日期：1966年5月16日，性别：男\\n通讯地址：北京市东城区水电东场188号\\n邮政编码：100000 联系电话：13520848213\\n\\n第一条 房屋基本情况\\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河"}}	completed	\N	pending	auto	\N	\N	\N	\N	f	\N	\N	2026-05-12 07:17:01.936701+00	2026-05-12 07:17:01.936706+00	\N	\N	\N	\N	\N	\N	\N	\N	\N	0	\N	\N	1
\.


--
-- Data for Name: bdc_ocr_result_fields; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_ocr_result_fields (id, ocr_result_id, field_key, field_category, field_value, field_confidence, field_bbox, field_page, parent_key, line_index, audit_status, audit_decision, field_corrected_value, audited_by, audited_at, audit_comment, source_field_id, created_at, field_path, source_name, field_order, field_type, review_status, review_result, issue_category, issue_subcategory, review_note, reviewed_by, reviewed_at, division_id, field_type_class, is_select, business_id, bizid, img_type, img_type_name, imgno, dyid, img_batch, img_order, img_uuids, img_file_name, img_width, img_height, bbox_x1, bbox_y1, bbox_x2, bbox_y2, page, field_type_name, ori_field_value, check_status, check_remark, sync_status, is_processed, is_same, datasource, batch_no) FROM stdin;
151	11	坐落	SCALAR	海淀区测试路1号	0.96	[100, 120, 300, 180]	1	\N	0	approved	accurate	\N	\N	2026-05-11 01:33:04.299145+00	二次核验	\N	2026-05-09 03:02:34.972685+00	坐落	座落	1	scalar	confirmed	accurate	\N	\N	二次核验	\N	2026-05-11 01:33:04.299145	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
152	11	房屋所有权人	SCALAR	张三	0.92	[120, 200, 260, 240]	1	\N	0	rejected	inaccurate	\N	\N	2026-05-11 01:33:04.299579+00	提取规则需要完善	\N	2026-05-09 03:02:34.972685+00	房屋所有权人	所有权人	2	scalar	rejected	inaccurate	OCR模板规则问题	字段映射偏移	提取规则需要完善	\N	2026-05-11 01:33:04.299579	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
153	11	建筑面积	OBJECT	89.6	0.88	[360, 430, 430, 470]	1	房屋信息	0	approved	accurate	\N	\N	2026-05-11 01:33:04.299616+00	\N	\N	2026-05-09 03:02:34.972685+00	房屋信息[0].建筑面积	建筑面积(m2)	3	array_item	confirmed	accurate	\N	\N	\N	\N	2026-05-11 01:33:04.299616	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
210	14	房屋共有情况	SCALAR	按份共有	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.431761+00	raw_json.房屋共有情况	房屋共有情况	25	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
211	14	总层数	SCALAR	3(-1)	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.431828+00	raw_json.总层数	总层数	26	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
212	14	建筑面积	SCALAR	360.50	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.43192+00	raw_json.建筑面积	建筑面积	27	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
213	14	套内建筑面积	SCALAR	343.64	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.431988+00	raw_json.套内建筑面积	套内建筑面积	28	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
214	14	其他	SCALAR		\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.432063+00	raw_json.其他	其他	29	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
154	12	field_name	TABLE	房屋所有权人	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.57607+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
155	12	field_value	TABLE	X京房权证海字第076442号	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.576373+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
156	12	field_name	TABLE	共有情况	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.576457+00	fields[1].field_name	field_name	2	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
157	12	field_value	TABLE	按份共有	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.576535+00	fields[1].field_value	field_value	3	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
158	12	field_name	TABLE	房屋坐落	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.576639+00	fields[2].field_name	field_name	4	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
159	12	field_value	TABLE	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.576744+00	fields[2].field_value	field_value	5	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
160	12	field_name	TABLE	登记时间	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.576814+00	fields[3].field_name	field_name	6	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
161	12	field_value	TABLE	2009-03-30	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.576886+00	fields[3].field_value	field_value	7	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
162	12	field_name	TABLE	坐落	\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.576963+00	fields[4].field_name	field_name	8	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
163	12	field_value	TABLE	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.577193+00	fields[4].field_value	field_value	9	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
164	12	field_name	TABLE	证件种类	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.577321+00	fields[5].field_name	field_name	10	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
165	12	field_value	TABLE	不动产权证	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.577401+00	fields[5].field_value	field_value	11	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
166	12	field_name	TABLE	证件号	\N	null	\N	fields	6	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.577476+00	fields[6].field_name	field_name	12	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
167	12	field_value	TABLE	X京房权证海字第076442号	\N	null	\N	fields	6	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.577545+00	fields[6].field_value	field_value	13	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
168	12	field_name	TABLE	房屋共有情况	\N	null	\N	fields	7	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.577618+00	fields[7].field_name	field_name	14	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
169	12	field_value	TABLE	按份共有	\N	null	\N	fields	7	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.577702+00	fields[7].field_value	field_value	15	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
170	12	field_name	TABLE	房屋结构	\N	null	\N	fields	8	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.577771+00	fields[8].field_name	field_name	16	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
171	12	field_value	TABLE	住宅	\N	null	\N	fields	8	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.577839+00	fields[8].field_value	field_value	17	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
172	12	房屋所有权人	SCALAR	X京房权证海字第076442号	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.577906+00	raw_json.房屋所有权人	房屋所有权人	18	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
173	12	共有情况	SCALAR	按份共有	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.577974+00	raw_json.共有情况	共有情况	19	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
174	12	房屋坐落	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.578997+00	raw_json.房屋坐落	房屋坐落	20	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
175	12	登记时间	SCALAR	2009-03-30	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.579112+00	raw_json.登记时间	登记时间	21	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
176	12	坐落	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.579189+00	raw_json.坐落	坐落	22	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
177	12	证件种类	SCALAR	不动产权证	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.579259+00	raw_json.证件种类	证件种类	23	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
178	12	证件号	SCALAR	X京房权证海字第076442号	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.57935+00	raw_json.证件号	证件号	24	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
179	12	房屋共有情况	SCALAR	按份共有	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.57942+00	raw_json.房屋共有情况	房屋共有情况	25	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
180	12	房屋结构	SCALAR	住宅	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-09 17:02:02.579492+00	raw_json.房屋结构	房屋结构	26	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
215	14	地号	SCALAR		\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.43213+00	raw_json.土地状况.地号	地号	30	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
216	14	土地使用权取得方式	SCALAR		\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.432211+00	raw_json.土地状况.土地使用权取得方式	土地使用权取得方式	31	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
217	14	土地使用年限	SCALAR		\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.432279+00	raw_json.土地状况.土地使用年限	土地使用年限	32	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
225	16	总层数	SCALAR	3(-1)	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:25:09.586766+00	raw_json.房屋状况.总层数	总层数	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
226	16	建筑面积(m²)	SCALAR	360.50	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:25:09.58697+00	raw_json.房屋状况.建筑面积(m²)	建筑面积(m²)	1	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
227	16	套内建筑面积(m²)	SCALAR	343.64	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:25:09.587081+00	raw_json.房屋状况.套内建筑面积(m²)	套内建筑面积(m²)	2	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
228	16	其他	SCALAR		\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:25:09.587152+00	raw_json.房屋状况.其他	其他	3	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
229	16	地号	SCALAR		\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:25:09.587233+00	raw_json.土地状况.地号	地号	4	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
230	16	土地使用权取得方式	SCALAR		\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:25:09.587316+00	raw_json.土地状况.土地使用权取得方式	土地使用权取得方式	5	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
231	16	土地使用年限	SCALAR		\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:25:09.587383+00	raw_json.土地状况.土地使用年限	土地使用年限	6	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
232	17	field_name	TABLE	房屋所有权人	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.491563+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
233	17	field_value	TABLE	X京房权证海字第076442号	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.491776+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
234	17	field_name	TABLE	共有情况	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.491865+00	fields[1].field_name	field_name	2	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
235	17	field_value	TABLE	按份共有	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.491934+00	fields[1].field_value	field_value	3	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
236	17	field_name	TABLE	房屋坐落	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.492001+00	fields[2].field_name	field_name	4	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
245	17	共有情况	SCALAR	按份共有	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.492615+00	raw_json.共有情况	共有情况	13	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
218	15	总层数	SCALAR	3(-1)	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:22:31.449395+00	raw_json.房屋状况.总层数	总层数	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
219	15	建筑面积(m²)	SCALAR	360.50	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:22:31.449729+00	raw_json.房屋状况.建筑面积(m²)	建筑面积(m²)	1	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
220	15	套内建筑面积(m²)	SCALAR	343.64	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:22:31.449813+00	raw_json.房屋状况.套内建筑面积(m²)	套内建筑面积(m²)	2	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
221	15	其他	SCALAR		\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:22:31.449884+00	raw_json.房屋状况.其他	其他	3	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
222	15	地号	SCALAR		\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:22:31.449954+00	raw_json.土地状况.地号	地号	4	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
223	15	土地使用权取得方式	SCALAR		\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:22:31.450022+00	raw_json.土地状况.土地使用权取得方式	土地使用权取得方式	5	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
224	15	土地使用年限	SCALAR		\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:22:31.450089+00	raw_json.土地状况.土地使用年限	土地使用年限	6	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
237	17	field_value	TABLE	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.492066+00	fields[2].field_value	field_value	5	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
238	17	field_name	TABLE	登记时间	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.492134+00	fields[3].field_name	field_name	6	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
239	17	field_value	TABLE	2009-03-30	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.492199+00	fields[3].field_value	field_value	7	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
240	17	field_name	TABLE	房屋性质	\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.492264+00	fields[4].field_name	field_name	8	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
241	17	field_value	TABLE		\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.492354+00	fields[4].field_value	field_value	9	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
242	17	field_name	TABLE	规划用途	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.492419+00	fields[5].field_name	field_name	10	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
243	17	field_value	TABLE	住宅	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.492482+00	fields[5].field_value	field_value	11	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
244	17	房屋所有权人	SCALAR	X京房权证海字第076442号	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.492551+00	raw_json.房屋所有权人	房屋所有权人	12	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
1	1	contract_no	SCALAR	BDC20240300001	0.95	{"x": 0.1, "y": 0.2, "page": 1, "width": 0.3, "height": 0.05}	1	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-04-24 14:08:21.637709+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
2	2	contract_date	SCALAR	2024-03-15	0.92	{"x": 0.1, "y": 0.3, "page": 1, "width": 0.2, "height": 0.05}	1	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-04-24 14:08:21.637709+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
3	3	name	SCALAR	张三	0.98	{"x": 0.2, "y": 0.15, "page": 1, "width": 0.15, "height": 0.04}	1	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-04-24 14:08:21.637709+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
4	4	field_name	SCALAR	房屋所有权人	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.592739+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
5	5	field_name	SCALAR	房屋所有权人	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.598154+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
6	5	field_value	SCALAR	X京房权证海字第076442号	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.598265+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
7	4	field_value	SCALAR	X京房权证海字第076442号	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.59288+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
8	5	field_name	SCALAR	共有情况	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.598319+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
9	4	field_name	SCALAR	共有情况	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.592953+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
10	5	field_value	SCALAR	按份共有	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.598369+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
11	4	field_value	SCALAR	按份共有	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.593018+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
12	5	field_name	SCALAR	房屋坐落	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.598414+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
13	4	field_name	SCALAR	房屋坐落	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.593066+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
14	5	field_value	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.598459+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
15	4	field_value	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.593132+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
16	5	field_name	SCALAR	登记时间	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.598504+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
17	4	field_name	SCALAR	登记时间	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.593189+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
18	5	field_value	SCALAR	2009-03-30	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.598549+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
19	4	field_value	SCALAR	2009-03-30	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.593242+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
20	5	field_name	SCALAR	坐落	\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.598597+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
21	4	field_name	SCALAR	坐落	\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.593288+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
22	5	field_value	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.598643+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
23	4	field_value	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.593334+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
24	5	field_name	SCALAR	房屋共有情况	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.598689+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
25	4	field_name	SCALAR	房屋共有情况	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.5934+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
26	5	field_value	SCALAR	按份共有	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.598738+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
27	4	field_value	SCALAR	按份共有	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.593447+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
28	5	field_name	SCALAR	规划用途	\N	null	\N	fields	6	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.598783+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
29	4	field_name	SCALAR	规划用途	\N	null	\N	fields	6	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.593495+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
30	5	field_value	SCALAR	住宅	\N	null	\N	fields	6	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.598843+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
31	4	field_value	SCALAR	住宅	\N	null	\N	fields	6	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.593538+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
32	5	房屋所有权人	SCALAR	X京房权证海字第076442号	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.598888+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
33	4	房屋所有权人	SCALAR	X京房权证海字第076442号	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.593582+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
34	5	共有情况	SCALAR	按份共有	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.598933+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
35	4	共有情况	SCALAR	按份共有	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.593642+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
36	4	房屋坐落	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.593686+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
37	4	登记时间	SCALAR	2009-03-30	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.593733+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
38	4	坐落	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.593777+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
39	4	房屋共有情况	SCALAR	按份共有	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.593821+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
40	4	规划用途	SCALAR	住宅	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.593878+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
41	5	房屋坐落	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.599009+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
42	5	登记时间	SCALAR	2009-03-30	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.599057+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
43	5	坐落	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.599148+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
44	5	房屋共有情况	SCALAR	按份共有	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.599209+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
45	5	规划用途	SCALAR	住宅	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:37:18.599268+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
46	6	field_name	SCALAR	房屋所有权人	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.298046+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
47	6	field_value	SCALAR	X京房权证海字第076442号	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.29835+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
48	6	field_name	SCALAR	共有情况	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.298416+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
49	6	field_value	SCALAR	按份共有	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.298474+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
50	6	field_name	SCALAR	房屋坐落	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.298552+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
51	6	field_value	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.298609+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
52	6	field_name	SCALAR	登记时间	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.298657+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
53	6	field_value	SCALAR	2009-03-30	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.298725+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
54	6	field_name	SCALAR	坐落	\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.298778+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
55	6	field_value	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.298828+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
56	6	field_name	SCALAR	房屋共有情况	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.298879+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
57	6	field_value	SCALAR	按份共有	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.298925+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
58	6	field_name	SCALAR	规划用途	\N	null	\N	fields	6	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.298976+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
59	6	field_value	SCALAR	住宅	\N	null	\N	fields	6	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.299023+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
60	6	房屋所有权人	SCALAR	X京房权证海字第076442号	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.29907+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
61	6	共有情况	SCALAR	按份共有	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.299116+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
62	6	房屋坐落	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.299334+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
63	6	登记时间	SCALAR	2009-03-30	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.299395+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
64	6	坐落	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.299448+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
65	6	房屋共有情况	SCALAR	按份共有	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.299497+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
66	6	规划用途	SCALAR	住宅	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:45:10.299574+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
67	7	field_name	SCALAR	房屋所有权人	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.301867+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
68	7	field_value	SCALAR	X京房权证海字第076442号	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.30212+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
69	7	field_name	SCALAR	共有情况	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.302177+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
70	7	field_value	SCALAR	按份共有	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.302257+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
71	7	field_name	SCALAR	房屋坐落	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.302304+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
72	7	field_value	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.302349+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
73	7	field_name	SCALAR	登记时间	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.302393+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
74	7	field_value	SCALAR	2009-03-30	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.302437+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
75	7	field_name	SCALAR	坐落	\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.302487+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
76	7	field_value	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.302541+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
77	7	field_name	SCALAR	房屋共有情况	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.302619+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
78	7	field_value	SCALAR	按份共有	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.302663+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
79	7	field_name	SCALAR	规划用途	\N	null	\N	fields	6	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.302707+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
80	7	field_value	SCALAR	住宅	\N	null	\N	fields	6	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.30275+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
81	7	房屋所有权人	SCALAR	X京房权证海字第076442号	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.302796+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
82	7	共有情况	SCALAR	按份共有	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.302839+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
83	7	房屋坐落	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.302882+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
84	7	登记时间	SCALAR	2009-03-30	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.302989+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
85	7	坐落	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.303314+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
86	7	房屋共有情况	SCALAR	按份共有	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.303433+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
87	7	规划用途	SCALAR	住宅	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:30.303491+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
88	8	field_name	SCALAR	房屋所有权人	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.769075+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
89	8	field_value	SCALAR	X京房权证海字第076442号	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.769169+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
90	8	field_name	SCALAR	共有情况	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.769222+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
91	8	field_value	SCALAR	按份共有	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.769277+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
92	8	field_name	SCALAR	房屋坐落	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.769326+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
93	8	field_value	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.769769+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
94	8	field_name	SCALAR	登记时间	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.770084+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
95	8	field_value	SCALAR	2009-03-30	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.77045+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
96	8	field_name	SCALAR	坐落	\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.775863+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
97	8	field_value	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.775947+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
98	8	field_name	SCALAR	房屋共有情况	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.77601+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
99	8	field_value	SCALAR	按份共有	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.776073+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
100	8	field_name	SCALAR	规划用途	\N	null	\N	fields	6	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.776119+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
101	8	field_value	SCALAR	住宅	\N	null	\N	fields	6	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.776166+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
102	8	房屋所有权人	SCALAR	X京房权证海字第076442号	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.77621+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
103	8	共有情况	SCALAR	按份共有	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.776275+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
104	8	房屋坐落	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.776327+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
105	8	登记时间	SCALAR	2009-03-30	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.776371+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
106	8	坐落	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.776415+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
107	8	房屋共有情况	SCALAR	按份共有	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.776459+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
108	8	规划用途	SCALAR	住宅	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:49.776518+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
109	9	field_name	SCALAR	房屋所有权人	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.997201+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
110	9	field_value	SCALAR	X京房权证海字第076442号	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.997343+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
111	9	field_name	SCALAR	共有情况	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.997398+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
112	9	field_value	SCALAR	按份共有	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.997444+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
113	9	field_name	SCALAR	房屋坐落	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.997488+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
114	9	field_value	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.99753+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
115	9	field_name	SCALAR	登记时间	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.997574+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
116	9	field_value	SCALAR	2009-03-30	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.997616+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
117	9	field_name	SCALAR	坐落	\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.99766+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
118	9	field_value	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.997722+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
119	9	field_name	SCALAR	房屋共有情况	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.997792+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
120	9	field_value	SCALAR	按份共有	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.997851+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
121	9	field_name	SCALAR	规划用途	\N	null	\N	fields	6	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.997895+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
122	9	field_value	SCALAR	住宅	\N	null	\N	fields	6	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.997938+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
123	9	房屋所有权人	SCALAR	X京房权证海字第076442号	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.99798+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
124	9	共有情况	SCALAR	按份共有	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.998023+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
125	9	房屋坐落	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.998067+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
126	9	登记时间	SCALAR	2009-03-30	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.998135+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
127	9	坐落	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.998198+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
128	9	房屋共有情况	SCALAR	按份共有	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.998241+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
129	9	规划用途	SCALAR	住宅	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:07.9983+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
130	10	field_name	SCALAR	房屋所有权人	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.601525+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
131	10	field_value	SCALAR	X京房权证海字第076442号	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.601679+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
132	10	field_name	SCALAR	共有情况	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.601739+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
133	10	field_value	SCALAR	按份共有	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.601796+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
134	10	field_name	SCALAR	房屋坐落	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.601855+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
135	10	field_value	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.601935+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
136	10	field_name	SCALAR	登记时间	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.601988+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
137	10	field_value	SCALAR	2009-03-30	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.602036+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
138	10	field_name	SCALAR	坐落	\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.602083+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
139	10	field_value	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.602128+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
140	10	field_name	SCALAR	房屋共有情况	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.602174+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
141	10	field_value	SCALAR	按份共有	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.602223+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
142	10	field_name	SCALAR	规划用途	\N	null	\N	fields	6	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.602269+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
143	10	field_value	SCALAR	住宅	\N	null	\N	fields	6	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.602314+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
144	10	房屋所有权人	SCALAR	X京房权证海字第076442号	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.60236+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
145	10	共有情况	SCALAR	按份共有	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.602407+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
146	10	房屋坐落	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.602453+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
147	10	登记时间	SCALAR	2009-03-30	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.602499+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
148	10	坐落	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.602543+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
149	10	房屋共有情况	SCALAR	按份共有	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.602588+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
150	10	规划用途	SCALAR	住宅	\N	null	\N	raw_json	0	pending	\N	\N	\N	\N	\N	\N	2026-05-08 16:46:06.602729+00	\N	\N	0	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
185	14	field_name	TABLE	房屋所有权人	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.429686+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
186	14	field_value	TABLE	X京房权证海字第076442号	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.429928+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
187	14	field_name	TABLE	共有情况	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.430012+00	fields[1].field_name	field_name	2	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
188	14	field_value	TABLE	按份共有	\N	null	\N	fields	1	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.430091+00	fields[1].field_value	field_value	3	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
189	14	field_name	TABLE	房屋坐落	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.4302+00	fields[2].field_name	field_name	4	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
190	14	field_value	TABLE	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	fields	2	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.430289+00	fields[2].field_value	field_value	5	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
191	14	field_name	TABLE	登记时间	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.430363+00	fields[3].field_name	field_name	6	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
192	14	field_value	TABLE	2009-03-30	\N	null	\N	fields	3	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.430448+00	fields[3].field_value	field_value	7	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
193	14	field_name	TABLE	坐落	\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.430524+00	fields[4].field_name	field_name	8	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
194	14	field_value	TABLE	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	fields	4	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.430594+00	fields[4].field_value	field_value	9	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
195	14	field_name	TABLE	房屋共有情况	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.430664+00	fields[5].field_name	field_name	10	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
196	14	field_value	TABLE	按份共有	\N	null	\N	fields	5	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.430734+00	fields[5].field_value	field_value	11	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
197	14	field_name	TABLE	总层数	\N	null	\N	fields	6	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.430803+00	fields[6].field_name	field_name	12	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
198	14	field_value	TABLE	3(-1)	\N	null	\N	fields	6	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.430874+00	fields[6].field_value	field_value	13	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
199	14	field_name	TABLE	建筑面积	\N	null	\N	fields	7	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.430945+00	fields[7].field_name	field_name	14	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
200	14	field_value	TABLE	360.50	\N	null	\N	fields	7	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.431014+00	fields[7].field_value	field_value	15	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
201	14	field_name	TABLE	套内建筑面积	\N	null	\N	fields	8	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.431083+00	fields[8].field_name	field_name	16	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
202	14	field_value	TABLE	343.64	\N	null	\N	fields	8	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.431154+00	fields[8].field_value	field_value	17	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
203	14	field_name	TABLE	其他	\N	null	\N	fields	9	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.431245+00	fields[9].field_name	field_name	18	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
204	14	field_value	TABLE		\N	null	\N	fields	9	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.431351+00	fields[9].field_value	field_value	19	array_item	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
205	14	房屋所有权人	SCALAR	X京房权证海字第076442号	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.431419+00	raw_json.房屋所有权人	房屋所有权人	20	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
206	14	共有情况	SCALAR	按份共有	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.431487+00	raw_json.共有情况	共有情况	21	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
207	14	房屋坐落	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.431556+00	raw_json.房屋坐落	房屋坐落	22	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
208	14	登记时间	SCALAR	2009-03-30	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.431623+00	raw_json.登记时间	登记时间	23	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
209	14	坐落	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:54.431693+00	raw_json.坐落	坐落	24	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
246	17	房屋坐落	SCALAR	海淀区清琴麓苑168号楼-1至3层101	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.492678+00	raw_json.房屋坐落	房屋坐落	14	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
247	17	登记时间	SCALAR	2009-03-30	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.49274+00	raw_json.登记时间	登记时间	15	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
248	17	房屋性质	SCALAR		\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.492804+00	raw_json.房屋性质	房屋性质	16	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
249	17	规划用途	SCALAR	住宅	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.492881+00	raw_json.规划用途	规划用途	17	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
250	17	总层数	SCALAR	3(-1)	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.492955+00	raw_json.房屋状况.总层数	总层数	18	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
251	17	建筑面积(m²)	SCALAR	360.50	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.493018+00	raw_json.房屋状况.建筑面积(m²)	建筑面积(m²)	19	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
252	17	套内建筑面积(m²)	SCALAR	343.64	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.493084+00	raw_json.房屋状况.套内建筑面积(m²)	套内建筑面积(m²)	20	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
253	17	其他	SCALAR		\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.493148+00	raw_json.房屋状况.其他	其他	21	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
254	17	地号	SCALAR		\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.493219+00	raw_json.土地状况.地号	地号	22	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
255	17	土地使用权取得方式	SCALAR		\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.493314+00	raw_json.土地状况.土地使用权取得方式	土地使用权取得方式	23	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
256	17	土地使用年限	SCALAR		\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:22.493377+00	raw_json.土地状况.土地使用年限	土地使用年限	24	scalar	pending	\N	\N	\N	\N	\N	\N	0	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
181	13	owner_name	SCALAR	张三	0.96	[12, 18, 48, 26]	1	\N	0	pending	uncertain	\N	\N	2026-05-10 09:30:51.544545+00	\N	\N	2026-05-09 18:17:56.054409+00	房屋所有权人	所有权人	1	scalar	pending	uncertain	\N	\N	\N	\N	2026-05-10 09:30:51.544545	1	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
182	13	location	SCALAR	海淀区测试路1号	0.92	[11, 34, 78, 45]	1	\N	0	pending	uncertain	\N	\N	2026-05-10 09:30:51.545096+00	\N	\N	2026-05-09 18:17:56.054409+00	坐落	坐落	2	scalar	pending	uncertain	\N	\N	\N	\N	2026-05-10 09:30:51.545096	1	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
183	13	registration_date	SCALAR	2026-05-10	0.89	[10, 52, 39, 60]	2	\N	0	pending	uncertain	\N	\N	2026-05-10 09:30:51.545062+00	\N	\N	2026-05-09 18:17:56.054409+00	登记时间	登簿时间	1	scalar	pending	uncertain	\N	\N	\N	\N	2026-05-10 09:30:51.545062	1	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
184	13	certificate_no	SCALAR	京(2026)海不动产权第1234567号	0.94	[8, 70, 88, 82]	2	\N	0	pending	uncertain	\N	\N	2026-05-10 09:30:51.54512+00	\N	\N	2026-05-09 18:17:56.054409+00	证号	不动产权证号	2	scalar	pending	uncertain	\N	\N	\N	\N	2026-05-10 09:30:51.54512	1	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
257	18	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:02:11.867544+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
258	18	field_value	TABLE	北京市存量房屋买卖合同\n\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\n\n出卖人 ：马铃\n国籍：中国\n证件类型：居民身份证 证号：110104195203221647\n出生日期：1952年3月22日，性别：女\n通讯地址：北京市东城区安外西河沿12楼2门1107号\n邮政编码：100000 联系电话：15652371256\n\n买受人 ：钱立荣\n国籍：中国\n证件类型：居民身份证 证号：110101196605162032\n出生日期：1966年5月16日，性别：男\n通讯地址：北京市东城区水电东场188号\n邮政编码：100000 联系电话：13520848213\n\n第一条 房屋基本情况\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河\n\nXF781632\nBF——2016——0120 合同编号：XF781632\n\n北京市商品房现房买卖合同\n（商业、办公等非住宅类）\n2014022601801\n\n出卖人：北京华海金宝房地产开发有限公司\n买受人：北京昱置房地产有限公司\n房屋所有权证号：X京房权证东港澳台字第009768号\n房屋坐落：东城区金宝街92号-2层8022\n\n北京市住房和城乡建设委员会\n北京市工商行政管理局\n二〇一六年十二月修订\n\n打印日期：2018年09月18日	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:02:11.867884+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
259	18	text	SCALAR	北京市存量房屋买卖合同\n\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\n\n出卖人 ：马铃\n国籍：中国\n证件类型：居民身份证 证号：110104195203221647\n出生日期：1952年3月22日，性别：女\n通讯地址：北京市东城区安外西河沿12楼2门1107号\n邮政编码：100000 联系电话：15652371256\n\n买受人 ：钱立荣\n国籍：中国\n证件类型：居民身份证 证号：110101196605162032\n出生日期：1966年5月16日，性别：男\n通讯地址：北京市东城区水电东场188号\n邮政编码：100000 联系电话：13520848213\n\n第一条 房屋基本情况\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河\n\nXF781632\nBF——2016——0120 合同编号：XF781632\n\n北京市商品房现房买卖合同\n（商业、办公等非住宅类）\n2014022601801\n\n出卖人：北京华海金宝房地产开发有限公司\n买受人：北京昱置房地产有限公司\n房屋所有权证号：X京房权证东港澳台字第009768号\n房屋坐落：东城区金宝街92号-2层8022\n\n北京市住房和城乡建设委员会\n北京市工商行政管理局\n二〇一六年十二月修订\n\n打印日期：2018年09月18日	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:02:11.867971+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
260	19	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:02:25.28171+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
269	22	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:03:36.872493+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
273	23	field_value	TABLE	房地产交易与权属登记审批与发证表\n\n受理编号：2004005698\n\n申请人 王海燕\n申请事项 夫妻更名 联系电话 88392768\n案件 海淀区甘家口28号楼\n\n初审意见 同意办理。\n\n受理/初审人员 金鑫 受理/初审日期 2004-10-21\n\n审核意见\n\n审核人员 审核日期\n\n权证种类 产权证 权利人 王海燕 权证号码 京房海私更字第0001942号\n\n权证种类 权利人 权证号码\n\n制证人/发证人 赵剑虹 制证日期 2004-10-21\n\n领证人签字 王海燕 领证日期 2004-10-21\n\n备注 证书编号：02267939\n\n业务编号：3446980 受理编号：10365321 受理时间：2008-10-07\n\n权证类别 权证号 持证人\n所有权证 X京房权证海字第057473号 陈明\n发证人 邓素花\n领证人\n领证日期 2008年10月7日	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:03:44.825852+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
261	19	field_value	TABLE	北京市存量房屋买卖合同\n\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\n\n出卖人：马铃\n国籍：中国\n证件类型：居民身份证 证号：110104195203221647\n出生日期：1952年3月22日，性别：女\n通讯地址：北京市东城区安外西河沿12楼2门1107号\n邮政编码：100000 联系电话：15652371256\n\n买受人：钱立荣\n国籍：中国\n证件类型：居民身份证 证号：110101196605162032\n出生日期：1966年5月16日，性别：男\n通讯地址：北京市东城区水电东场188号\n邮政编码：100000 联系电话：13520848213\n\n第一条 房屋基本情况\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:02:25.281837+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
262	19	text	SCALAR	北京市存量房屋买卖合同\n\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\n\n出卖人：马铃\n国籍：中国\n证件类型：居民身份证 证号：110104195203221647\n出生日期：1952年3月22日，性别：女\n通讯地址：北京市东城区安外西河沿12楼2门1107号\n邮政编码：100000 联系电话：15652371256\n\n买受人：钱立荣\n国籍：中国\n证件类型：居民身份证 证号：110101196605162032\n出生日期：1966年5月16日，性别：男\n通讯地址：北京市东城区水电东场188号\n邮政编码：100000 联系电话：13520848213\n\n第一条 房屋基本情况\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:02:25.281918+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
263	20	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:02:45.546238+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
264	20	field_value	TABLE	北京市房屋登记表（楼房）\n\n共2页第1页\n测绘日期2001年8月3日\n\n座落 海淀区阜成路北6号楼\n产权人 陈颖\n房屋用途 住宅\n楼房基地面积(m²)\n另有院落(m²)\n\n楼号或幢号 层楼 部位及房号 结构建成年份(代) 间数 建筑面积(m²) 使用面积(m²) 备注\n6号 5 1 34门1层1号砖混 1963 55.85 2.64 39.92\n本页小计 55.85 2.64 39.92\n总计 55.85 2.64 39.92\n\n附记：另有号房 间建筑面积 m²与邻户共有共用不在以上间数以内。\n\n备注 K=1.333\n\n测绘日期 2001年10月15日\n填表人：杨友保\n检查人：王德浩\n北京市房地产勘察测绘所	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:02:45.547628+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
265	20	text	SCALAR	北京市房屋登记表（楼房）\n\n共2页第1页\n测绘日期2001年8月3日\n\n座落 海淀区阜成路北6号楼\n产权人 陈颖\n房屋用途 住宅\n楼房基地面积(m²)\n另有院落(m²)\n\n楼号或幢号 层楼 部位及房号 结构建成年份(代) 间数 建筑面积(m²) 使用面积(m²) 备注\n6号 5 1 34门1层1号砖混 1963 55.85 2.64 39.92\n本页小计 55.85 2.64 39.92\n总计 55.85 2.64 39.92\n\n附记：另有号房 间建筑面积 m²与邻户共有共用不在以上间数以内。\n\n备注 K=1.333\n\n测绘日期 2001年10月15日\n填表人：杨友保\n检查人：王德浩\n北京市房地产勘察测绘所	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:02:45.547779+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
266	21	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:03:09.106178+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
267	21	field_value	TABLE	房屋所有权转移登记申请书\n\n业务编号：10047327 申请编号：37181768\n\n审查事项注记\n年 月 日 简要注记事项 注记人\n\n所有权证号 海弘成字第216177号 共有权证号\n发证日期 2002年12月10日 领证人 发证人\n\n房屋状况\n楼(幢)号 部位及房号 建筑结构 层数 所在楼层 建筑面积 套内建筑面积 户型或面数 房屋规划用途\n26号楼 1门东909 钢筋混凝土结构 12 9 43 一室一厅 住宅\n\n成交总价 人民币38355元 单价 人民币元/建筑平米 汇率 1 契税额 契税单据号 购房时间 2012-3-30\n\n权利人角色 权利人名称 权利人性质 份额 证件名称 证件号码 联系方式 联系地址\n转出方 北京市海淀区房屋土地经营管理中心 100% 组织机构代码 76011868-5 68344093 北京市海淀区日家\n转出方案托代理人 付春辉 本市城镇居民 身份证 110224198312140023 68344093 海淀区日家\n转入方 爱爱英 本市城镇居民 身份证 110108195912175443 68345988 日家区日家\n转入方案托代理人 邓逊 本市城镇居民 身份证 110108198305028817 62106630 双榆树东里甲20号\n\n本申请表格所填写内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\n卖房人(转让方)(签字或盖章):\n或代理人(签字或盖章):付春光\n买房人(受让方)(签字或盖章):22外\n申请日期:2011\n\n本页由申请人填写	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:03:09.106339+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
268	21	text	SCALAR	房屋所有权转移登记申请书\n\n业务编号：10047327 申请编号：37181768\n\n审查事项注记\n年 月 日 简要注记事项 注记人\n\n所有权证号 海弘成字第216177号 共有权证号\n发证日期 2002年12月10日 领证人 发证人\n\n房屋状况\n楼(幢)号 部位及房号 建筑结构 层数 所在楼层 建筑面积 套内建筑面积 户型或面数 房屋规划用途\n26号楼 1门东909 钢筋混凝土结构 12 9 43 一室一厅 住宅\n\n成交总价 人民币38355元 单价 人民币元/建筑平米 汇率 1 契税额 契税单据号 购房时间 2012-3-30\n\n权利人角色 权利人名称 权利人性质 份额 证件名称 证件号码 联系方式 联系地址\n转出方 北京市海淀区房屋土地经营管理中心 100% 组织机构代码 76011868-5 68344093 北京市海淀区日家\n转出方案托代理人 付春辉 本市城镇居民 身份证 110224198312140023 68344093 海淀区日家\n转入方 爱爱英 本市城镇居民 身份证 110108195912175443 68345988 日家区日家\n转入方案托代理人 邓逊 本市城镇居民 身份证 110108198305028817 62106630 双榆树东里甲20号\n\n本申请表格所填写内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\n卖房人(转让方)(签字或盖章):\n或代理人(签字或盖章):付春光\n买房人(受让方)(签字或盖章):22外\n申请日期:2011\n\n本页由申请人填写	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:03:09.106421+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
272	23	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:03:44.825689+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
275	24	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:03:53.66531+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
278	25	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:04:02.422449+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
270	22	field_value	TABLE	房屋所有权转移登记申请书\n\n业务编号：8144040\n申请编号：29587171\n\n房屋坐落\n东城区崇文门外大街5号5-2幢14层1616\n图号\nI-2-1-34(3)\n地号\nI-2-1-34(3)\n\n原房屋所有权证号\nX京房权证崇字第023159号\n\n变更内容\n夫妻更名\n\n房屋状况\n幢号\n房号\n结构\n层数\n层数\n用途\n间数或套数\n建筑面积\n2楼\n5单元1505\n钢筋混凝土结构\n16(-2)\n12\n住宅\n住宅\n91.98㎡\n/\n\n成交总价\n人民币1943610元\n单价\n人民币19522元/建筑平方米\n汇率\n1\n契税额\n29154.15\n契税单据号\n(2005)京地税缴电专No1250129号\n购房时间\n2009-4-27\n\n权利人角色\n权利人名称\n权利人性质\n份额\n证件名称\n证件号码\n联系电话\n联系地址\n转出方\n沈白\n100%\n身份证\n110108197604113756\n13910713413\n北京市东城区朝内南小街18号楼9-1501\n\n转入方\n沈白\n共同共有\n身份证\n110108197604113756\n13910713413\n北京市东城区朝内南小街18号楼9-1501\n\n转入方共有人\n高珊\n共同共有\n身份证\n110101198111064562\n13910388077\n北京市东城区朝内南小街18号楼9-1501\n\n本申请表格所填内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\n申请人(盖章或签名):\n代理人(盖章或签名):\n申请日期:\n2009年07月22日\n\n本页由申请人填写	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:03:36.872619+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
271	22	text	SCALAR	房屋所有权转移登记申请书\n\n业务编号：8144040\n申请编号：29587171\n\n房屋坐落\n东城区崇文门外大街5号5-2幢14层1616\n图号\nI-2-1-34(3)\n地号\nI-2-1-34(3)\n\n原房屋所有权证号\nX京房权证崇字第023159号\n\n变更内容\n夫妻更名\n\n房屋状况\n幢号\n房号\n结构\n层数\n层数\n用途\n间数或套数\n建筑面积\n2楼\n5单元1505\n钢筋混凝土结构\n16(-2)\n12\n住宅\n住宅\n91.98㎡\n/\n\n成交总价\n人民币1943610元\n单价\n人民币19522元/建筑平方米\n汇率\n1\n契税额\n29154.15\n契税单据号\n(2005)京地税缴电专No1250129号\n购房时间\n2009-4-27\n\n权利人角色\n权利人名称\n权利人性质\n份额\n证件名称\n证件号码\n联系电话\n联系地址\n转出方\n沈白\n100%\n身份证\n110108197604113756\n13910713413\n北京市东城区朝内南小街18号楼9-1501\n\n转入方\n沈白\n共同共有\n身份证\n110108197604113756\n13910713413\n北京市东城区朝内南小街18号楼9-1501\n\n转入方共有人\n高珊\n共同共有\n身份证\n110101198111064562\n13910388077\n北京市东城区朝内南小街18号楼9-1501\n\n本申请表格所填内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\n申请人(盖章或签名):\n代理人(盖章或签名):\n申请日期:\n2009年07月22日\n\n本页由申请人填写	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:03:36.872701+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
284	27	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:52:13.564444+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
285	27	field_value	TABLE	北京市存量房屋买卖合同\n\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\n\n出卖人：马铃\n国籍：中国\n证件类型：居民身份证 证号：110104195203221647\n出生日期：1952年3月22日，性别：女\n通讯地址：北京市东城区安外西河沿12楼2门1107号\n邮政编码：100000 联系电话：15652371256\n\n买受人：钱立荣\n国籍：中国\n证件类型：居民身份证 证号：110101196605162032\n出生日期：1966年5月16日，性别：男\n通讯地址：北京市东城区水电东场188号\n邮政编码：100000 联系电话：13520848213\n\n第一条 房屋基本情况\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:52:13.564554+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
286	27	text	SCALAR	北京市存量房屋买卖合同\n\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\n\n出卖人：马铃\n国籍：中国\n证件类型：居民身份证 证号：110104195203221647\n出生日期：1952年3月22日，性别：女\n通讯地址：北京市东城区安外西河沿12楼2门1107号\n邮政编码：100000 联系电话：15652371256\n\n买受人：钱立荣\n国籍：中国\n证件类型：居民身份证 证号：110101196605162032\n出生日期：1966年5月16日，性别：男\n通讯地址：北京市东城区水电东场188号\n邮政编码：100000 联系电话：13520848213\n\n第一条 房屋基本情况\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:52:13.564631+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
296	31	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:53:01.525704+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
297	31	field_value	TABLE	房地产交易与权属登记审批与发证表\n\n受理编号：2004005698\n\n申请人 王海燕\n申请事项 夫妻更名 联系电话 88392768\n案件 海淀区甘家口28号楼\n\n初审意见 同意办理。\n\n受理/初审人员 金鑫 受理/初审日期 2004-10-21\n\n审核意见\n\n审核人员 审核日期\n\n权证种类 产权证 权利人 王海燕 权证号码 京房海私更字第0001942号\n\n权证种类 权利人 权证号码\n\n制证人/发证人 赵剑虹 制证日期 2004-10-21\n\n领证人签字 王海燕 领证日期 2004-10-21\n\n备注 证书编号：02267939\n\n业务编号：3446980 受理编号：10365321 受理时间：2008-10-07\n\n权证类别 权证号 持证人\n所有权证 X京房权证海字第057473号 陈明\n发证人 邓素花\n领证人\n领证日期 2008年10月7日	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:53:01.525835+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
298	31	text	SCALAR	房地产交易与权属登记审批与发证表\n\n受理编号：2004005698\n\n申请人 王海燕\n申请事项 夫妻更名 联系电话 88392768\n案件 海淀区甘家口28号楼\n\n初审意见 同意办理。\n\n受理/初审人员 金鑫 受理/初审日期 2004-10-21\n\n审核意见\n\n审核人员 审核日期\n\n权证种类 产权证 权利人 王海燕 权证号码 京房海私更字第0001942号\n\n权证种类 权利人 权证号码\n\n制证人/发证人 赵剑虹 制证日期 2004-10-21\n\n领证人签字 王海燕 领证日期 2004-10-21\n\n备注 证书编号：02267939\n\n业务编号：3446980 受理编号：10365321 受理时间：2008-10-07\n\n权证类别 权证号 持证人\n所有权证 X京房权证海字第057473号 陈明\n发证人 邓素花\n领证人\n领证日期 2008年10月7日	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:53:01.525912+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
305	34	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:06:07.434549+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
311	36	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:06:27.556713+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
274	23	text	SCALAR	房地产交易与权属登记审批与发证表\n\n受理编号：2004005698\n\n申请人 王海燕\n申请事项 夫妻更名 联系电话 88392768\n案件 海淀区甘家口28号楼\n\n初审意见 同意办理。\n\n受理/初审人员 金鑫 受理/初审日期 2004-10-21\n\n审核意见\n\n审核人员 审核日期\n\n权证种类 产权证 权利人 王海燕 权证号码 京房海私更字第0001942号\n\n权证种类 权利人 权证号码\n\n制证人/发证人 赵剑虹 制证日期 2004-10-21\n\n领证人签字 王海燕 领证日期 2004-10-21\n\n备注 证书编号：02267939\n\n业务编号：3446980 受理编号：10365321 受理时间：2008-10-07\n\n权证类别 权证号 持证人\n所有权证 X京房权证海字第057473号 陈明\n发证人 邓素花\n领证人\n领证日期 2008年10月7日	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:03:44.825934+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
287	28	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:52:25.391492+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
288	28	field_value	TABLE	北京市房屋登记表（楼房）\n\n共2页第1页\n测绘日期2001年8月3日\n\n座落 海淀区阜成路北6号楼\n产权人 陈颖\n房屋用途 住宅\n楼房基地面积(m²)\n另有院落(m²)\n\n楼号或幢号 层楼 部位及房号 结构建成年份(代) 间数 建筑面积(m²) 使用面积(m²) 备注\n6号 5 1 34门1层1号砖混 1963 55.85 2.64 39.92\n本页小计 55.85 2.64 39.92\n总计 55.85 2.64 39.92\n\n附记：另有号房 间建筑面积 m²与邻户共有共用不在以上间数以内。\n\n备注 K=1.333\n\n测绘日期：2001年10月15日\n填表人：杨友保\n检查人：王德浩\n北京市房地产勘察测绘所	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:52:25.391603+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
289	28	text	SCALAR	北京市房屋登记表（楼房）\n\n共2页第1页\n测绘日期2001年8月3日\n\n座落 海淀区阜成路北6号楼\n产权人 陈颖\n房屋用途 住宅\n楼房基地面积(m²)\n另有院落(m²)\n\n楼号或幢号 层楼 部位及房号 结构建成年份(代) 间数 建筑面积(m²) 使用面积(m²) 备注\n6号 5 1 34门1层1号砖混 1963 55.85 2.64 39.92\n本页小计 55.85 2.64 39.92\n总计 55.85 2.64 39.92\n\n附记：另有号房 间建筑面积 m²与邻户共有共用不在以上间数以内。\n\n备注 K=1.333\n\n测绘日期：2001年10月15日\n填表人：杨友保\n检查人：王德浩\n北京市房地产勘察测绘所	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:52:25.391691+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
299	32	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:53:08.430993+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
300	32	field_value	TABLE	2.\n\n抵押情况\n被担保债权数额\n(最高债权数额)\n债务履行期限\n(债权确定期间)\n\n抵押物范围\n抵押物面积\n\n地役权情况\n需役地坐落\n需役地不动产单元号\n\n申请登记原因\n新建房屋买卖\n\n申请证书版式\n■单一版 □集成版\n申请分别持证\n■是 □否\n\n备注\n\n本申请人对填写的上述内容及提交的申请材料的真实性负责。如有不实，申请人愿承担法律责任。\n申请人（权利人签章）：\n代理人（签章）：\n2016年12月14日\n申请人（义务人签章）：\n代理人（签章）：\n2016年12月14日\n\n不动产登记审批情况\n(申请人请勿填写)\n\n初审\n审查人：林松\n2016年12月14日\n\n复审\n审查人：王宇涵\n2016年12月29日\n\n核定\n核定人：\n年 月 日\n\n登簿\n登簿人：\n王宇涵\n登簿时间：\n2016.12.29\n\n备注	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:53:08.431093+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
301	32	text	SCALAR	2.\n\n抵押情况\n被担保债权数额\n(最高债权数额)\n债务履行期限\n(债权确定期间)\n\n抵押物范围\n抵押物面积\n\n地役权情况\n需役地坐落\n需役地不动产单元号\n\n申请登记原因\n新建房屋买卖\n\n申请证书版式\n■单一版 □集成版\n申请分别持证\n■是 □否\n\n备注\n\n本申请人对填写的上述内容及提交的申请材料的真实性负责。如有不实，申请人愿承担法律责任。\n申请人（权利人签章）：\n代理人（签章）：\n2016年12月14日\n申请人（义务人签章）：\n代理人（签章）：\n2016年12月14日\n\n不动产登记审批情况\n(申请人请勿填写)\n\n初审\n审查人：林松\n2016年12月14日\n\n复审\n审查人：王宇涵\n2016年12月29日\n\n核定\n核定人：\n年 月 日\n\n登簿\n登簿人：\n王宇涵\n登簿时间：\n2016.12.29\n\n备注	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:53:08.431181+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
308	35	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:06:15.469272+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
309	35	field_value	TABLE	北京市存量房屋买卖合同\n\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\n\n出卖人：马铃\n国籍：中国\n证件类型：居民身份证 证号：110104195203221647\n出生日期：1952年3月22日，性别：女\n通讯地址：北京市东城区安外西河沿12楼2门1107号\n邮政编码：100000 联系电话：15652371256\n\n买受人：钱立荣\n国籍：中国\n证件类型：居民身份证 证号：110101196605162032\n出生日期：1966年5月16日，性别：男\n通讯地址：北京市东城区水电东场188号\n邮政编码：100000 联系电话：13520848213\n\n第一条 房屋基本情况\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:06:15.46939+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
310	35	text	SCALAR	北京市存量房屋买卖合同\n\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\n\n出卖人：马铃\n国籍：中国\n证件类型：居民身份证 证号：110104195203221647\n出生日期：1952年3月22日，性别：女\n通讯地址：北京市东城区安外西河沿12楼2门1107号\n邮政编码：100000 联系电话：15652371256\n\n买受人：钱立荣\n国籍：中国\n证件类型：居民身份证 证号：110101196605162032\n出生日期：1966年5月16日，性别：男\n通讯地址：北京市东城区水电东场188号\n邮政编码：100000 联系电话：13520848213\n\n第一条 房屋基本情况\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:06:15.469468+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
320	39	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:07:04.748221+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
276	24	field_value	TABLE	2.\n\n抵押情况\n被担保债权数额\n(最高债权数额)\n债务履行期限\n(债权确定期间)\n\n抵押物范围\n抵押物面积\n\n地役权情况\n需役地坐落\n需役地不动产单元号\n\n申请登记原因\n新建房屋买卖\n\n申请证书版式\n■单一版 □集成版\n申请分别持证\n■是 □否\n\n备注\n\n本申请人对填写的上述内容及提交的申请材料的真实性负责。如有不实，申请人愿承担法律责任。\n申请人（权利人签章）：\n代理人（签章）：\n2016年12月14日\n申请人（义务人签章）：\n代理人（签章）：\n2016年12月14日\n\n不动产登记审批情况\n(申请人请勿填写)\n\n初审\n审查人：林松\n2016年12月14日\n\n复审\n审查人：王宇浩\n2016年12月29日\n\n核定\n核定人：\n年 月 日\n\n登簿\n登簿人：\n王宇浩\n登簿时间：\n2016.12.29\n\n备注	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:03:53.665569+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
277	24	text	SCALAR	2.\n\n抵押情况\n被担保债权数额\n(最高债权数额)\n债务履行期限\n(债权确定期间)\n\n抵押物范围\n抵押物面积\n\n地役权情况\n需役地坐落\n需役地不动产单元号\n\n申请登记原因\n新建房屋买卖\n\n申请证书版式\n■单一版 □集成版\n申请分别持证\n■是 □否\n\n备注\n\n本申请人对填写的上述内容及提交的申请材料的真实性负责。如有不实，申请人愿承担法律责任。\n申请人（权利人签章）：\n代理人（签章）：\n2016年12月14日\n申请人（义务人签章）：\n代理人（签章）：\n2016年12月14日\n\n不动产登记审批情况\n(申请人请勿填写)\n\n初审\n审查人：林松\n2016年12月14日\n\n复审\n审查人：王宇浩\n2016年12月29日\n\n核定\n核定人：\n年 月 日\n\n登簿\n登簿人：\n王宇浩\n登簿时间：\n2016.12.29\n\n备注	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:03:53.665678+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
290	29	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:52:38.930228+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
291	29	field_value	TABLE	房屋所有权转移登记申请书\n\n业务编号：10047327 申请编号：37181768\n\n审查事项注记\n年 月 日 简要注记事项 注记人\n\n所有权证号 海弘成字第216177号 共有权证号\n发证日期 2002年12月10日 领证人 发证人\n\n房屋状况\n楼(幢)号 部位及房号 建筑结构 层数 所在楼层 建筑面积 套内建筑面积 户型或面数 房屋规划用途\n26号楼 1门东909 钢筋混凝土结构 12 9 43 一室一厅 住宅\n\n成交总价 人民币38355元 单价 人民币元/建筑平米 汇率 1 契税额 契税单据号 购房时间 2012-3-30\n\n权利人角色 权利人名称 权利人性质 份额 证件名称 证件号码 联系方式 联系地址\n转出方 北京市海淀区房屋土地经营管理中心 100% 组织机构代码 76011868-5 68344093 北京市海淀区日家\n转出方案托代理人 付春辉 本市城镇居民 身份证 110224198312140023 68344093 海淀区日家\n转入方 爱爱英 本市城镇居民 身份证 110108195912175443 68345988 日家区日家\n转入方案托代理人 邓逊 本市城镇居民 身份证 110108198305028817 62106630 双榆树东里甲20号\n\n本申请表格所填写内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\n卖房人(转让方)(签字或盖章):\n或代理人(签字或盖章):付春光\n买房人(受让方)(签字或盖章):22孙\n申请日期:2011\n\n本页由申请人填写	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:52:38.930335+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
292	29	text	SCALAR	房屋所有权转移登记申请书\n\n业务编号：10047327 申请编号：37181768\n\n审查事项注记\n年 月 日 简要注记事项 注记人\n\n所有权证号 海弘成字第216177号 共有权证号\n发证日期 2002年12月10日 领证人 发证人\n\n房屋状况\n楼(幢)号 部位及房号 建筑结构 层数 所在楼层 建筑面积 套内建筑面积 户型或面数 房屋规划用途\n26号楼 1门东909 钢筋混凝土结构 12 9 43 一室一厅 住宅\n\n成交总价 人民币38355元 单价 人民币元/建筑平米 汇率 1 契税额 契税单据号 购房时间 2012-3-30\n\n权利人角色 权利人名称 权利人性质 份额 证件名称 证件号码 联系方式 联系地址\n转出方 北京市海淀区房屋土地经营管理中心 100% 组织机构代码 76011868-5 68344093 北京市海淀区日家\n转出方案托代理人 付春辉 本市城镇居民 身份证 110224198312140023 68344093 海淀区日家\n转入方 爱爱英 本市城镇居民 身份证 110108195912175443 68345988 日家区日家\n转入方案托代理人 邓逊 本市城镇居民 身份证 110108198305028817 62106630 双榆树东里甲20号\n\n本申请表格所填写内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\n卖房人(转让方)(签字或盖章):\n或代理人(签字或盖章):付春光\n买房人(受让方)(签字或盖章):22孙\n申请日期:2011\n\n本页由申请人填写	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:52:38.93041+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
302	33	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:53:14.815241+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
303	33	field_value	TABLE	北京市不动产登记受理通知书\n\n业务类型\n转移登记\n业务编号\n2016101906950\n\n业务细类\n赠与\n\n申请人(权利人)\n张秀请\n申请人(义务人)\n张希贤\n\n代理人\n代理人\n\n坐落\n海淀区甘家口19号楼6层6-06\n\n权属证书(登记证明)号\nX京房权证海字第416062号\n登记费\n80\n\n申请材料\n\n序号\n材料名称\n证件类型\n\n1\n不动产登记申请书\n原件\n\n2\n申请人身份证明\n复印件\n\n3\n不动产权权利证书\n原件\n\n4\n赠与合同\n原件\n\n5\n契检案或成交枪凭证\n复印件\n\n6\n婚姻关系证明\n复印件\n\n7\n家庭成员情况申报表\n原件\n\n8\n户口簿\n复印件\n\n申请人(权利人)或代理人\n王秀请\n申请人(义务人)或代理人\n张希贤\n\n受理人(签字)\n王秀请\n受理日期\n2016-10-19\n\n以下内容有领证人在领证时填写\n\n证书证明类别\n权属证书(登记证明)号\n领证人(签字)\n领证人(签字)\n联系方式\n领证时间\n发证人\n\n王秀请\n13520224082\n2016.10.19\n\n北京市不动产登记受理通知书\n\n不用回号，65号窗口至8号窗口缴费 刷卡缴费 57号窗口至60窗口领证。	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:53:14.815412+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
304	33	text	SCALAR	北京市不动产登记受理通知书\n\n业务类型\n转移登记\n业务编号\n2016101906950\n\n业务细类\n赠与\n\n申请人(权利人)\n张秀请\n申请人(义务人)\n张希贤\n\n代理人\n代理人\n\n坐落\n海淀区甘家口19号楼6层6-06\n\n权属证书(登记证明)号\nX京房权证海字第416062号\n登记费\n80\n\n申请材料\n\n序号\n材料名称\n证件类型\n\n1\n不动产登记申请书\n原件\n\n2\n申请人身份证明\n复印件\n\n3\n不动产权权利证书\n原件\n\n4\n赠与合同\n原件\n\n5\n契检案或成交枪凭证\n复印件\n\n6\n婚姻关系证明\n复印件\n\n7\n家庭成员情况申报表\n原件\n\n8\n户口簿\n复印件\n\n申请人(权利人)或代理人\n王秀请\n申请人(义务人)或代理人\n张希贤\n\n受理人(签字)\n王秀请\n受理日期\n2016-10-19\n\n以下内容有领证人在领证时填写\n\n证书证明类别\n权属证书(登记证明)号\n领证人(签字)\n领证人(签字)\n联系方式\n领证时间\n发证人\n\n王秀请\n13520224082\n2016.10.19\n\n北京市不动产登记受理通知书\n\n不用回号，65号窗口至8号窗口缴费 刷卡缴费 57号窗口至60窗口领证。	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:53:14.815543+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
279	25	field_value	TABLE	北京市不动产登记受理通知书\n\n业务类型\n转移登记\n业务编号\n2016101906950\n\n业务细类\n赠与\n\n申请人(权利人)\n张秀请\n申请人(义务人)\n张希贤\n\n代理人\n代理人\n\n坐落\n海淀区甘家口19号楼6层6-06\n\n权属证书(登记证明)号\nX京房权证海字第416062号\n登记费\n80\n\n申请材料\n\n序号\n材料名称\n证件类型\n\n1\n不动产登记申请书\n原件\n\n2\n申请人身份证明\n复印件\n\n3\n不动产权权利证书\n原件\n\n4\n赠与合同\n原件\n\n5\n契检案或成交枪凭证\n复印件\n\n6\n婚姻关系证明\n复印件\n\n7\n家庭成员情况申报表\n原件\n\n8\n户口簿\n复印件\n\n申请人(权利人)或代理人\n王秀请\n申请人(义务人)或代理人\n张希贤\n\n受理人(签字)\n王秀请\n受理日期\n2016-10-19\n\n以下内容有领证人在领证时填写\n\n证书证明类别\n权属证书(登记证明)号\n领证人(签字)\n领证人(签字)\n联系方式\n领证时间\n发证人\n\n王秀请\n13520224082\n2016.10.19\n\n北京市不动产登记受理通知书\n\n不用回号，65号窗口至8号窗口缴费 刷卡缴费 57号窗口至60窗口领证。	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:04:02.422571+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
280	25	text	SCALAR	北京市不动产登记受理通知书\n\n业务类型\n转移登记\n业务编号\n2016101906950\n\n业务细类\n赠与\n\n申请人(权利人)\n张秀请\n申请人(义务人)\n张希贤\n\n代理人\n代理人\n\n坐落\n海淀区甘家口19号楼6层6-06\n\n权属证书(登记证明)号\nX京房权证海字第416062号\n登记费\n80\n\n申请材料\n\n序号\n材料名称\n证件类型\n\n1\n不动产登记申请书\n原件\n\n2\n申请人身份证明\n复印件\n\n3\n不动产权权利证书\n原件\n\n4\n赠与合同\n原件\n\n5\n契检案或成交枪凭证\n复印件\n\n6\n婚姻关系证明\n复印件\n\n7\n家庭成员情况申报表\n原件\n\n8\n户口簿\n复印件\n\n申请人(权利人)或代理人\n王秀请\n申请人(义务人)或代理人\n张希贤\n\n受理人(签字)\n王秀请\n受理日期\n2016-10-19\n\n以下内容有领证人在领证时填写\n\n证书证明类别\n权属证书(登记证明)号\n领证人(签字)\n领证人(签字)\n联系方式\n领证时间\n发证人\n\n王秀请\n13520224082\n2016.10.19\n\n北京市不动产登记受理通知书\n\n不用回号，65号窗口至8号窗口缴费 刷卡缴费 57号窗口至60窗口领证。	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 01:04:02.422651+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
281	26	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:52:05.846371+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
282	26	field_value	TABLE	北京市存量房屋买卖合同\n\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\n\n出卖人 ：马铃\n国籍：中国\n证件类型：居民身份证 证号：110104195203221647\n出生日期：1952年3月22日，性别：女\n通讯地址：北京市东城区安外西河沿12楼2门1107号\n邮政编码：100000 联系电话：15652371256\n\n买受人 ：钱立荣\n国籍：中国\n证件类型：居民身份证 证号：110101196605162032\n出生日期：1966年5月16日，性别：男\n通讯地址：北京市东城区水电东场188号\n邮政编码：100000 联系电话：13520848213\n\n第一条 房屋基本情况\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河\n\nXF781632\nBF——2016——0120 合同编号：XF781632\n\n北京市商品房现房买卖合同\n（商业、办公等非住宅类）\n2014022601801\n\n出卖人：北京华海金宝房地产开发有限公司\n买受人：北京昱置房地产有限公司\n房屋所有权证号：X京房权证东港澳台字第009768号\n房屋坐落：东城区金宝街92号-2层8022\n\n北京市住房和城乡建设委员会\n北京市工商行政管理局\n二〇一六年十二月修订\n\n打印日期：2018年09月18日	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:52:05.846586+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
283	26	text	SCALAR	北京市存量房屋买卖合同\n\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\n\n出卖人 ：马铃\n国籍：中国\n证件类型：居民身份证 证号：110104195203221647\n出生日期：1952年3月22日，性别：女\n通讯地址：北京市东城区安外西河沿12楼2门1107号\n邮政编码：100000 联系电话：15652371256\n\n买受人 ：钱立荣\n国籍：中国\n证件类型：居民身份证 证号：110101196605162032\n出生日期：1966年5月16日，性别：男\n通讯地址：北京市东城区水电东场188号\n邮政编码：100000 联系电话：13520848213\n\n第一条 房屋基本情况\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河\n\nXF781632\nBF——2016——0120 合同编号：XF781632\n\n北京市商品房现房买卖合同\n（商业、办公等非住宅类）\n2014022601801\n\n出卖人：北京华海金宝房地产开发有限公司\n买受人：北京昱置房地产有限公司\n房屋所有权证号：X京房权证东港澳台字第009768号\n房屋坐落：东城区金宝街92号-2层8022\n\n北京市住房和城乡建设委员会\n北京市工商行政管理局\n二〇一六年十二月修订\n\n打印日期：2018年09月18日	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:52:05.846667+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
293	30	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:52:55.456334+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
294	30	field_value	TABLE	房屋所有权转移登记申请书\n\n业务编号：8144040\n申请编号：29587171\n\n房屋坐落\n东城区崇文门外大街5号5-2幢14层1616\n图号\nI-2-1-34(3)\n地号\nI-2-1-34(3)\n\n原房屋所有权证号\nX京房权证崇字第023159号\n\n变更内容\n夫妻更名\n\n房屋状况\n幢号\n房号\n结构\n层数\n层数\n用途\n间数或套数\n建筑面积\n2楼\n5单元1505\n钢筋混凝土结构\n16(-2)\n12\n住宅\n住宅\n91.98㎡\n/\n\n成交总价\n人民币1943610元\n单价\n人民币19522元/建筑平方米\n汇率\n1\n契税额\n29154.15\n契税单据号\n(2005)京地税缴电专No1250129号\n购房时间\n2009-4-27\n\n权利人角色\n权利人名称\n权利人性质\n份额\n证件名称\n证件号码\n联系电话\n联系地址\n转出方\n沈白\n100%\n身份证\n110108197604113756\n13910713413\n北京市东城区朝内南小街18号楼9-1501\n\n转入方\n沈白\n共同共有\n身份证\n110108197604113756\n13910713413\n北京市东城区朝内南小街18号楼9-1501\n\n转入方共有人\n高珊\n共同共有\n身份证\n110101198111064562\n13910388077\n北京市东城区朝内南小街18号楼9-1501\n\n本申请表格所填内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\n申请人(盖章或签名):\n代理人(盖章或签名):\n申请日期:\n2009年07月22日\n\n本页由申请人填写	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:52:55.456451+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
295	30	text	SCALAR	房屋所有权转移登记申请书\n\n业务编号：8144040\n申请编号：29587171\n\n房屋坐落\n东城区崇文门外大街5号5-2幢14层1616\n图号\nI-2-1-34(3)\n地号\nI-2-1-34(3)\n\n原房屋所有权证号\nX京房权证崇字第023159号\n\n变更内容\n夫妻更名\n\n房屋状况\n幢号\n房号\n结构\n层数\n层数\n用途\n间数或套数\n建筑面积\n2楼\n5单元1505\n钢筋混凝土结构\n16(-2)\n12\n住宅\n住宅\n91.98㎡\n/\n\n成交总价\n人民币1943610元\n单价\n人民币19522元/建筑平方米\n汇率\n1\n契税额\n29154.15\n契税单据号\n(2005)京地税缴电专No1250129号\n购房时间\n2009-4-27\n\n权利人角色\n权利人名称\n权利人性质\n份额\n证件名称\n证件号码\n联系电话\n联系地址\n转出方\n沈白\n100%\n身份证\n110108197604113756\n13910713413\n北京市东城区朝内南小街18号楼9-1501\n\n转入方\n沈白\n共同共有\n身份证\n110108197604113756\n13910713413\n北京市东城区朝内南小街18号楼9-1501\n\n转入方共有人\n高珊\n共同共有\n身份证\n110101198111064562\n13910388077\n北京市东城区朝内南小街18号楼9-1501\n\n本申请表格所填内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\n申请人(盖章或签名):\n代理人(盖章或签名):\n申请日期:\n2009年07月22日\n\n本页由申请人填写	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 04:52:55.456531+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
314	37	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:06:41.720106+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
315	37	field_value	TABLE	房屋所有权转移登记申请书\n\n业务编号：10047327 申请编号：37181768\n\n审查事项注记\n年 月 日 简要注记事项 注记人\n\n所有权证号 海弘成字第216177号 共有权证号\n发证日期 2002年12月10日 领证人 发证人\n\n房屋状况\n楼(幢)号 部位及房号 建筑结构 层数 所在楼层 建筑面积 套内建筑面积 户型或面数 房屋规划用途\n26号楼 1门东909 钢筋混凝土结构 12 9 43 一室一厅 住宅\n\n成交总价 人民币38355元 单价 人民币元/建筑平米 汇率 1 契税额 契税单据号 购房时间 2012-3-30\n\n权利人角色 权利人名称 权利人性质 份额 证件名称 证件号码 联系方式 联系地址\n转出方 北京市海淀区房屋土地经营管理中心 100% 组织机构代码 76011868-5 68344093 北京市海淀区日家\n转出方案托代理人 付春辉 本市城镇居民 身份证 110224198312140023 68344093 海淀区日家\n转入方 爱爱英 本市城镇居民 身份证 110108195912175443 68345988 日家区日家\n转入方案托代理人 邓逊 本市城镇居民 身份证 110108198305028817 62106630 双榆树东里甲20号\n\n本申请表格所填写内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\n卖房人(转让方)(签字或盖章):\n或代理人(签字或盖章):付春光\n买房人(受让方)(签字或盖章):22孙\n申请日期:2011\n\n本页由申请人填写	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:06:41.720213+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
316	37	text	SCALAR	房屋所有权转移登记申请书\n\n业务编号：10047327 申请编号：37181768\n\n审查事项注记\n年 月 日 简要注记事项 注记人\n\n所有权证号 海弘成字第216177号 共有权证号\n发证日期 2002年12月10日 领证人 发证人\n\n房屋状况\n楼(幢)号 部位及房号 建筑结构 层数 所在楼层 建筑面积 套内建筑面积 户型或面数 房屋规划用途\n26号楼 1门东909 钢筋混凝土结构 12 9 43 一室一厅 住宅\n\n成交总价 人民币38355元 单价 人民币元/建筑平米 汇率 1 契税额 契税单据号 购房时间 2012-3-30\n\n权利人角色 权利人名称 权利人性质 份额 证件名称 证件号码 联系方式 联系地址\n转出方 北京市海淀区房屋土地经营管理中心 100% 组织机构代码 76011868-5 68344093 北京市海淀区日家\n转出方案托代理人 付春辉 本市城镇居民 身份证 110224198312140023 68344093 海淀区日家\n转入方 爱爱英 本市城镇居民 身份证 110108195912175443 68345988 日家区日家\n转入方案托代理人 邓逊 本市城镇居民 身份证 110108198305028817 62106630 双榆树东里甲20号\n\n本申请表格所填写内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\n卖房人(转让方)(签字或盖章):\n或代理人(签字或盖章):付春光\n买房人(受让方)(签字或盖章):22孙\n申请日期:2011\n\n本页由申请人填写	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:06:41.72029+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
326	41	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:07:19.206519+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
327	41	field_value	TABLE	北京市不动产登记受理通知书\n\n业务类型\n转移登记\n业务编号\n2016101906950\n\n业务细类\n赠与\n\n申请人(权利人)\n张秀请\n申请人(义务人)\n张希贤\n\n代理人\n代理人\n\n坐落\n海淀区甘家口19号楼6层6-06\n\n权属证书(登记证明)号\nX京房权证海字第416062号\n登记费\n80\n\n申请材料\n\n序号\n材料名称\n证件类型\n\n1\n不动产登记申请书\n原件\n\n2\n申请人身份证明\n复印件\n\n3\n不动产权权利证书\n原件\n\n4\n赠与合同\n原件\n\n5\n契检案或成交枪凭证\n复印件\n\n6\n婚姻关系证明\n复印件\n\n7\n家庭成员情况申报表\n原件\n\n8\n户口簿\n复印件\n\n申请人(权利人)或代理人\n王秀请\n申请人(义务人)或代理人\n张希贤\n\n受理人(签字)\n王秀请\n受理日期\n2016-10-19\n\n以下内容有领证人在领证时填写\n\n证书证明类别\n权属证书(登记证明)号\n领证人(签字)\n领证人(签字)\n联系方式\n领证时间\n发证人\n\n王秀请\n13520224082\n2016.10.19\n\n北京市不动产登记受理通知书\n\n不用回号，65号窗口至8号窗口缴费 刷卡缴费 57号窗口至60窗口领证。	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:07:19.206641+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
328	41	text	SCALAR	北京市不动产登记受理通知书\n\n业务类型\n转移登记\n业务编号\n2016101906950\n\n业务细类\n赠与\n\n申请人(权利人)\n张秀请\n申请人(义务人)\n张希贤\n\n代理人\n代理人\n\n坐落\n海淀区甘家口19号楼6层6-06\n\n权属证书(登记证明)号\nX京房权证海字第416062号\n登记费\n80\n\n申请材料\n\n序号\n材料名称\n证件类型\n\n1\n不动产登记申请书\n原件\n\n2\n申请人身份证明\n复印件\n\n3\n不动产权权利证书\n原件\n\n4\n赠与合同\n原件\n\n5\n契检案或成交枪凭证\n复印件\n\n6\n婚姻关系证明\n复印件\n\n7\n家庭成员情况申报表\n原件\n\n8\n户口簿\n复印件\n\n申请人(权利人)或代理人\n王秀请\n申请人(义务人)或代理人\n张希贤\n\n受理人(签字)\n王秀请\n受理日期\n2016-10-19\n\n以下内容有领证人在领证时填写\n\n证书证明类别\n权属证书(登记证明)号\n领证人(签字)\n领证人(签字)\n联系方式\n领证时间\n发证人\n\n王秀请\n13520224082\n2016.10.19\n\n北京市不动产登记受理通知书\n\n不用回号，65号窗口至8号窗口缴费 刷卡缴费 57号窗口至60窗口领证。	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:07:19.206718+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
306	34	field_value	TABLE	北京市存量房屋买卖合同\n\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\n\n出卖人 ：马铃\n国籍：中国\n证件类型：居民身份证 证号：110104195203221647\n出生日期：1952年3月22日，性别：女\n通讯地址：北京市东城区安外西河沿12楼2门1107号\n邮政编码：100000 联系电话：15652371256\n\n买受人 ：钱立荣\n国籍：中国\n证件类型：居民身份证 证号：110101196605162032\n出生日期：1966年5月16日，性别：男\n通讯地址：北京市东城区水电东场188号\n邮政编码：100000 联系电话：13520848213\n\n第一条 房屋基本情况\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河\n\nXF781632\nBF——2016——0120 合同编号：XF781632\n\n北京市商品房现房买卖合同\n（商业、办公等非住宅类）\n2014022601801\n\n出卖人：北京华海金宝房地产开发有限公司\n买受人：北京昱置房地产有限公司\n房屋所有权证号：X京房权证东港澳台字第009768号\n房屋坐落：东城区金宝街92号-2层8022\n\n北京市住房和城乡建设委员会\n北京市工商行政管理局\n二〇一六年十二月修订\n\n打印日期：2018年09月18日	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:06:07.43479+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
307	34	text	SCALAR	北京市存量房屋买卖合同\n\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\n\n出卖人 ：马铃\n国籍：中国\n证件类型：居民身份证 证号：110104195203221647\n出生日期：1952年3月22日，性别：女\n通讯地址：北京市东城区安外西河沿12楼2门1107号\n邮政编码：100000 联系电话：15652371256\n\n买受人 ：钱立荣\n国籍：中国\n证件类型：居民身份证 证号：110101196605162032\n出生日期：1966年5月16日，性别：男\n通讯地址：北京市东城区水电东场188号\n邮政编码：100000 联系电话：13520848213\n\n第一条 房屋基本情况\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河\n\nXF781632\nBF——2016——0120 合同编号：XF781632\n\n北京市商品房现房买卖合同\n（商业、办公等非住宅类）\n2014022601801\n\n出卖人：北京华海金宝房地产开发有限公司\n买受人：北京昱置房地产有限公司\n房屋所有权证号：X京房权证东港澳台字第009768号\n房屋坐落：东城区金宝街92号-2层8022\n\n北京市住房和城乡建设委员会\n北京市工商行政管理局\n二〇一六年十二月修订\n\n打印日期：2018年09月18日	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:06:07.434896+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
317	38	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:06:58.312696+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
318	38	field_value	TABLE	房屋所有权转移登记申请书\n\n业务编号：8144040\n申请编号：29587171\n\n房屋坐落\n东城区崇文门外大街5号5-2幢14层1616\n图号\nI-2-1-34(3)\n地号\nI-2-1-34(3)\n\n原房屋所有权证号\nX京房权证崇字第023159号\n\n变更内容\n夫妻更名\n\n房屋状况\n幢号\n房号\n结构\n层数\n层数\n用途\n间数或套数\n建筑面积\n2楼\n5单元1505\n钢筋混凝土结构\n16(-2)\n12\n住宅\n住宅\n91.98㎡\n/\n\n成交总价\n人民币1943610元\n单价\n人民币19522元/建筑平方米\n汇率\n1\n契税额\n29154.15\n契税单据号\n(2005)京地税缴电专No1250129号\n购房时间\n2009-4-27\n\n权利人角色\n权利人名称\n权利人性质\n份额\n证件名称\n证件号码\n联系电话\n联系地址\n转出方\n沈白\n100%\n身份证\n110108197604113756\n13910713413\n北京市东城区朝内南小街18号楼9-1501\n\n转入方\n沈白\n共同共有\n身份证\n110108197604113756\n13910713413\n北京市东城区朝内南小街18号楼9-1501\n\n转入方共有人\n高珊\n共同共有\n身份证\n110101198111064562\n13910388077\n北京市东城区朝内南小街18号楼9-1501\n\n本申请表格所填内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\n申请人(盖章或签名):\n代理人(盖章或签名):\n申请日期:\n2009年07月22日\n\n本页由申请人填写	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:06:58.312804+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
319	38	text	SCALAR	房屋所有权转移登记申请书\n\n业务编号：8144040\n申请编号：29587171\n\n房屋坐落\n东城区崇文门外大街5号5-2幢14层1616\n图号\nI-2-1-34(3)\n地号\nI-2-1-34(3)\n\n原房屋所有权证号\nX京房权证崇字第023159号\n\n变更内容\n夫妻更名\n\n房屋状况\n幢号\n房号\n结构\n层数\n层数\n用途\n间数或套数\n建筑面积\n2楼\n5单元1505\n钢筋混凝土结构\n16(-2)\n12\n住宅\n住宅\n91.98㎡\n/\n\n成交总价\n人民币1943610元\n单价\n人民币19522元/建筑平方米\n汇率\n1\n契税额\n29154.15\n契税单据号\n(2005)京地税缴电专No1250129号\n购房时间\n2009-4-27\n\n权利人角色\n权利人名称\n权利人性质\n份额\n证件名称\n证件号码\n联系电话\n联系地址\n转出方\n沈白\n100%\n身份证\n110108197604113756\n13910713413\n北京市东城区朝内南小街18号楼9-1501\n\n转入方\n沈白\n共同共有\n身份证\n110108197604113756\n13910713413\n北京市东城区朝内南小街18号楼9-1501\n\n转入方共有人\n高珊\n共同共有\n身份证\n110101198111064562\n13910388077\n北京市东城区朝内南小街18号楼9-1501\n\n本申请表格所填内容正确无误，所提交材料真实有效，如有虚假承担申报不实的法律责任。\n申请人(盖章或签名):\n代理人(盖章或签名):\n申请日期:\n2009年07月22日\n\n本页由申请人填写	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:06:58.312884+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
312	36	field_value	TABLE	北京市房屋登记表（楼房）\n\n共2页第1页\n测绘日期2001年8月3日\n\n座落 海淀区阜成路北6号楼\n产权人 陈颖\n房屋用途 住宅\n楼房基地面积(m²)\n另有院落(m²)\n\n楼号或幢号 层楼 部位及房号 结构建成年份(代) 间数 建筑面积(m²) 使用面积(m²) 备注\n6号 5 1 34门1层1号砖混 1963 55.85 2.64 39.92\n本页小计 55.85 2.64 39.92\n总计 55.85 2.64 39.92\n\n附记：另有号房 间建筑面积 m²与邻户共有共用不在以上间数以内。\n\n备注 K=1.333\n\n测绘日期：2001年10月15日\n填表人：杨友保\n检查人：王德浩\n北京市房地产勘察测绘所	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:06:27.556811+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
313	36	text	SCALAR	北京市房屋登记表（楼房）\n\n共2页第1页\n测绘日期2001年8月3日\n\n座落 海淀区阜成路北6号楼\n产权人 陈颖\n房屋用途 住宅\n楼房基地面积(m²)\n另有院落(m²)\n\n楼号或幢号 层楼 部位及房号 结构建成年份(代) 间数 建筑面积(m²) 使用面积(m²) 备注\n6号 5 1 34门1层1号砖混 1963 55.85 2.64 39.92\n本页小计 55.85 2.64 39.92\n总计 55.85 2.64 39.92\n\n附记：另有号房 间建筑面积 m²与邻户共有共用不在以上间数以内。\n\n备注 K=1.333\n\n测绘日期：2001年10月15日\n填表人：杨友保\n检查人：王德浩\n北京市房地产勘察测绘所	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:06:27.556883+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
323	40	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:07:12.508024+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
324	40	field_value	TABLE	2.\n\n抵押情况\n被担保债权数额\n(最高债权数额)\n债务履行期限\n(债权确定期间)\n\n抵押物范围\n抵押物面积\n\n地役权情况\n需役地坐落\n需役地不动产单元号\n\n申请登记原因\n新建房屋买卖\n\n申请证书版式\n■单一版 □集成版\n申请分别持证\n■是 □否\n\n备注\n\n本申请人对填写的上述内容及提交的申请材料的真实性负责。如有不实，申请人愿承担法律责任。\n申请人（权利人签章）：\n代理人（签章）：\n2016年12月14日\n申请人（义务人签章）：\n代理人（签章）：\n2016年12月14日\n\n不动产登记审批情况\n(申请人请勿填写)\n\n初审\n审查人：林松\n2016年12月14日\n\n复审\n审查人：王宇涵\n2016年12月29日\n\n核定\n核定人：\n年 月 日\n\n登簿\n登簿人：\n王宇涵\n登簿时间：\n2016.12.29\n\n备注	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:07:12.508166+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
325	40	text	SCALAR	2.\n\n抵押情况\n被担保债权数额\n(最高债权数额)\n债务履行期限\n(债权确定期间)\n\n抵押物范围\n抵押物面积\n\n地役权情况\n需役地坐落\n需役地不动产单元号\n\n申请登记原因\n新建房屋买卖\n\n申请证书版式\n■单一版 □集成版\n申请分别持证\n■是 □否\n\n备注\n\n本申请人对填写的上述内容及提交的申请材料的真实性负责。如有不实，申请人愿承担法律责任。\n申请人（权利人签章）：\n代理人（签章）：\n2016年12月14日\n申请人（义务人签章）：\n代理人（签章）：\n2016年12月14日\n\n不动产登记审批情况\n(申请人请勿填写)\n\n初审\n审查人：林松\n2016年12月14日\n\n复审\n审查人：王宇涵\n2016年12月29日\n\n核定\n核定人：\n年 月 日\n\n登簿\n登簿人：\n王宇涵\n登簿时间：\n2016.12.29\n\n备注	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:07:12.508275+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
321	39	field_value	TABLE	房地产交易与权属登记审批与发证表\n\n受理编号：2004005698\n\n申请人 王海燕\n申请事项 夫妻更名 联系电话 88392768\n案件 海淀区甘家口28号楼\n\n初审意见 同意办理。\n\n受理/初审人员 金鑫 受理/初审日期 2004-10-21\n\n审核意见\n\n审核人员 审核日期\n\n权证种类 产权证 权利人 王海燕 权证号码 京房海私更字第0001942号\n\n权证种类 权利人 权证号码\n\n制证人/发证人 赵剑虹 制证日期 2004-10-21\n\n领证人签字 王海燕 领证日期 2004-10-21\n\n备注 证书编号：02267939\n\n业务编号：3446980 受理编号：10365321 受理时间：2008-10-07\n\n权证类别 权证号 持证人\n所有权证 X京房权证海字第057473号 陈明\n发证人 邓素花\n领证人\n领证日期 2008年10月7日	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:07:04.74835+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
322	39	text	SCALAR	房地产交易与权属登记审批与发证表\n\n受理编号：2004005698\n\n申请人 王海燕\n申请事项 夫妻更名 联系电话 88392768\n案件 海淀区甘家口28号楼\n\n初审意见 同意办理。\n\n受理/初审人员 金鑫 受理/初审日期 2004-10-21\n\n审核意见\n\n审核人员 审核日期\n\n权证种类 产权证 权利人 王海燕 权证号码 京房海私更字第0001942号\n\n权证种类 权利人 权证号码\n\n制证人/发证人 赵剑虹 制证日期 2004-10-21\n\n领证人签字 王海燕 领证日期 2004-10-21\n\n备注 证书编号：02267939\n\n业务编号：3446980 受理编号：10365321 受理时间：2008-10-07\n\n权证类别 权证号 持证人\n所有权证 X京房权证海字第057473号 陈明\n发证人 邓素花\n领证人\n领证日期 2008年10月7日	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:07:04.748441+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
329	42	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:16:54.315055+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
330	42	field_value	TABLE	北京市存量房屋买卖合同\n\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\n\n出卖人 ：马铃\n国籍：中国\n证件类型：居民身份证 证号：110104195203221647\n出生日期：1952年3月22日，性别：女\n通讯地址：北京市东城区安外西河沿12楼2门1107号\n邮政编码：100000 联系电话：15652371256\n\n买受人 ：钱立荣\n国籍：中国\n证件类型：居民身份证 证号：110101196605162032\n出生日期：1966年5月16日，性别：男\n通讯地址：北京市东城区水电东场188号\n邮政编码：100000 联系电话：13520848213\n\n第一条 房屋基本情况\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河\n\nXF781632\nBF——2016——0120 合同编号：XF781632\n\n北京市商品房现房买卖合同\n（商业、办公等非住宅类）\n2014022601801\n\n出卖人：北京华海金宝房地产开发有限公司\n买受人：北京昱置房地产有限公司\n房屋所有权证号：X京房权证东港澳台字第009768号\n房屋坐落：东城区金宝街92号-2层8022\n\n北京市住房和城乡建设委员会\n北京市工商行政管理局\n二〇一六年十二月修订\n\n打印日期：2018年09月18日	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:16:54.315259+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
331	42	text	SCALAR	北京市存量房屋买卖合同\n\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\n\n出卖人 ：马铃\n国籍：中国\n证件类型：居民身份证 证号：110104195203221647\n出生日期：1952年3月22日，性别：女\n通讯地址：北京市东城区安外西河沿12楼2门1107号\n邮政编码：100000 联系电话：15652371256\n\n买受人 ：钱立荣\n国籍：中国\n证件类型：居民身份证 证号：110101196605162032\n出生日期：1966年5月16日，性别：男\n通讯地址：北京市东城区水电东场188号\n邮政编码：100000 联系电话：13520848213\n\n第一条 房屋基本情况\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河\n\nXF781632\nBF——2016——0120 合同编号：XF781632\n\n北京市商品房现房买卖合同\n（商业、办公等非住宅类）\n2014022601801\n\n出卖人：北京华海金宝房地产开发有限公司\n买受人：北京昱置房地产有限公司\n房屋所有权证号：X京房权证东港澳台字第009768号\n房屋坐落：东城区金宝街92号-2层8022\n\n北京市住房和城乡建设委员会\n北京市工商行政管理局\n二〇一六年十二月修订\n\n打印日期：2018年09月18日	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:16:54.315408+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
332	43	field_name	TABLE	text	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:17:01.946333+00	fields[0].field_name	field_name	0	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
333	43	field_value	TABLE	北京市存量房屋买卖合同\n\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\n\n出卖人：马铃\n国籍：中国\n证件类型：居民身份证 证号：110104195203221647\n出生日期：1952年3月22日，性别：女\n通讯地址：北京市东城区安外西河沿12楼2门1107号\n邮政编码：100000 联系电话：15652371256\n\n买受人：钱立荣\n国籍：中国\n证件类型：居民身份证 证号：110101196605162032\n出生日期：1966年5月16日，性别：男\n通讯地址：北京市东城区水电东场188号\n邮政编码：100000 联系电话：13520848213\n\n第一条 房屋基本情况\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河	\N	null	\N	fields	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:17:01.946429+00	fields[0].field_value	field_value	1	array_item	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
334	43	text	SCALAR	北京市存量房屋买卖合同\n\n出卖人与买受人在自愿、平等、公平及诚实信用的基础上，根据《中华人民共和国民法总则》《中华人民共和国合同法》《中华人民共和国物权法》《中华人民共和国城市房地产管理法》等法律、法规的规定，就存量房屋买卖相关内容协商一致，签订本存量房屋买卖合同。\n\n出卖人：马铃\n国籍：中国\n证件类型：居民身份证 证号：110104195203221647\n出生日期：1952年3月22日，性别：女\n通讯地址：北京市东城区安外西河沿12楼2门1107号\n邮政编码：100000 联系电话：15652371256\n\n买受人：钱立荣\n国籍：中国\n证件类型：居民身份证 证号：110101196605162032\n出生日期：1966年5月16日，性别：男\n通讯地址：北京市东城区水电东场188号\n邮政编码：100000 联系电话：13520848213\n\n第一条 房屋基本情况\n（一）出卖人所售房屋（以下简称该房屋）为楼房，坐落为：东城区安定门外西河	\N	null	\N	\N	0	pending	\N	\N	\N	\N	\N	\N	2026-05-12 07:17:01.946504+00	raw_json.text	text	2	scalar	pending	\N	\N	\N	\N	\N	\N	2	\N	0	\N	\N	\N	\N	\N	\N	1	1	\N	\N	0	0	0	0	0	0	1	\N	\N	0	\N	0	0	0	\N	\N
\.


--
-- Data for Name: bdc_ocr_result_union; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_ocr_result_union (id, ocr_result_id, business_id, business_type, division_id, archive_id, archive_type, template_version_id, business_field_id, business_field_name, field_value, field_confidence, source_field_key, source_values, audit_status, audited_by, audited_at, field_corrected_value, audit_comment, created_at, ocr_template_id, review_status, review_result, issue_category, issue_subcategory, review_note, reviewed_by, reviewed_at, ori_field_value, is_same, sync_status, sync_fail_reason, selected_field_id, img_type, imgno, dyid) FROM stdin;
\.


--
-- Data for Name: bdc_ocr_return_field; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_ocr_return_field (id, template_field_id, label, field_name, json_key, priority, description, sort_order, created_at, updated_at, division_id) FROM stdin;
1	1	合同编号	contract_no	contract_no	1	\N	0	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	0
2	2	合同日期	contract_date	contract_date	2	\N	0	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	0
3	4	姓名	name	name	1	\N	0	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	0
\.


--
-- Data for Name: bdc_ocr_subtask; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_ocr_subtask (id, task_id, subtask_no, business_id, archive_id, archive_type, template_version_id, file_uuids, page_count, status, retry_count, max_retry, error_message, queue_name, queued_at, started_at, completed_at, processing_time, is_deleted, deleted_at, created_at, updated_at, message_id, processing_time_ms, division_id, legacy_task_status, file_id, file_pageno, file_name, file_type, file_pagecount, ocr_image_type, cred_id, cred_name, datasource, main_type_name, subtype_id, subtype_name, is_valid, dyid, imgno, img_uuids, batch_no, img_batch) FROM stdin;
3	1	SUB20240300103	BUS2024001003	3	MAINTENANCE_CONTRACT	1	\N	0	PENDING	0	3	\N	ocr.priority.normal	2026-04-24 14:08:21.637709+00	\N	\N	\N	f	\N	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	\N	\N	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
1	1	SUB20240300101	BUS2024001001	1	MAINTENANCE_CONTRACT	1	file-uuid-001,file-uuid-002	2	COMPLETED	0	3	\N	ocr.priority.normal	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	5000	f	\N	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	\N	5000	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
2	1	SUB20240300102	BUS2024001002	2	MAINTENANCE_CONTRACT	1	file-uuid-003	1	COMPLETED	0	3	\N	ocr.priority.normal	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	3500	f	\N	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	\N	3500	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
4	3	SUB20240300301	ID20240001	5	ID_CARD	2	file-uuid-004	1	COMPLETED	0	3	\N	ocr.priority.high	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	2800	f	\N	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	\N	2800	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
7	14	SUB-1778149790040	BIZ-1778149790040	22	UNKNOWN	11	\N	0	FAILED	3	3	超过最大重试次数. 最后错误: 读取图片失败 archives/22/e9a7d9ba07ab47d18d85589f2c99794a.png: HTTPConnectionPool(host='localhost', port=9000): Max retries exceeded with url: /archives?location= (Caused by NewConnectionError("HTTPConnection(host='localhost', port=9000): Failed to establish a new connection: [Errno 111] Connection refused"))	ocr.priority.normal	\N	\N	2026-05-07 10:30:08.152959+00	\N	f	\N	2026-05-07 10:29:50.040538+00	2026-05-07 10:29:50.040545+00	c892289d-20c6-4856-8edc-f36b75e01678	18074	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
53	80	SUB-80-187	BIZ-187	187	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 04:52:05.826551+00	\N	f	\N	2026-05-12 04:51:44.40462+00	2026-05-12 04:51:44.404627+00	426dfd6a-c8d1-4905-a43d-582682ef6562	21403	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
5	8	SUB-1778149425045	BIZ-1778149425045	20	UNKNOWN	7	\N	0	FAILED	3	3	超过最大重试次数. 最后错误: 读取图片失败 archives/20/5cede924ca114da08c892c5f8af65703.png: HTTPConnectionPool(host='localhost', port=9000): Max retries exceeded with url: /archives?location= (Caused by NewConnectionError("HTTPConnection(host='localhost', port=9000): Failed to establish a new connection: [Errno 111] Connection refused"))	ocr.priority.normal	\N	\N	2026-05-07 10:24:03.956559+00	\N	f	\N	2026-05-07 10:23:45.0453+00	2026-05-07 10:23:45.045306+00	ec9d1d68-285f-46c0-be2a-86c5d4b14d68	18548	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
8	15	SUB-1778150207850	BIZ-1778150207850	22	UNKNOWN	11	\N	0	FAILED	3	3	超过最大重试次数. 最后错误: 读取图片失败 archives/22/e9a7d9ba07ab47d18d85589f2c99794a.png: HTTPConnectionPool(host='localhost', port=9000): Max retries exceeded with url: /archives?location= (Caused by NewConnectionError("HTTPConnection(host='localhost', port=9000): Failed to establish a new connection: [Errno 111] Connection refused"))	ocr.priority.normal	\N	\N	2026-05-07 10:37:06.12849+00	\N	f	\N	2026-05-07 10:36:47.850437+00	2026-05-07 10:36:47.850444+00	e4fbc025-058d-491a-b392-3fe5f6316002	18175	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
6	13	SUB-1778149661639	BIZ-1778149661639	22	UNKNOWN	11	\N	0	FAILED	3	3	超过最大重试次数. 最后错误: 读取图片失败 archives/22/e9a7d9ba07ab47d18d85589f2c99794a.png: HTTPConnectionPool(host='localhost', port=9000): Max retries exceeded with url: /archives?location= (Caused by NewConnectionError("HTTPConnection(host='localhost', port=9000): Failed to establish a new connection: [Errno 111] Connection refused"))	ocr.priority.normal	\N	\N	2026-05-07 10:27:59.792642+00	\N	f	\N	2026-05-07 10:27:41.640032+00	2026-05-07 10:27:41.64004+00	20fdd096-6249-45f7-a9f4-73085f1753e5	18058	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
14	31	SUB-1778249436630	BIZ-1778249436630	136	UNKNOWN	17	\N	0	FAILED	3	3	超过最大重试次数. 最后错误: Ollama 请求失败: Client error '404 Not Found' for url 'http://host.docker.internal:11434/api/chat'\nFor more information check: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/404	ocr.priority.normal	\N	\N	2026-05-08 14:10:37.305562+00	\N	f	\N	2026-05-08 14:10:36.630246+00	2026-05-08 14:10:36.630254+00	3d72fa24-301b-4c5e-9029-8eec2eafc0e9	589	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
23	49	SUB-1778251498627	BIZ-1778251498627	136	UNKNOWN	20	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-08 14:45:10.069634+00	\N	f	\N	2026-05-08 14:44:58.628057+00	2026-05-08 14:44:58.628066+00	eadff9fe-6bcc-4cb6-8c93-5a5c10ef5530	11296	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
15	34	SUB-1778249731066	BIZ-1778249731066	136	UNKNOWN	17	\N	0	FAILED	3	3	超过最大重试次数. 最后错误: Ollama 请求失败: Client error '404 Not Found' for url 'http://host.docker.internal:11434/api/chat'\nFor more information check: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/404	ocr.priority.normal	\N	\N	2026-05-08 14:15:31.266151+00	\N	f	\N	2026-05-08 14:15:31.066678+00	2026-05-08 14:15:31.066685+00	d25c9bed-9931-4d9b-9a61-acaff1f454ee	141	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
19	45	SUB-1778250614480	BIZ-1778250614480	136	UNKNOWN	18	\N	0	FAILED	3	3	超过最大重试次数. 最后错误: Ollama 请求失败: Client error '404 Not Found' for url 'http://host.docker.internal:11434/api/chat'\nFor more information check: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/404	ocr.priority.normal	\N	\N	2026-05-08 14:30:14.870004+00	\N	f	\N	2026-05-08 14:30:14.480183+00	2026-05-08 14:30:14.480192+00	5a712ed2-be91-4b87-9a8e-13ca97f0c312	322	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
20	46	SUB-1778250629229	BIZ-1778250629229	136	UNKNOWN	19	\N	0	FAILED	3	3	超过最大重试次数. 最后错误: Ollama 请求失败: Client error '404 Not Found' for url 'http://host.docker.internal:11434/api/chat'\nFor more information check: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/404	ocr.priority.normal	\N	\N	2026-05-08 14:30:29.461906+00	\N	f	\N	2026-05-08 14:30:29.229931+00	2026-05-08 14:30:29.229941+00	289b8030-2d6a-4295-a2f7-d08a80e1d2e4	187	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
21	47	SUB-1778250740229	BIZ-1778250740229	136	UNKNOWN	19	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-08 14:37:18.25344+00	\N	f	\N	2026-05-08 14:32:20.229594+00	2026-05-08 14:32:20.229628+00	e90da491-0cb8-48eb-90c3-2d3c0d23c1bf	11200	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
22	48	SUB-1778250950102	BIZ-1778250950102	136	UNKNOWN	19	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-08 14:37:18.253776+00	\N	f	\N	2026-05-08 14:35:50.102707+00	2026-05-08 14:35:50.102714+00	cba81049-91c0-438b-98d0-5fffb1b4e21d	3231	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
27	53	SUB-1778258755470	BIZ-1778258755470	136	UNKNOWN	23	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-08 16:46:06.415286+00	\N	f	\N	2026-05-08 16:45:55.470579+00	2026-05-08 16:45:55.470588+00	3e2549c7-41e4-460d-afa7-809afa9dcc30	10721	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
24	50	SUB-1778251706563	BIZ-1778251706563	136	UNKNOWN	21	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-08 14:48:30.180692+00	\N	f	\N	2026-05-08 14:48:26.563543+00	2026-05-08 14:48:26.563551+00	5e6d76d2-4919-4008-8e32-49fa67c4acac	3517	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
25	51	SUB-1778251726232	BIZ-1778251726232	136	UNKNOWN	22	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-08 14:48:49.664242+00	\N	f	\N	2026-05-08 14:48:46.232225+00	2026-05-08 14:48:46.23223+00	7b22e4f3-0d82-4165-8aec-218aaabc4977	3390	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
26	52	SUB-1778251804125	BIZ-1778251804125	136	UNKNOWN	23	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-08 14:50:07.86523+00	\N	f	\N	2026-05-08 14:50:04.125387+00	2026-05-08 14:50:04.125397+00	b941b0c4-fcff-4082-83cc-3f8d7b620ad6	3643	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
28	57	SUB-1778343170578	BIZ-1778343170578	140	UNKNOWN	24	\N	0	FAILED	3	3	超过最大重试次数. 最后错误: Ollama 请求失败: Client error '404 Not Found' for url 'http://host.docker.internal:11434/api/chat'\nFor more information check: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/404	ocr.priority.normal	\N	\N	2026-05-09 16:12:51.174892+00	\N	f	\N	2026-05-09 16:12:50.57847+00	2026-05-09 16:12:50.578493+00	3b65939b-8de2-4140-988d-eeb4401299e0	526	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
29	58	SUB-1778344181257	BIZ-1778344181257	141	UNKNOWN	25	\N	0	FAILED	3	3	超过最大重试次数. 最后错误: Ollama 请求失败: Client error '404 Not Found' for url 'http://host.docker.internal:11434/api/chat'\nFor more information check: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/404	ocr.priority.normal	\N	\N	2026-05-09 16:29:41.590827+00	\N	f	\N	2026-05-09 16:29:41.257591+00	2026-05-09 16:29:41.257597+00	65e0f501-327c-4747-9e4c-ee847b2e1a50	265	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
57	80	SUB-80-191	BIZ-191	191	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 04:52:55.444163+00	\N	f	\N	2026-05-12 04:51:44.432195+00	2026-05-12 04:51:44.432201+00	657fbe10-f8fd-4027-930e-574870baeba0	16523	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
42	76	SUB-1778405239319	BIZ-1778405239319	186	UNKNOWN	34	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-10 09:27:22.364229+00	\N	f	\N	2026-05-10 09:27:19.325381+00	2026-05-10 09:27:19.325389+00	e47d51ff-a155-43c6-8294-71fb96af48fa	2926	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
30	59	SUB-1778344193970	BIZ-1778344193970	142	UNKNOWN	26	\N	0	FAILED	3	3	超过最大重试次数. 最后错误: Ollama 请求失败: Client error '404 Not Found' for url 'http://host.docker.internal:11434/api/chat'\nFor more information check: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/404	ocr.priority.normal	\N	\N	2026-05-09 16:29:54.117071+00	\N	f	\N	2026-05-09 16:29:53.970907+00	2026-05-09 16:29:53.970912+00	d32c0ccd-0c8c-4ed3-bfb2-3a95b44fa2d9	109	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
33	62	SUB-1778345402337	BIZ-1778345402337	138	UNKNOWN	29	\N	0	FAILED	3	3	超过最大重试次数. 最后错误: Ollama 请求失败: Client error '404 Not Found' for url 'http://host.docker.internal:11434/api/chat'\nFor more information check: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/404	ocr.priority.normal	\N	\N	2026-05-09 16:50:02.489666+00	\N	f	\N	2026-05-09 16:50:02.338003+00	2026-05-09 16:50:02.338009+00	fa487656-862c-42c3-94a0-830ad5242872	115	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
34	63	SUB-1778346109371	BIZ-1778346109371	143	UNKNOWN	30	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-09 17:02:02.330827+00	\N	f	\N	2026-05-09 17:01:49.371449+00	2026-05-09 17:01:49.371457+00	126f85a0-6084-48e5-9a5f-6a228f88ecd2	12886	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
31	60	SUB-1778345374178	BIZ-1778345374178	138	UNKNOWN	27	\N	0	FAILED	3	3	超过最大重试次数. 最后错误: Ollama 请求失败: Client error '404 Not Found' for url 'http://host.docker.internal:11434/api/chat'\nFor more information check: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/404	ocr.priority.normal	\N	\N	2026-05-09 16:49:34.519847+00	\N	f	\N	2026-05-09 16:49:34.179078+00	2026-05-09 16:49:34.179086+00	ac054047-53c6-47dd-afbd-297e1e8a08b4	290	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
35	70	SUB-E2E-20260509181756	BIZ-E2E-20260509181756	180	CURRENT_CERT	30	e2e-20260509181756-p1,e2e-20260509181756-p2	2	COMPLETED	0	3	\N	ocr_tasks	2026-05-09 18:17:56.054409+00	2026-05-09 18:17:56.054409+00	2026-05-09 18:17:56.054409+00	1234	f	\N	2026-05-09 18:17:56.054409+00	2026-05-09 18:17:56.054409+00	msg-e2e-20260509181756	1234	1	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
69	82	SUB-82-187	BIZ-187	187	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 07:16:54.294274+00	\N	f	\N	2026-05-12 07:16:31.846337+00	2026-05-12 07:16:31.846344+00	5b0a8f21-7690-44eb-bf9b-c768394f0421	22407	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
36	71	SUB-1778397342856	BIZ-1778397342856	186	UNKNOWN	31	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-10 07:15:54.211912+00	\N	f	\N	2026-05-10 07:15:42.856458+00	2026-05-10 07:15:42.856466+00	b6e93232-6975-4570-8458-1c444d0f3374	11283	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
32	61	SUB-1778345392930	BIZ-1778345392930	138	UNKNOWN	28	\N	0	FAILED	3	3	超过最大重试次数. 最后错误: Ollama 请求失败: Client error '404 Not Found' for url 'http://host.docker.internal:11434/api/chat'\nFor more information check: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/404	ocr.priority.normal	\N	\N	2026-05-09 16:49:53.089973+00	\N	f	\N	2026-05-09 16:49:52.930079+00	2026-05-09 16:49:52.930085+00	7df28472-8f6d-46db-be71-c78b8b7f77ef	125	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
70	82	SUB-82-188	BIZ-188	188	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 07:17:01.936133+00	\N	f	\N	2026-05-12 07:16:31.860524+00	2026-05-12 07:16:31.860531+00	737eb2c2-1a17-4fae-b42b-b839a82594ac	7651	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
40	74	SUB-1778404939488	BIZ-1778404939488	186	UNKNOWN	32	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-10 09:22:31.336094+00	\N	f	\N	2026-05-10 09:22:19.495655+00	2026-05-10 09:22:19.495662+00	515118bc-676e-4b9d-b56f-f0933a07cbfa	11766	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
41	75	SUB-1778405107761	BIZ-1778405107761	186	UNKNOWN	33	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-10 09:25:09.544966+00	\N	f	\N	2026-05-10 09:25:07.770422+00	2026-05-10 09:25:07.77043+00	835e938c-f185-4490-bc5d-af3deb7af513	1672	0	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
54	80	SUB-80-188	BIZ-188	188	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 04:52:13.549556+00	\N	f	\N	2026-05-12 04:51:44.413936+00	2026-05-12 04:51:44.413947+00	93fc014f-4605-4f59-9e9a-d66c158de044	7718	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
55	80	SUB-80-189	BIZ-189	189	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 04:52:25.377558+00	\N	f	\N	2026-05-12 04:51:44.42195+00	2026-05-12 04:51:44.421957+00	25d32163-c29f-4e0f-8366-0b2c1b9967b5	11824	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
56	80	SUB-80-190	BIZ-190	190	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 04:52:38.917404+00	\N	f	\N	2026-05-12 04:51:44.426616+00	2026-05-12 04:51:44.426623+00	dfa9e69c-c6c1-45bc-b419-810cd445bced	13536	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
58	80	SUB-80-192	BIZ-192	192	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 04:53:01.514001+00	\N	f	\N	2026-05-12 04:51:44.435832+00	2026-05-12 04:51:44.435838+00	d4a34899-a36e-4743-b335-fd3a083e556e	6064	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
59	80	SUB-80-193	BIZ-193	193	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 04:53:08.420753+00	\N	f	\N	2026-05-12 04:51:44.438936+00	2026-05-12 04:51:44.438942+00	cb7bfa9a-e484-4b77-81e3-ba369eac400d	6902	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
60	80	SUB-80-194	BIZ-194	194	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 04:53:14.800485+00	\N	f	\N	2026-05-12 04:51:44.442717+00	2026-05-12 04:51:44.442725+00	c38cb99f-b410-44d1-9833-d17b1f7f924b	6377	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
43	78	SUB-78-187	BIZ-187	187	MAINTENANCE_CONTRACT	1	\N	0	FAILED	3	3	超过最大重试次数. 最后错误: Ollama 请求失败: Client error '404 Not Found' for url 'http://host.docker.internal:11434/api/chat'\nFor more information check: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/404	ocr.priority.normal	\N	\N	2026-05-11 16:25:12.426225+00	\N	f	\N	2026-05-11 16:25:12.10291+00	2026-05-11 16:25:12.102922+00	cd4d56fc-c233-4cde-a71d-bb6df1df28c8	291	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
66	81	SUB-81-192	BIZ-192	192	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 07:07:04.732462+00	\N	f	\N	2026-05-12 07:05:43.97151+00	2026-05-12 07:05:43.971516+00	dfb0acf5-b87e-4975-8508-941b95912e92	6429	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
44	78	SUB-78-188	BIZ-188	188	MAINTENANCE_CONTRACT	1	\N	0	FAILED	3	3	超过最大重试次数. 最后错误: Ollama 请求失败: Client error '404 Not Found' for url 'http://host.docker.internal:11434/api/chat'\nFor more information check: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/404	ocr.priority.normal	\N	\N	2026-05-11 16:25:12.55741+00	\N	f	\N	2026-05-11 16:25:12.122364+00	2026-05-11 16:25:12.122371+00	4da872fa-583b-492a-9bbd-bf65cdadda34	128	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
67	81	SUB-81-193	BIZ-193	193	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 07:07:12.491654+00	\N	f	\N	2026-05-12 07:05:43.974681+00	2026-05-12 07:05:43.974687+00	f4fd565b-026f-4551-8620-e14895e2bc09	7744	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
68	81	SUB-81-194	BIZ-194	194	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 07:07:19.193866+00	\N	f	\N	2026-05-12 07:05:43.978101+00	2026-05-12 07:05:43.978107+00	3539583f-14f4-445a-9606-fb5316f2eab3	6707	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
45	79	SUB-79-187	BIZ-187	187	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 01:02:11.691755+00	\N	f	\N	2026-05-12 01:01:38.521859+00	2026-05-12 01:01:38.521871+00	de709733-d60a-401e-8089-71dc09969d34	33103	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
46	79	SUB-79-188	BIZ-188	188	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 01:02:25.214107+00	\N	f	\N	2026-05-12 01:01:38.540746+00	2026-05-12 01:01:38.540758+00	ebf71be4-931a-48af-9cb2-8c7ba0da9cb4	13518	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
47	79	SUB-79-189	BIZ-189	189	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 01:02:45.497929+00	\N	f	\N	2026-05-12 01:01:38.553705+00	2026-05-12 01:01:38.553713+00	25aa7a93-9b27-4d42-8dbc-03efff4e6c64	20258	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
48	79	SUB-79-190	BIZ-190	190	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 01:03:09.054125+00	\N	f	\N	2026-05-12 01:01:38.563877+00	2026-05-12 01:01:38.563884+00	c8ae000d-134f-47ca-bab4-b793e424c4aa	23542	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
49	79	SUB-79-191	BIZ-191	191	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 01:03:36.839561+00	\N	f	\N	2026-05-12 01:01:38.585169+00	2026-05-12 01:01:38.585176+00	8be6fee0-5460-47f1-a0e2-55bc67c4d9b8	27785	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
50	79	SUB-79-192	BIZ-192	192	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 01:03:44.7971+00	\N	f	\N	2026-05-12 01:01:38.594856+00	2026-05-12 01:01:38.594875+00	13c85531-f236-47bc-8e82-86ca5f85bb1b	7953	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
51	79	SUB-79-193	BIZ-193	193	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 01:03:53.630126+00	\N	f	\N	2026-05-12 01:01:38.603114+00	2026-05-12 01:01:38.603122+00	dfd26e19-5c9e-406b-8f6c-3775e947b71c	8816	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
52	79	SUB-79-194	BIZ-194	194	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 01:04:02.392321+00	\N	f	\N	2026-05-12 01:01:38.611143+00	2026-05-12 01:01:38.611151+00	50df1971-6efc-465f-8da3-a60dea0e0cb5	8763	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
61	81	SUB-81-187	BIZ-187	187	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 07:06:07.396925+00	\N	f	\N	2026-05-12 07:05:43.94655+00	2026-05-12 07:05:43.946557+00	02f1f8ec-9635-49d7-b46c-cc29f6352610	23379	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
62	81	SUB-81-188	BIZ-188	188	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 07:06:15.452621+00	\N	f	\N	2026-05-12 07:05:43.954933+00	2026-05-12 07:05:43.954941+00	4f86b451-e98c-462d-9fc5-df0c55b52ca5	8095	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
63	81	SUB-81-189	BIZ-189	189	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 07:06:27.542772+00	\N	f	\N	2026-05-12 07:05:43.960774+00	2026-05-12 07:05:43.960781+00	b17b36af-ec8b-4216-a0ad-dfb955931667	12084	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
64	81	SUB-81-190	BIZ-190	190	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 07:06:41.704012+00	\N	f	\N	2026-05-12 07:05:43.965093+00	2026-05-12 07:05:43.9651+00	a842adae-782b-4ff0-9990-7d2bdcc48d01	14157	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
65	81	SUB-81-191	BIZ-191	191	MAINTENANCE_CONTRACT	1	\N	0	COMPLETED	0	3	\N	ocr.priority.normal	\N	\N	2026-05-12 07:06:58.298416+00	\N	f	\N	2026-05-12 07:05:43.968597+00	2026-05-12 07:05:43.968604+00	3bd41c10-ffae-4b5e-8185-01486581607d	16593	2	\N	\N	1	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	t	\N	\N	\N	\N	1
\.


--
-- Data for Name: bdc_ocr_subtask_his; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_ocr_subtask_his (id, original_subtask_id, task_id, subtask_no, business_id, archive_id, archive_type, template_version_id, file_uuids, page_count, status, retry_count, error_message, started_at, completed_at, processing_time, created_at, archived_at, division_id) FROM stdin;
\.


--
-- Data for Name: bdc_ocr_task; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_ocr_task (id, task_no, division_id, task_type, task_mode, business_id, batch_id, archive_type, template_id, template_version_id, total_count, completed_count, success_count, failed_count, cancelled_count, status, progress, priority, speed_limit, scheduled_at, started_at, completed_at, is_deleted, deleted_at, created_by, created_at, updated_at, description, concurrency, priority_str) FROM stdin;
1	OCR202403001	2	BATCH	MANUAL	\N	1	MAINTENANCE_CONTRACT	1	1	3	2	2	0	0	COMPLETED	100.00	NORMAL	\N	\N	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	f	\N	1	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	\N	5	NORMAL
2	OCR202403002	2	BATCH	AUTO	\N	2	SALES_CONTRACT	\N	\N	1	0	0	0	0	PENDING	0.00	LOW	\N	\N	\N	\N	f	\N	1	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	\N	5	LOW
3	OCR202403003	3	BATCH	MANUAL	\N	\N	ID_CARD	2	2	1	1	1	0	0	COMPLETED	100.00	HIGH	\N	\N	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	f	\N	1	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	\N	5	HIGH
45	OCR-1778250614477	0	VALIDATION	MANUAL	\N	\N	\N	7	\N	1	0	0	1	0	FAILED	100.00	NORMAL	\N	\N	2026-05-08 14:30:14.529803+00	2026-05-08 14:30:14.926143+00	f	\N	\N	2026-05-08 14:30:14.477641+00	2026-05-08 14:30:14.477649+00	模板验证 35	5	NORMAL
8	OCR-1778149425041	1	VALIDATION	MANUAL	\N	\N	\N	5	\N	1	0	0	1	0	FAILED	100.00	NORMAL	\N	\N	2026-05-07 10:23:45.302249+00	2026-05-07 10:24:03.973896+00	f	\N	\N	2026-05-07 10:23:45.041657+00	2026-05-07 10:23:45.041686+00	模板验证 12	5	NORMAL
13	OCR-1778149661627	1	VALIDATION	MANUAL	\N	\N	\N	5	\N	1	0	0	1	0	FAILED	100.00	NORMAL	\N	\N	2026-05-07 10:27:41.722342+00	2026-05-07 10:27:59.797636+00	f	\N	\N	2026-05-07 10:27:41.627546+00	2026-05-07 10:27:41.627605+00	模板验证 17	5	NORMAL
53	OCR-1778258755455	0	VALIDATION	MANUAL	\N	\N	\N	7	\N	1	1	0	0	0	COMPLETED	100.00	NORMAL	\N	\N	2026-05-08 16:45:55.630538+00	2026-05-08 16:46:06.439039+00	f	\N	\N	2026-05-08 16:45:55.45559+00	2026-05-08 16:45:55.455612+00	模板验证 43	5	NORMAL
14	OCR-1778149790033	1	VALIDATION	MANUAL	\N	\N	\N	5	\N	1	0	0	1	0	FAILED	100.00	NORMAL	\N	\N	2026-05-07 10:29:50.072342+00	2026-05-07 10:30:08.196316+00	f	\N	\N	2026-05-07 10:29:50.033175+00	2026-05-07 10:29:50.033182+00	模板验证 18	5	NORMAL
46	OCR-1778250629222	0	VALIDATION	MANUAL	\N	\N	\N	7	\N	1	0	0	1	0	FAILED	100.00	NORMAL	\N	\N	2026-05-08 14:30:29.263316+00	2026-05-08 14:30:29.47182+00	f	\N	\N	2026-05-08 14:30:29.222223+00	2026-05-08 14:30:29.22223+00	模板验证 36	5	NORMAL
15	OCR-1778150207841	1	VALIDATION	MANUAL	\N	\N	\N	5	\N	1	0	0	1	0	FAILED	100.00	NORMAL	\N	\N	2026-05-07 10:36:47.88975+00	2026-05-07 10:37:06.191625+00	f	\N	\N	2026-05-07 10:36:47.841617+00	2026-05-07 10:36:47.841624+00	模板验证 23	5	NORMAL
31	OCR-1778249436621	0	VALIDATION	MANUAL	\N	\N	\N	7	\N	1	0	0	1	0	FAILED	100.00	NORMAL	\N	\N	2026-05-08 14:10:36.693634+00	2026-05-08 14:10:37.310673+00	f	\N	\N	2026-05-08 14:10:36.621672+00	2026-05-08 14:10:36.621679+00	模板验证 33	5	NORMAL
34	OCR-1778249731058	0	VALIDATION	MANUAL	\N	\N	\N	7	\N	1	0	0	1	0	FAILED	100.00	NORMAL	\N	\N	2026-05-08 14:15:31.108825+00	2026-05-08 14:15:31.273846+00	f	\N	\N	2026-05-08 14:15:31.058955+00	2026-05-08 14:15:31.058963+00	模板验证 34	5	NORMAL
47	OCR-1778250740228	0	VALIDATION	MANUAL	\N	\N	\N	7	\N	1	1	0	0	0	COMPLETED	100.00	NORMAL	\N	\N	2026-05-08 14:32:20.259011+00	2026-05-08 14:37:18.352386+00	f	\N	\N	2026-05-08 14:32:20.228271+00	2026-05-08 14:32:20.228279+00	模板验证 37	5	NORMAL
48	OCR-1778250950092	0	VALIDATION	MANUAL	\N	\N	\N	7	\N	1	1	0	0	0	COMPLETED	100.00	NORMAL	\N	\N	2026-05-08 14:35:50.192982+00	2026-05-08 14:37:18.353336+00	f	\N	\N	2026-05-08 14:35:50.092769+00	2026-05-08 14:35:50.092776+00	模板验证 38	5	NORMAL
49	OCR-1778251498616	0	VALIDATION	MANUAL	\N	\N	\N	7	\N	1	1	0	0	0	COMPLETED	100.00	NORMAL	\N	\N	2026-05-08 14:44:58.716717+00	2026-05-08 14:45:10.102636+00	f	\N	\N	2026-05-08 14:44:58.616466+00	2026-05-08 14:44:58.616473+00	模板验证 39	5	NORMAL
57	OCR-1778343170571	0	VALIDATION	MANUAL	\N	\N	\N	8	\N	1	0	0	1	0	FAILED	100.00	NORMAL	\N	\N	2026-05-09 16:12:50.623365+00	2026-05-09 16:12:51.201982+00	f	\N	\N	2026-05-09 16:12:50.571632+00	2026-05-09 16:12:50.571639+00	模板验证 44	5	NORMAL
50	OCR-1778251706560	0	VALIDATION	MANUAL	\N	\N	\N	7	\N	1	1	0	0	0	COMPLETED	100.00	NORMAL	\N	\N	2026-05-08 14:48:26.644865+00	2026-05-08 14:48:30.186774+00	f	\N	\N	2026-05-08 14:48:26.560465+00	2026-05-08 14:48:26.560473+00	模板验证 40	5	NORMAL
51	OCR-1778251726231	0	VALIDATION	MANUAL	\N	\N	\N	7	\N	1	1	0	0	0	COMPLETED	100.00	NORMAL	\N	\N	2026-05-08 14:48:46.264259+00	2026-05-08 14:48:49.668774+00	f	\N	\N	2026-05-08 14:48:46.231282+00	2026-05-08 14:48:46.231288+00	模板验证 41	5	NORMAL
52	OCR-1778251804122	0	VALIDATION	MANUAL	\N	\N	\N	7	\N	1	1	0	0	0	COMPLETED	100.00	NORMAL	\N	\N	2026-05-08 14:50:04.202414+00	2026-05-08 14:50:07.87634+00	f	\N	\N	2026-05-08 14:50:04.122627+00	2026-05-08 14:50:04.122634+00	模板验证 42	5	NORMAL
61	OCR-1778345392928	0	VALIDATION	MANUAL	\N	\N	\N	8	\N	1	0	0	1	0	FAILED	100.00	NORMAL	\N	\N	2026-05-09 16:49:52.957363+00	2026-05-09 16:49:53.0944+00	f	\N	\N	2026-05-09 16:49:52.92885+00	2026-05-09 16:49:52.928858+00	模板验证 48	5	NORMAL
58	OCR-1778344181255	0	VALIDATION	MANUAL	\N	\N	\N	8	\N	1	0	0	1	0	FAILED	100.00	NORMAL	\N	\N	2026-05-09 16:29:41.305646+00	2026-05-09 16:29:41.593536+00	f	\N	\N	2026-05-09 16:29:41.255783+00	2026-05-09 16:29:41.255791+00	模板验证 45	5	NORMAL
59	OCR-1778344193970	0	VALIDATION	MANUAL	\N	\N	\N	8	\N	1	0	0	1	0	FAILED	100.00	NORMAL	\N	\N	2026-05-09 16:29:53.99985+00	2026-05-09 16:29:54.119378+00	f	\N	\N	2026-05-09 16:29:53.970113+00	2026-05-09 16:29:53.97012+00	模板验证 46	5	NORMAL
60	OCR-1778345374170	0	VALIDATION	MANUAL	\N	\N	\N	8	\N	1	0	0	1	0	FAILED	100.00	NORMAL	\N	\N	2026-05-09 16:49:34.21759+00	2026-05-09 16:49:34.523257+00	f	\N	\N	2026-05-09 16:49:34.170713+00	2026-05-09 16:49:34.170721+00	模板验证 47	5	NORMAL
70	OCR-E2E-20260509181756	1	BATCH	MANUAL	BIZ-E2E-20260509181756	148	CURRENT_CERT	8	30	1	1	1	0	0	COMPLETED	100.00	0	\N	\N	\N	\N	f	\N	1	2026-05-09 18:17:56.054409+00	2026-05-09 18:17:56.054409+00	E2E全流程自动化任务	5	NORMAL
62	OCR-1778345402337	0	VALIDATION	MANUAL	\N	\N	\N	8	\N	1	0	0	1	0	FAILED	100.00	NORMAL	\N	\N	2026-05-09 16:50:02.367593+00	2026-05-09 16:50:02.494589+00	f	\N	\N	2026-05-09 16:50:02.337388+00	2026-05-09 16:50:02.337393+00	模板验证 49	5	NORMAL
63	OCR-1778346109364	0	VALIDATION	MANUAL	\N	\N	\N	8	\N	1	1	0	0	0	COMPLETED	100.00	NORMAL	\N	\N	2026-05-09 17:01:49.407689+00	2026-05-09 17:02:02.35283+00	f	\N	\N	2026-05-09 17:01:49.364653+00	2026-05-09 17:01:49.36466+00	模板验证 50	5	NORMAL
71	OCR-1778397342847	0	VALIDATION	MANUAL	\N	\N	\N	9	\N	1	1	0	0	0	COMPLETED	100.00	NORMAL	\N	\N	2026-05-10 07:15:42.902045+00	2026-05-10 07:15:54.231681+00	f	\N	\N	2026-05-10 07:15:42.848187+00	2026-05-10 07:15:42.848195+00	模板验证 51	5	NORMAL
74	OCR-1778404939479	0	VALIDATION	MANUAL	\N	\N	\N	10	\N	1	1	0	0	0	COMPLETED	100.00	NORMAL	\N	\N	2026-05-10 09:22:19.535515+00	2026-05-10 09:22:31.410952+00	f	\N	\N	2026-05-10 09:22:19.480011+00	2026-05-10 09:22:19.480032+00	模板验证 52	5	NORMAL
75	OCR-1778405107751	0	VALIDATION	MANUAL	\N	\N	\N	10	\N	1	1	0	0	0	COMPLETED	100.00	NORMAL	\N	\N	2026-05-10 09:25:07.855945+00	2026-05-10 09:25:09.559972+00	f	\N	\N	2026-05-10 09:25:07.752056+00	2026-05-10 09:25:07.752066+00	模板验证 53	5	NORMAL
76	OCR-1778405239308	0	VALIDATION	MANUAL	\N	\N	\N	10	\N	1	1	0	0	0	COMPLETED	100.00	NORMAL	\N	\N	2026-05-10 09:27:19.420438+00	2026-05-10 09:27:22.373373+00	f	\N	\N	2026-05-10 09:27:19.30911+00	2026-05-10 09:27:19.309118+00	模板验证 54	5	NORMAL
78	OCR-1778516712068	2	BATCH	MANUAL	\N	\N	\N	1	\N	2	0	0	2	0	FAILED	100.00	NORMAL	\N	\N	2026-05-11 16:25:12.132125+00	2026-05-11 16:25:12.586937+00	f	\N	\N	2026-05-11 16:25:12.068246+00	2026-05-11 16:25:12.068254+00	\N	5	NORMAL
79	OCR-1778547698488	2	BATCH	MANUAL	\N	\N	\N	1	\N	8	8	0	0	0	COMPLETED	100.00	NORMAL	\N	\N	2026-05-12 01:01:38.615607+00	2026-05-12 01:04:02.400958+00	f	\N	\N	2026-05-12 01:01:38.489549+00	2026-05-12 01:01:38.489562+00	\N	5	NORMAL
80	OCR-1778561504396	2	BATCH	MANUAL	\N	\N	\N	1	\N	8	8	0	0	0	COMPLETED	100.00	NORMAL	\N	\N	2026-05-12 04:51:44.446759+00	2026-05-12 04:53:14.804402+00	f	\N	\N	2026-05-12 04:51:44.397445+00	2026-05-12 04:51:44.397459+00	\N	5	NORMAL
81	OCR-1778569543939	2	BATCH	MANUAL	\N	\N	\N	1	\N	8	8	0	0	0	COMPLETED	100.00	NORMAL	\N	\N	2026-05-12 07:05:43.980781+00	2026-05-12 07:07:19.198368+00	f	\N	\N	2026-05-12 07:05:43.940127+00	2026-05-12 07:05:43.940141+00	\N	5	NORMAL
82	OCR-1778570191824	2	BATCH	MANUAL	\N	\N	\N	1	\N	2	2	0	0	0	COMPLETED	100.00	NORMAL	\N	\N	2026-05-12 07:16:31.865593+00	2026-05-12 07:17:01.940515+00	f	\N	\N	2026-05-12 07:16:31.825581+00	2026-05-12 07:16:31.825596+00	\N	5	NORMAL
\.


--
-- Data for Name: bdc_ocr_task_his; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_ocr_task_his (id, original_task_id, task_no, division_id, task_type, task_mode, business_id, batch_id, archive_type, template_id, template_version_id, total_count, completed_count, success_count, failed_count, cancelled_count, status, progress, started_at, completed_at, created_by, created_at, archived_at) FROM stdin;
\.


--
-- Data for Name: bdc_ocr_template; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_ocr_template (id, name, archive_type, description, model_name, system_prompt, user_prompt, output_schema, status, current_version, is_deleted, deleted_at, created_by, created_at, updated_at, archive_id, workflow_id, model_provider, division_id) FROM stdin;
7	现权证 OCR 模板 v1.0-4	CURRENT_CERT		glm-ocr:latest	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 现不动产权证号：提取不动产权证号的内容，包含“第”和“号”的内容\n- 房屋所有权人：提取房屋所有权人的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}]}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "xian_bu_dong_chan_quan_zheng_hao", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5"}]}}	DRAFT	10	f	\N	\N	2026-05-08 11:07:40.617155+00	2026-05-08 14:50:04.098486+00	136	\N	OLLAMA	\N
3	测试模板6	contract	\N	qwen-vl	\N	\N	null	DRAFT	1	f	\N	\N	2026-05-07 07:31:55.382715+00	2026-05-07 07:31:55.382724+00	\N	\N	OLLAMA	\N
4	现权证 OCR 模板 v1.0	CURRENT_CERT		glm-ocr-v1.0	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况、总层数\n\n提取关键字说明：\n\n- 建筑面积：提取建筑面积的内容\n- 现不动产权证号：提取现不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 总层数：提取房屋总层数的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}]}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "xian_bu_dong_chan_quan_zheng_hao", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5"}]}, "total_floors": {"type": "number", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570", "mappings": [{"label": "\\u603b\\u5c42\\u6570", "json_key": "zong_ceng_shu", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570"}]}}	DRAFT	1	f	\N	\N	2026-05-07 08:02:30.915852+00	2026-05-07 08:02:30.915871+00	17	\N	OLLAMA	\N
2	身份证OCR模板	ID_CARD	用于识别二代身份证	glm-ocr-v1.0	你是一个专业的身份证OCR识别助手...	请识别这张身份证图片中的所有字段...	{"type": "object", "properties": {"name": {"type": "string"}, "id_card_no": {"type": "string"}, "address": {"type": "string"}},"required": ["name", "id_card_no"]}	OFFICIAL	1	f	\N	1	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	\N	\N	OLLAMA	\N
6	现权证 OCR 模板 v1.0-3	CURRENT_CERT		glm-ocr-v1.0	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取现不动产权证号、登记时间、房屋共有情况、总层数\n\n提取关键字说明：\n\n- 现不动产权证号：提取现不动产权证号的内容\n- 登记时间：提取登记时间的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 总层数：提取房屋总层数的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "xian_bu_dong_chan_quan_zheng_hao", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5"}]}, "total_floors": {"type": "number", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570", "mappings": [{"label": "\\u603b\\u5c42\\u6570", "json_key": "zong_ceng_shu", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570"}]}}	DRAFT	3	t	2026-05-10 07:32:07.341876+00	\N	2026-05-08 09:55:54.935871+00	2026-05-08 10:06:14.909974+00	133	\N	OLLAMA	\N
8	现权证 OCR 模板 v1.0-001	CURRENT_CERT	\N	glm-ocr:latest	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、竣工日期、不动产权证号、房屋所有权人、登记时间、坐落、证件种类、证件号、房屋共有情况、房屋结构\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 竣工日期：提取房屋竣工日期的内容，格式为 YYYY-MM-DD\n- 不动产权证号：提取不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 证件种类：提取证件种类的内容\n- 证件号：提取证件号码的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 房屋结构：提取房屋结构的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "extraction_result": {"field_name": "\\u5efa\\u7b51\\u9762\\u79ef", "keyword_name": "\\u5efa\\u7b51\\u9762\\u79ef", "recognized_value": "", "bbox": null, "page": null}}]}, "completion_date": {"type": "date", "description": "\\u623f\\u5c4b\\u7ae3\\u5de5\\u65e5\\u671f", "mappings": [{"label": "\\u7ae3\\u5de5\\u65e5\\u671f", "json_key": "jun_gong_ri_qi", "description": "\\u623f\\u5c4b\\u7ae3\\u5de5\\u65e5\\u671f", "extraction_result": {"field_name": "\\u7ae3\\u5de5\\u65e5\\u671f", "keyword_name": "\\u7ae3\\u5de5\\u65e5\\u671f", "recognized_value": "", "bbox": null, "page": null}}]}, "certificate_no": {"type": "text", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "bu_dong_chan_quan_zheng_hao", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "extraction_result": {"field_name": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "keyword_name": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "recognized_value": "", "bbox": null, "page": null}}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "keyword_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "recognized_value": "", "bbox": null, "page": null}}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "extraction_result": {"field_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "keyword_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "recognized_value": "", "bbox": null, "page": null}}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "extraction_result": {"field_name": "\\u5750\\u843d", "keyword_name": "\\u5750\\u843d", "recognized_value": "", "bbox": null, "page": null}}]}, "document_type": {"type": "enum", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "enum": [0, 1, 2, 3], "mappings": [{"label": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "json_key": "zheng_jian_zhong_lei", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "extraction_result": {"field_name": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "keyword_name": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "recognized_value": "", "bbox": null, "page": null}}]}, "document_no": {"type": "text", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801", "mappings": [{"label": "\\u8bc1\\u4ef6\\u53f7", "json_key": "zheng_jian_hao", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801", "extraction_result": {"field_name": "\\u8bc1\\u4ef6\\u53f7", "keyword_name": "\\u8bc1\\u4ef6\\u53f7", "recognized_value": "", "bbox": null, "page": null}}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "keyword_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "recognized_value": "", "bbox": null, "page": null}}]}, "building_structure": {"type": "enum", "description": "\\u623f\\u5c4b\\u7ed3\\u6784", "enum": [0, 1, 2, 3], "mappings": [{"label": "\\u623f\\u5c4b\\u7ed3\\u6784", "json_key": "fang_wu_jie_gou", "description": "\\u623f\\u5c4b\\u7ed3\\u6784", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u7ed3\\u6784", "keyword_name": "\\u623f\\u5c4b\\u7ed3\\u6784", "recognized_value": "", "bbox": null, "page": null}}]}}	DRAFT	8	f	\N	\N	2026-05-09 16:12:48.241818+00	2026-05-09 17:29:47.519636+00	\N	\N	OLLAMA	\N
9	现权证 OCR 模板 v1.0-002	CURRENT_CERT	\N	glm-ocr:latest	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况、总层数\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 不动产权证号：提取不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 总层数：提取房屋总层数的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "extraction_result": {"field_name": "\\u5efa\\u7b51\\u9762\\u79ef", "keyword_name": "\\u5efa\\u7b51\\u9762\\u79ef", "recognized_value": "", "bbox": null, "page": null}}]}, "certificate_no": {"type": "text", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "bu_dong_chan_quan_zheng_hao", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "extraction_result": {"field_name": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "keyword_name": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "recognized_value": "", "bbox": null, "page": null}}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "keyword_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "recognized_value": "", "bbox": null, "page": null}}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "extraction_result": {"field_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "keyword_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "recognized_value": "", "bbox": null, "page": null}}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "extraction_result": {"field_name": "\\u5750\\u843d", "keyword_name": "\\u5750\\u843d", "recognized_value": "", "bbox": null, "page": null}}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "keyword_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "recognized_value": "", "bbox": null, "page": null}}]}, "total_floors": {"type": "number", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570", "mappings": [{"label": "\\u603b\\u5c42\\u6570", "json_key": "zong_ceng_shu", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570", "extraction_result": {"field_name": "\\u603b\\u5c42\\u6570", "keyword_name": "\\u603b\\u5c42\\u6570", "recognized_value": "", "bbox": null, "page": null}}]}}	DRAFT	2	f	\N	\N	2026-05-10 07:15:33.033165+00	2026-05-10 07:15:42.780252+00	\N	\N	OLLAMA	\N
5	现权证 OCR 模板 v1.0-2	CURRENT_CERT		glm-ocr-v1.0	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况、总层数\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 现不动产权证号：提取现不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 总层数：提取房屋总层数的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}]}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "xian_bu_dong_chan_quan_zheng_hao", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5"}]}, "total_floors": {"type": "number", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570", "mappings": [{"label": "\\u603b\\u5c42\\u6570", "json_key": "zong_ceng_shu", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570"}]}}	DRAFT	10	t	2026-05-10 07:32:12.674704+00	\N	2026-05-07 08:12:02.391213+00	2026-05-08 09:53:35.030597+00	22	\N	OLLAMA	\N
10	现权证 OCR 模板 v1.0-003	CURRENT_CERT	\N	glm-ocr:latest	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、房屋所有权人、坐落、证件种类、证件号、房屋结构、共有情况、现不动产权证号\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 坐落：提取房屋坐落地址的内容\n- 证件种类：提取证件种类的内容\n- 证件号：提取证件号码的内容\n- 房屋结构：提取房屋结构的内容\n- 共有情况：提取共有情况的内容\n- 现不动产权证号：提取不动产权证号的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "text", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "extraction_result": {"field_name": "\\u5efa\\u7b51\\u9762\\u79ef", "keyword_name": "\\u5efa\\u7b51\\u9762\\u79ef", "recognized_value": "", "bbox": null, "page": null}}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "keyword_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "recognized_value": "", "bbox": null, "page": null}}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "extraction_result": {"field_name": "\\u5750\\u843d", "keyword_name": "\\u5750\\u843d", "recognized_value": "", "bbox": null, "page": null}}]}, "document_type": {"type": "text", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "mappings": [{"label": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "json_key": "zheng_jian_zhong_lei", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "extraction_result": {"field_name": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "keyword_name": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "recognized_value": "", "bbox": null, "page": null}}]}, "document_no": {"type": "text", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801", "mappings": [{"label": "\\u8bc1\\u4ef6\\u53f7", "json_key": "zheng_jian_hao", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801", "extraction_result": {"field_name": "\\u8bc1\\u4ef6\\u53f7", "keyword_name": "\\u8bc1\\u4ef6\\u53f7", "recognized_value": "", "bbox": null, "page": null}}]}, "building_structure": {"type": "text", "description": "\\u623f\\u5c4b\\u7ed3\\u6784", "mappings": [{"label": "\\u623f\\u5c4b\\u7ed3\\u6784", "json_key": "fang_wu_jie_gou", "description": "\\u623f\\u5c4b\\u7ed3\\u6784", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u7ed3\\u6784", "keyword_name": "\\u623f\\u5c4b\\u7ed3\\u6784", "recognized_value": "", "bbox": null, "page": null}}]}, "co_ownership_type": {"type": "text", "description": "\\u5171\\u6709\\u60c5\\u51b5", "mappings": [{"label": "\\u5171\\u6709\\u60c5\\u51b5", "json_key": "gong_you_qing_kuang", "description": "\\u5171\\u6709\\u60c5\\u51b5", "extraction_result": {"field_name": "\\u5171\\u6709\\u60c5\\u51b5", "keyword_name": "\\u5171\\u6709\\u60c5\\u51b5", "recognized_value": "", "bbox": null, "page": null}}]}, "current_certificate_no": {"type": "text", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "xian_bu_dong_chan_quan_zheng_hao", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "extraction_result": {"field_name": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "keyword_name": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "recognized_value": "", "bbox": null, "page": null}}]}}	DRAFT	4	f	\N	\N	2026-05-10 09:22:17.115779+00	2026-05-10 09:28:03.479764+00	\N	\N	OLLAMA	\N
1	维修合同OCR模板	MAINTENANCE_CONTRACT	用于识别维修合同的关键字段	glm-ocr:latest	## Role\\n你是一位有多年经验的OCR识别专家。\\n## Goal\\n按照JSON SCHEMA要求输出结果。	你将收到一组图片和一个JSON SCHEMA，请严格按照JSON Schema的字段定义，从图片中提取对应信息，并输出符合该Schema的JSON结果。注意page用于标识上传图片序号，不是文档原始页码，也不是图片内容中显示的页码。\n\n提取维修合同中的所有字段信息，包括合同编号、甲乙双方信息、房屋坐落、面积等。\n\nJSON SCHEMA内容如下：\n{\n  "type": "object",\n  "properties": {\n    "合同编号": {"type": "object", "properties": {"name": {"type": "string"}, "value": {"type": "string"}, "bbox": {"type": "array"}, "page": {"type": "number"}}, "required": ["name", "value", "bbox", "page"]},\n    "合同日期": {"type": "object", "properties": {"name": {"type": "string"}, "value": {"type": "string"}, "bbox": {"type": "array"}, "page": {"type": "number"}}, "required": ["name", "value", "bbox", "page"]},\n    "不动产坐落": {"type": "object", "properties": {"name": {"type": "string"}, "value": {"type": "string"}, "bbox": {"type": "array"}, "page": {"type": "number"}}, "required": ["name", "value", "bbox", "page"]},\n    "甲方名称": {"type": "object", "properties": {"name": {"type": "string"}, "value": {"type": "string"}, "bbox": {"type": "array"}, "page": {"type": "number"}}, "required": ["name", "value", "bbox", "page"]},\n    "甲方证件号": {"type": "object", "properties": {"name": {"type": "string"}, "value": {"type": "string"}, "bbox": {"type": "array"}, "page": {"type": "number"}}, "required": ["name", "value", "bbox", "page"]},\n    "乙方名称": {"type": "object", "properties": {"name": {"type": "string"}, "value": {"type": "string"}, "bbox": {"type": "array"}, "page": {"type": "number"}}, "required": ["name", "value", "bbox", "page"]},\n    "乙方证件号": {"type": "object", "properties": {"name": {"type": "string"}, "value": {"type": "string"}, "bbox": {"type": "array"}, "page": {"type": "number"}}, "required": ["name", "value", "bbox", "page"]},\n    "建筑面积": {"type": "object", "properties": {"name": {"type": "string"}, "value": {"type": "string"}, "bbox": {"type": "array"}, "page": {"type": "number"}}, "required": ["name", "value", "bbox", "page"]},\n    "成交价格": {"type": "object", "properties": {"name": {"type": "string"}, "value": {"type": "string"}, "bbox": {"type": "array"}, "page": {"type": "number"}}, "required": ["name", "value", "bbox", "page"]}\n  },\n  "required": ["合同编号", "合同日期", "不动产坐落", "甲方名称", "乙方名称"]\n}	{"type":"object","properties":{"合同编号":{"type":["object","null"],"description":"提取合同编号的内容","properties":{"name":{"type":"string","description":"字段在图像中的名称"},"value":{"type":"string"},"bbox":{"type":"array","items":{"type":"number"},"minItems":4,"maxItems":4},"page":{"type":"number","minimum":1}},"required":["name","value","bbox","page"]},"合同日期":{"type":["object","null"],"description":"提取合同签订日期的内容","properties":{"name":{"type":"string"},"value":{"type":"string"},"bbox":{"type":"array","items":{"type":"number"},"minItems":4,"maxItems":4},"page":{"type":"number","minimum":1}},"required":["name","value","bbox","page"]},"不动产坐落":{"type":["object","null"],"description":"提取房屋坐落地址的内容","properties":{"name":{"type":"string"},"value":{"type":"string"},"bbox":{"type":"array","items":{"type":"number"},"minItems":4,"maxItems":4},"page":{"type":"number","minimum":1}},"required":["name","value","bbox","page"]},"甲方名称":{"type":["object","null"],"description":"提取合同甲方/出让人/转让人的名称","properties":{"name":{"type":"string"},"value":{"type":"string"},"bbox":{"type":"array","items":{"type":"number"},"minItems":4,"maxItems":4},"page":{"type":"number","minimum":1}},"required":["name","value","bbox","page"]},"甲方证件号":{"type":["object","null"],"description":"提取甲方的证件号码","properties":{"name":{"type":"string"},"value":{"type":"string"},"bbox":{"type":"array","items":{"type":"number"},"minItems":4,"maxItems":4},"page":{"type":"number","minimum":1}},"required":["name","value","bbox","page"]},"乙方名称":{"type":["object","null"],"description":"提取合同乙方/受让人/权利人的名称","properties":{"name":{"type":"string"},"value":{"type":"string"},"bbox":{"type":"array","items":{"type":"number"},"minItems":4,"maxItems":4},"page":{"type":"number","minimum":1}},"required":["name","value","bbox","page"]},"乙方证件号":{"type":["object","null"],"description":"提取乙方的证件号码","properties":{"name":{"type":"string"},"value":{"type":"string"},"bbox":{"type":"array","items":{"type":"number"},"minItems":4,"maxItems":4},"page":{"type":"number","minimum":1}},"required":["name","value","bbox","page"]},"建筑面积":{"type":["object","null"],"description":"提取房屋建筑面积的内容","properties":{"name":{"type":"string"},"value":{"type":"string"},"bbox":{"type":"array","items":{"type":"number"},"minItems":4,"maxItems":4},"page":{"type":"number","minimum":1}},"required":["name","value","bbox","page"]},"成交价格":{"type":["object","null"],"description":"提取房屋成交价格的内容","properties":{"name":{"type":"string"},"value":{"type":"string"},"bbox":{"type":"array","items":{"type":"number"},"minItems":4,"maxItems":4},"page":{"type":"number","minimum":1}},"required":["name","value","bbox","page"]}},"required":["合同编号","合同日期","不动产坐落","甲方名称","乙方名称"],"additionalProperties":false}	OFFICIAL	1	f	\N	1	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	\N	\N	OLLAMA	\N
\.


--
-- Data for Name: bdc_permission; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_permission (id, perm_code, perm_name, resource_type, action, description, created_at, is_deleted, deleted_at) FROM stdin;
1	ocr:template:create	创建OCR模板	ocr	create	创建新的OCR模板	2026-04-24 14:06:57.274795+00	f	\N
2	ocr:template:read	查看OCR模板	ocr	read	查看OCR模板详情	2026-04-24 14:06:57.274795+00	f	\N
3	ocr:template:update	更新OCR模板	ocr	update	修改OCR模板配置	2026-04-24 14:06:57.274795+00	f	\N
4	ocr:template:delete	删除OCR模板	ocr	delete	删除OCR模板	2026-04-24 14:06:57.274795+00	f	\N
5	ocr:task:create	创建OCR任务	ocr	create	创建OCR识别任务	2026-04-24 14:06:57.274795+00	f	\N
6	ocr:task:read	查看OCR任务	ocr	read	查看任务列表和详情	2026-04-24 14:06:57.274795+00	f	\N
7	ocr:task:cancel	取消OCR任务	ocr	cancel	取消进行中的任务	2026-04-24 14:06:57.274795+00	f	\N
8	ocr:result:read	查看OCR结果	ocr	read	查看OCR识别结果	2026-04-24 14:06:57.274795+00	f	\N
9	ocr:result:edit	编辑OCR结果	ocr	edit	编辑OCR识别结果	2026-04-24 14:06:57.274795+00	f	\N
10	ocr:result:audit	审核OCR结果	ocr	audit	审核OCR识别结果	2026-04-24 14:06:57.274795+00	f	\N
11	archive:batch:create	创建档案批次	archive	create	创建新的档案批次	2026-04-24 14:06:57.274795+00	f	\N
12	archive:batch:read	查看档案批次	archive	read	查看批次列表和详情	2026-04-24 14:06:57.274795+00	f	\N
13	archive:batch:update	更新档案批次	archive	update	修改批次配置	2026-04-24 14:06:57.274795+00	f	\N
14	archive:batch:delete	删除档案批次	archive	delete	删除档案批次	2026-04-24 14:06:57.274795+00	f	\N
15	datasource:create	创建数据源	datasource	create	创建新的数据源配置	2026-04-24 14:06:57.274795+00	f	\N
16	datasource:read	查看数据源	datasource	read	查看数据源列表	2026-04-24 14:06:57.274795+00	f	\N
17	user:create	创建用户	user	create	创建新用户	2026-04-24 14:06:57.274795+00	f	\N
18	user:read	查看用户	user	read	查看用户列表	2026-04-24 14:06:57.274795+00	f	\N
19	system:config:read	查看系统配置	system	read	查看系统参数	2026-04-24 14:06:57.274795+00	f	\N
20	ocr:review:audit	审阅工作台	ocr	audit	OCR审阅工作台访问权限	2026-05-09 03:02:34.972685+00	f	\N
\.


--
-- Data for Name: bdc_prompt_template; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_prompt_template (id, template_name, template_type, content, archive_type, is_public, division_id, is_active, created_by, created_at, updated_at, name, description, system_prompt, user_prompt, category, is_default, is_deleted, deleted_at) FROM stdin;
\.


--
-- Data for Name: bdc_role; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_role (id, role_code, role_name, description, is_system, created_at, updated_at, is_deleted, deleted_at) FROM stdin;
1	admin	系统管理员	系统管理员，拥有所有权限	t	2026-04-24 14:06:57.274795+00	2026-04-24 14:06:57.274795+00	f	\N
2	data_editor	数据编辑员	负责OCR数据编辑和提交	f	2026-04-24 14:06:57.274795+00	2026-04-24 14:06:57.274795+00	f	\N
3	data_auditor	数据审核员	负责审核OCR识别结果	f	2026-04-24 14:06:57.274795+00	2026-04-24 14:06:57.274795+00	f	\N
4	archivist	档案管理员	负责档案管理和批次处理	f	2026-04-24 14:06:57.274795+00	2026-04-24 14:06:57.274795+00	f	\N
5	viewer	查看者	仅可查看数据，无编辑权限	f	2026-04-24 14:06:57.274795+00	2026-04-24 14:06:57.274795+00	f	\N
\.


--
-- Data for Name: bdc_role_menu; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_role_menu (id, role_id, menu_id, created_at) FROM stdin;
1	1	18	2026-05-09 03:02:34.972685+00
2	3	18	2026-05-09 03:02:34.972685+00
3	4	18	2026-05-09 03:02:34.972685+00
\.


--
-- Data for Name: bdc_role_permission; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_role_permission (id, role_id, permission_id, created_at) FROM stdin;
1	1	1	2026-04-24 14:06:57.274795+00
2	1	2	2026-04-24 14:06:57.274795+00
3	1	3	2026-04-24 14:06:57.274795+00
4	1	4	2026-04-24 14:06:57.274795+00
5	1	5	2026-04-24 14:06:57.274795+00
6	1	6	2026-04-24 14:06:57.274795+00
7	1	7	2026-04-24 14:06:57.274795+00
8	1	8	2026-04-24 14:06:57.274795+00
9	1	9	2026-04-24 14:06:57.274795+00
10	1	10	2026-04-24 14:06:57.274795+00
11	1	11	2026-04-24 14:06:57.274795+00
12	1	12	2026-04-24 14:06:57.274795+00
13	1	13	2026-04-24 14:06:57.274795+00
14	1	14	2026-04-24 14:06:57.274795+00
15	1	15	2026-04-24 14:06:57.274795+00
16	1	16	2026-04-24 14:06:57.274795+00
17	1	17	2026-04-24 14:06:57.274795+00
18	1	18	2026-04-24 14:06:57.274795+00
19	1	19	2026-04-24 14:06:57.274795+00
20	4	20	2026-05-09 03:02:34.972685+00
21	1	20	2026-05-09 03:02:34.972685+00
22	3	20	2026-05-09 03:02:34.972685+00
\.


--
-- Data for Name: bdc_system_param; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_system_param (id, param_key, param_value, param_type, description, division_id, is_public, created_at, updated_at) FROM stdin;
1	ocr.max_retry_count	3	NUMBER	OCR任务最大重试次数	\N	t	2026-04-24 14:07:32.107881+00	2026-04-24 14:07:32.107881+00
2	ocr.timeout_seconds	120	NUMBER	OCR任务超时时间（秒）	\N	t	2026-04-24 14:07:32.107881+00	2026-04-24 14:07:32.107881+00
3	ocr.queue.priority.high	ocr.priority.high	STRING	高优先级队列名称	\N	t	2026-04-24 14:07:32.107881+00	2026-04-24 14:07:32.107881+00
4	ocr.queue.priority.normal	ocr.priority.normal	STRING	普通优先级队列名称	\N	t	2026-04-24 14:07:32.107881+00	2026-04-24 14:07:32.107881+00
5	storage.minio.bucket	bdc-aiop-docs	STRING	MinIO存储桶名称	\N	t	2026-04-24 14:07:32.107881+00	2026-04-24 14:07:32.107881+00
6	archive.batch.max_size	1000	NUMBER	批次最大档案数量	\N	t	2026-04-24 14:07:32.107881+00	2026-04-24 14:07:32.107881+00
7	session.token_expire_minutes	480	NUMBER	会话Token过期时间（分钟）	\N	t	2026-04-24 14:07:32.107881+00	2026-04-24 14:07:32.107881+00
\.


--
-- Data for Name: bdc_template_field; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_template_field (id, version_id, business_field_id, field_priority, archive_type_priority, is_required, sort_order, created_at, updated_at, business_field_name, field_type, description, enum_values, division_id) FROM stdin;
1	1	1	1	1	t	1	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	\N	\N	\N	\N	0
2	1	2	2	1	t	2	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	\N	\N	\N	\N	0
3	1	4	3	2	f	3	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	\N	\N	\N	\N	0
4	2	12	1	1	t	1	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	\N	\N	\N	\N	0
\.


--
-- Data for Name: bdc_template_field_mapping; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_template_field_mapping (id, template_field_id, source_field_key, priority, mapping_type, transform_rule, created_at, division_id) FROM stdin;
\.


--
-- Data for Name: bdc_template_history; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_template_history (id, template_id, action, operator_id, detail, version, created_at, division_id) FROM stdin;
\.


--
-- Data for Name: bdc_template_validation; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_template_validation (id, template_id, archive_id, division_id, status, ocr_result_json, mapped_result_json, satisfaction_rating, satisfaction_feedback, validated_by, validated_at, created_by, created_at, updated_at, task_id, is_deleted, deleted_at, progress) FROM stdin;
1	1	1	2	SUCCESS	{"contract_no": "BDC20240300001", "contract_date": "2024-03-15"}	\N	SATISFIED	识别效果良好	4	2026-04-24 14:08:21.637709+00	1	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	\N	f	\N	0.00
2	2	5	3	SUCCESS	{"name": "张三"}	\N	SATISFIED	身份证识别准确	4	2026-04-24 14:08:21.637709+00	1	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	\N	f	\N	0.00
38	7	136	0	success	{"fields": [{"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "field_value": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "confidence": null}, {"field_name": "\\u5171\\u6709\\u60c5\\u51b5", "field_value": "\\u6309\\u4efd\\u5171\\u6709", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u5750\\u843d", "field_value": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "confidence": null}, {"field_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "field_value": "2009-03-30", "confidence": null}, {"field_name": "\\u5750\\u843d", "field_value": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "field_value": "\\u6309\\u4efd\\u5171\\u6709", "confidence": null}, {"field_name": "\\u89c4\\u5212\\u7528\\u9014", "field_value": "\\u4f4f\\u5b85", "confidence": null}], "raw_json": {"\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "\\u5171\\u6709\\u60c5\\u51b5": "\\u6309\\u4efd\\u5171\\u6709", "\\u623f\\u5c4b\\u5750\\u843d": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "\\u767b\\u8bb0\\u65f6\\u95f4": "2009-03-30", "\\u5750\\u843d": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5": "\\u6309\\u4efd\\u5171\\u6709", "\\u89c4\\u5212\\u7528\\u9014": "\\u4f4f\\u5b85", "\\u623f\\u5c4b\\u72b6\\u51b5": {"\\u603b\\u5c42\\u6570": "3(-1)", "\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "360.50", "\\u5957\\u5185\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "343.64", "\\u5176\\u4ed6": ""}, "\\u571f\\u5730\\u72b6\\u51b5": {"\\u5730\\u53f7": "", "\\u571f\\u5730\\u4f7f\\u7528\\u6743\\u53d6\\u5f97\\u65b9\\u5f0f": "", "\\u571f\\u5730\\u4f7f\\u7528\\u5e74\\u9650": ""}}, "bboxes": []}	\N	\N	\N	\N	\N	\N	2026-05-08 14:35:50.018367+00	2026-05-08 14:35:50.018376+00	48	f	\N	100.00
12	5	20	1	failed	null	\N	\N	\N	\N	\N	\N	2026-05-07 10:23:45.038907+00	2026-05-07 10:23:45.038913+00	8	f	\N	100.00
17	5	22	1	failed	null	\N	\N	\N	\N	\N	\N	2026-05-07 10:27:41.526164+00	2026-05-07 10:27:41.526172+00	13	f	\N	100.00
18	5	22	1	failed	null	\N	\N	\N	\N	\N	\N	2026-05-07 10:29:49.946702+00	2026-05-07 10:29:49.946713+00	14	f	\N	100.00
39	7	136	0	success	{"fields": [{"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "field_value": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "confidence": null}, {"field_name": "\\u5171\\u6709\\u60c5\\u51b5", "field_value": "\\u6309\\u4efd\\u5171\\u6709", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u5750\\u843d", "field_value": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "confidence": null}, {"field_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "field_value": "2009-03-30", "confidence": null}, {"field_name": "\\u5750\\u843d", "field_value": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "field_value": "\\u6309\\u4efd\\u5171\\u6709", "confidence": null}, {"field_name": "\\u89c4\\u5212\\u7528\\u9014", "field_value": "\\u4f4f\\u5b85", "confidence": null}], "raw_json": {"\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "\\u5171\\u6709\\u60c5\\u51b5": "\\u6309\\u4efd\\u5171\\u6709", "\\u623f\\u5c4b\\u5750\\u843d": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "\\u767b\\u8bb0\\u65f6\\u95f4": "2009-03-30", "\\u5750\\u843d": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5": "\\u6309\\u4efd\\u5171\\u6709", "\\u89c4\\u5212\\u7528\\u9014": "\\u4f4f\\u5b85", "\\u623f\\u5c4b\\u72b6\\u51b5": {"\\u603b\\u5c42\\u6570": "3(-1)", "\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "360.50", "\\u5957\\u5185\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "343.64", "\\u5176\\u4ed6": ""}, "\\u571f\\u5730\\u72b6\\u51b5": {"\\u5730\\u53f7": "", "\\u571f\\u5730\\u4f7f\\u7528\\u6743\\u53d6\\u5f97\\u65b9\\u5f0f": "", "\\u571f\\u5730\\u4f7f\\u7528\\u5e74\\u9650": ""}}, "bboxes": []}	\N	\N	\N	\N	\N	\N	2026-05-08 14:44:58.603115+00	2026-05-08 14:44:58.603123+00	49	f	\N	100.00
23	5	22	1	failed	null	\N	\N	\N	\N	\N	\N	2026-05-07 10:36:47.790566+00	2026-05-07 10:36:47.790574+00	15	f	\N	100.00
33	7	136	0	failed	null	\N	\N	\N	\N	\N	\N	2026-05-08 14:10:36.571276+00	2026-05-08 14:10:36.571306+00	31	f	\N	100.00
34	7	136	0	failed	null	\N	\N	\N	\N	\N	\N	2026-05-08 14:15:31.007286+00	2026-05-08 14:15:31.007296+00	34	f	\N	100.00
35	7	136	0	failed	null	\N	\N	\N	\N	\N	\N	2026-05-08 14:30:14.47438+00	2026-05-08 14:30:14.474388+00	45	f	\N	100.00
36	7	136	0	failed	null	\N	\N	\N	\N	\N	\N	2026-05-08 14:30:29.206345+00	2026-05-08 14:30:29.206352+00	46	f	\N	100.00
37	7	136	0	success	{"fields": [{"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "field_value": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "confidence": null}, {"field_name": "\\u5171\\u6709\\u60c5\\u51b5", "field_value": "\\u6309\\u4efd\\u5171\\u6709", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u5750\\u843d", "field_value": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "confidence": null}, {"field_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "field_value": "2009-03-30", "confidence": null}, {"field_name": "\\u5750\\u843d", "field_value": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "field_value": "\\u6309\\u4efd\\u5171\\u6709", "confidence": null}, {"field_name": "\\u89c4\\u5212\\u7528\\u9014", "field_value": "\\u4f4f\\u5b85", "confidence": null}], "raw_json": {"\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "\\u5171\\u6709\\u60c5\\u51b5": "\\u6309\\u4efd\\u5171\\u6709", "\\u623f\\u5c4b\\u5750\\u843d": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "\\u767b\\u8bb0\\u65f6\\u95f4": "2009-03-30", "\\u5750\\u843d": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5": "\\u6309\\u4efd\\u5171\\u6709", "\\u89c4\\u5212\\u7528\\u9014": "\\u4f4f\\u5b85", "\\u623f\\u5c4b\\u72b6\\u51b5": {"\\u603b\\u5c42\\u6570": "3(-1)", "\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "360.50", "\\u5957\\u5185\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "343.64", "\\u5176\\u4ed6": ""}, "\\u571f\\u5730\\u72b6\\u51b5": {"\\u5730\\u53f7": "", "\\u571f\\u5730\\u4f7f\\u7528\\u6743\\u53d6\\u5f97\\u65b9\\u5f0f": "", "\\u571f\\u5730\\u4f7f\\u7528\\u5e74\\u9650": ""}}, "bboxes": []}	\N	\N	\N	\N	\N	\N	2026-05-08 14:32:20.226457+00	2026-05-08 14:32:20.226465+00	47	f	\N	100.00
40	7	136	0	success	{"fields": [{"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "field_value": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "confidence": null}, {"field_name": "\\u5171\\u6709\\u60c5\\u51b5", "field_value": "\\u6309\\u4efd\\u5171\\u6709", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u5750\\u843d", "field_value": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "confidence": null}, {"field_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "field_value": "2009-03-30", "confidence": null}, {"field_name": "\\u5750\\u843d", "field_value": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "field_value": "\\u6309\\u4efd\\u5171\\u6709", "confidence": null}, {"field_name": "\\u89c4\\u5212\\u7528\\u9014", "field_value": "\\u4f4f\\u5b85", "confidence": null}], "raw_json": {"\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "\\u5171\\u6709\\u60c5\\u51b5": "\\u6309\\u4efd\\u5171\\u6709", "\\u623f\\u5c4b\\u5750\\u843d": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "\\u767b\\u8bb0\\u65f6\\u95f4": "2009-03-30", "\\u5750\\u843d": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5": "\\u6309\\u4efd\\u5171\\u6709", "\\u89c4\\u5212\\u7528\\u9014": "\\u4f4f\\u5b85", "\\u623f\\u5c4b\\u72b6\\u51b5": {"\\u603b\\u5c42\\u6570": "3(-1)", "\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "360.50", "\\u5957\\u5185\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "343.64", "\\u5176\\u4ed6": ""}, "\\u571f\\u5730\\u72b6\\u51b5": {"\\u5730\\u53f7": "", "\\u571f\\u5730\\u4f7f\\u7528\\u6743\\u53d6\\u5f97\\u65b9\\u5f0f": "", "\\u571f\\u5730\\u4f7f\\u7528\\u5e74\\u9650": ""}}, "bboxes": []}	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:26.555383+00	2026-05-08 14:48:26.555393+00	50	f	\N	100.00
41	7	136	0	success	{"fields": [{"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "field_value": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "confidence": null}, {"field_name": "\\u5171\\u6709\\u60c5\\u51b5", "field_value": "\\u6309\\u4efd\\u5171\\u6709", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u5750\\u843d", "field_value": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "confidence": null}, {"field_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "field_value": "2009-03-30", "confidence": null}, {"field_name": "\\u5750\\u843d", "field_value": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "field_value": "\\u6309\\u4efd\\u5171\\u6709", "confidence": null}, {"field_name": "\\u89c4\\u5212\\u7528\\u9014", "field_value": "\\u4f4f\\u5b85", "confidence": null}], "raw_json": {"\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "\\u5171\\u6709\\u60c5\\u51b5": "\\u6309\\u4efd\\u5171\\u6709", "\\u623f\\u5c4b\\u5750\\u843d": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "\\u767b\\u8bb0\\u65f6\\u95f4": "2009-03-30", "\\u5750\\u843d": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5": "\\u6309\\u4efd\\u5171\\u6709", "\\u89c4\\u5212\\u7528\\u9014": "\\u4f4f\\u5b85", "\\u623f\\u5c4b\\u72b6\\u51b5": {"\\u603b\\u5c42\\u6570": "3(-1)", "\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "360.50", "\\u5957\\u5185\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "343.64", "\\u5176\\u4ed6": ""}, "\\u571f\\u5730\\u72b6\\u51b5": {"\\u5730\\u53f7": "", "\\u571f\\u5730\\u4f7f\\u7528\\u6743\\u53d6\\u5f97\\u65b9\\u5f0f": "", "\\u571f\\u5730\\u4f7f\\u7528\\u5e74\\u9650": ""}}, "bboxes": []}	\N	\N	\N	\N	\N	\N	2026-05-08 14:48:46.229831+00	2026-05-08 14:48:46.22984+00	51	f	\N	100.00
42	7	136	0	success	{"fields": [{"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "field_value": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "confidence": null}, {"field_name": "\\u5171\\u6709\\u60c5\\u51b5", "field_value": "\\u6309\\u4efd\\u5171\\u6709", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u5750\\u843d", "field_value": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "confidence": null}, {"field_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "field_value": "2009-03-30", "confidence": null}, {"field_name": "\\u5750\\u843d", "field_value": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "field_value": "\\u6309\\u4efd\\u5171\\u6709", "confidence": null}, {"field_name": "\\u89c4\\u5212\\u7528\\u9014", "field_value": "\\u4f4f\\u5b85", "confidence": null}], "raw_json": {"\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "\\u5171\\u6709\\u60c5\\u51b5": "\\u6309\\u4efd\\u5171\\u6709", "\\u623f\\u5c4b\\u5750\\u843d": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "\\u767b\\u8bb0\\u65f6\\u95f4": "2009-03-30", "\\u5750\\u843d": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5": "\\u6309\\u4efd\\u5171\\u6709", "\\u89c4\\u5212\\u7528\\u9014": "\\u4f4f\\u5b85", "\\u623f\\u5c4b\\u72b6\\u51b5": {"\\u603b\\u5c42\\u6570": "3(-1)", "\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "360.50", "\\u5957\\u5185\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "343.64", "\\u5176\\u4ed6": ""}, "\\u571f\\u5730\\u72b6\\u51b5": {"\\u5730\\u53f7": "", "\\u571f\\u5730\\u4f7f\\u7528\\u6743\\u53d6\\u5f97\\u65b9\\u5f0f": "", "\\u571f\\u5730\\u4f7f\\u7528\\u5e74\\u9650": ""}}, "bboxes": []}	\N	\N	\N	\N	\N	\N	2026-05-08 14:50:04.118442+00	2026-05-08 14:50:04.11845+00	52	f	\N	100.00
43	7	136	0	success	{"fields": [{"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "field_value": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "confidence": null}, {"field_name": "\\u5171\\u6709\\u60c5\\u51b5", "field_value": "\\u6309\\u4efd\\u5171\\u6709", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u5750\\u843d", "field_value": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "confidence": null}, {"field_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "field_value": "2009-03-30", "confidence": null}, {"field_name": "\\u5750\\u843d", "field_value": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "field_value": "\\u6309\\u4efd\\u5171\\u6709", "confidence": null}, {"field_name": "\\u89c4\\u5212\\u7528\\u9014", "field_value": "\\u4f4f\\u5b85", "confidence": null}], "raw_json": {"\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "\\u5171\\u6709\\u60c5\\u51b5": "\\u6309\\u4efd\\u5171\\u6709", "\\u623f\\u5c4b\\u5750\\u843d": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "\\u767b\\u8bb0\\u65f6\\u95f4": "2009-03-30", "\\u5750\\u843d": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5": "\\u6309\\u4efd\\u5171\\u6709", "\\u89c4\\u5212\\u7528\\u9014": "\\u4f4f\\u5b85", "\\u623f\\u5c4b\\u72b6\\u51b5": {"\\u603b\\u5c42\\u6570": "3(-1)", "\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "360.50", "\\u5957\\u5185\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "343.64", "\\u5176\\u4ed6": ""}, "\\u571f\\u5730\\u72b6\\u51b5": {"\\u5730\\u53f7": "", "\\u571f\\u5730\\u4f7f\\u7528\\u6743\\u53d6\\u5f97\\u65b9\\u5f0f": "", "\\u571f\\u5730\\u4f7f\\u7528\\u5e74\\u9650": ""}}, "bboxes": []}	\N	\N	\N	\N	\N	\N	2026-05-08 16:45:55.377863+00	2026-05-08 16:45:55.377927+00	53	f	\N	100.00
44	8	140	0	failed	null	\N	\N	\N	\N	\N	\N	2026-05-09 16:12:50.530948+00	2026-05-09 16:12:50.530955+00	57	f	\N	100.00
45	8	141	0	failed	null	\N	\N	\N	\N	\N	\N	2026-05-09 16:29:41.253519+00	2026-05-09 16:29:41.253527+00	58	f	\N	100.00
46	8	142	0	failed	null	\N	\N	\N	\N	\N	\N	2026-05-09 16:29:53.968831+00	2026-05-09 16:29:53.968838+00	59	f	\N	100.00
47	8	138	0	failed	null	\N	\N	\N	\N	\N	\N	2026-05-09 16:49:34.1558+00	2026-05-09 16:49:34.155808+00	60	f	\N	100.00
48	8	138	0	failed	null	\N	\N	\N	\N	\N	\N	2026-05-09 16:49:52.927208+00	2026-05-09 16:49:52.927216+00	61	f	\N	100.00
49	8	138	0	failed	null	\N	\N	\N	\N	\N	\N	2026-05-09 16:50:02.33653+00	2026-05-09 16:50:02.336537+00	62	f	\N	100.00
50	8	143	0	success	{"fields": [{"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "field_value": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "confidence": null}, {"field_name": "\\u5171\\u6709\\u60c5\\u51b5", "field_value": "\\u6309\\u4efd\\u5171\\u6709", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u5750\\u843d", "field_value": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "confidence": null}, {"field_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "field_value": "2009-03-30", "confidence": null}, {"field_name": "\\u5750\\u843d", "field_value": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "confidence": null}, {"field_name": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "field_value": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1", "confidence": null}, {"field_name": "\\u8bc1\\u4ef6\\u53f7", "field_value": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "field_value": "\\u6309\\u4efd\\u5171\\u6709", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u7ed3\\u6784", "field_value": "\\u4f4f\\u5b85", "confidence": null}], "raw_json": {"\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "\\u5171\\u6709\\u60c5\\u51b5": "\\u6309\\u4efd\\u5171\\u6709", "\\u623f\\u5c4b\\u5750\\u843d": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "\\u767b\\u8bb0\\u65f6\\u95f4": "2009-03-30", "\\u5750\\u843d": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "\\u8bc1\\u4ef6\\u79cd\\u7c7b": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1", "\\u8bc1\\u4ef6\\u53f7": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5": "\\u6309\\u4efd\\u5171\\u6709", "\\u623f\\u5c4b\\u7ed3\\u6784": "\\u4f4f\\u5b85"}, "bboxes": []}	\N	\N	\N	\N	\N	\N	2026-05-09 17:01:49.346651+00	2026-05-09 17:01:49.346659+00	63	f	\N	100.00
51	9	186	0	success	{"fields": [{"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "field_value": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "confidence": null}, {"field_name": "\\u5171\\u6709\\u60c5\\u51b5", "field_value": "\\u6309\\u4efd\\u5171\\u6709", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u5750\\u843d", "field_value": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "confidence": null}, {"field_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "field_value": "2009-03-30", "confidence": null}, {"field_name": "\\u5750\\u843d", "field_value": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "field_value": "\\u6309\\u4efd\\u5171\\u6709", "confidence": null}, {"field_name": "\\u603b\\u5c42\\u6570", "field_value": "3(-1)", "confidence": null}, {"field_name": "\\u5efa\\u7b51\\u9762\\u79ef", "field_value": "360.50", "confidence": null}, {"field_name": "\\u5957\\u5185\\u5efa\\u7b51\\u9762\\u79ef", "field_value": "343.64", "confidence": null}, {"field_name": "\\u5176\\u4ed6", "field_value": "", "confidence": null}], "raw_json": {"\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "\\u5171\\u6709\\u60c5\\u51b5": "\\u6309\\u4efd\\u5171\\u6709", "\\u623f\\u5c4b\\u5750\\u843d": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "\\u767b\\u8bb0\\u65f6\\u95f4": "2009-03-30", "\\u5750\\u843d": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5": "\\u6309\\u4efd\\u5171\\u6709", "\\u603b\\u5c42\\u6570": "3(-1)", "\\u5efa\\u7b51\\u9762\\u79ef": "360.50", "\\u5957\\u5185\\u5efa\\u7b51\\u9762\\u79ef": "343.64", "\\u5176\\u4ed6": "", "\\u571f\\u5730\\u72b6\\u51b5": {"\\u5730\\u53f7": "", "\\u571f\\u5730\\u4f7f\\u7528\\u6743\\u53d6\\u5f97\\u65b9\\u5f0f": "", "\\u571f\\u5730\\u4f7f\\u7528\\u5e74\\u9650": ""}}, "bboxes": []}	\N	\N	\N	\N	\N	\N	2026-05-10 07:15:42.835412+00	2026-05-10 07:15:42.835423+00	71	f	\N	100.00
52	10	186	0	success	{"fields": [], "raw_json": {"\\u623f\\u5c4b\\u72b6\\u51b5": {"\\u603b\\u5c42\\u6570": "3(-1)", "\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "360.50", "\\u5957\\u5185\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "343.64", "\\u5176\\u4ed6": ""}, "\\u571f\\u5730\\u72b6\\u51b5": {"\\u5730\\u53f7": "", "\\u571f\\u5730\\u4f7f\\u7528\\u6743\\u53d6\\u5f97\\u65b9\\u5f0f": "", "\\u571f\\u5730\\u4f7f\\u7528\\u5e74\\u9650": ""}}, "bboxes": []}	\N	\N	\N	\N	\N	\N	2026-05-10 09:22:19.428907+00	2026-05-10 09:22:19.428916+00	74	f	\N	100.00
53	10	186	0	success	{"fields": [], "raw_json": {"\\u623f\\u5c4b\\u72b6\\u51b5": {"\\u603b\\u5c42\\u6570": "3(-1)", "\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "360.50", "\\u5957\\u5185\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "343.64", "\\u5176\\u4ed6": ""}, "\\u571f\\u5730\\u72b6\\u51b5": {"\\u5730\\u53f7": "", "\\u571f\\u5730\\u4f7f\\u7528\\u6743\\u53d6\\u5f97\\u65b9\\u5f0f": "", "\\u571f\\u5730\\u4f7f\\u7528\\u5e74\\u9650": ""}}, "bboxes": []}	\N	\N	\N	\N	\N	\N	2026-05-10 09:25:07.735221+00	2026-05-10 09:25:07.735228+00	75	f	\N	100.00
54	10	186	0	success	{"fields": [{"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "field_value": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "confidence": null}, {"field_name": "\\u5171\\u6709\\u60c5\\u51b5", "field_value": "\\u6309\\u4efd\\u5171\\u6709", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u5750\\u843d", "field_value": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "confidence": null}, {"field_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "field_value": "2009-03-30", "confidence": null}, {"field_name": "\\u623f\\u5c4b\\u6027\\u8d28", "field_value": "", "confidence": null}, {"field_name": "\\u89c4\\u5212\\u7528\\u9014", "field_value": "\\u4f4f\\u5b85", "confidence": null}], "raw_json": {"\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba": "X\\u4eac\\u623f\\u6743\\u8bc1\\u6d77\\u5b57\\u7b2c076442\\u53f7", "\\u5171\\u6709\\u60c5\\u51b5": "\\u6309\\u4efd\\u5171\\u6709", "\\u623f\\u5c4b\\u5750\\u843d": "\\u6d77\\u6dc0\\u533a\\u6e05\\u7434\\u9e93\\u82d1168\\u53f7\\u697c-1\\u81f33\\u5c42101", "\\u767b\\u8bb0\\u65f6\\u95f4": "2009-03-30", "\\u623f\\u5c4b\\u6027\\u8d28": "", "\\u89c4\\u5212\\u7528\\u9014": "\\u4f4f\\u5b85", "\\u623f\\u5c4b\\u72b6\\u51b5": {"\\u603b\\u5c42\\u6570": "3(-1)", "\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "360.50", "\\u5957\\u5185\\u5efa\\u7b51\\u9762\\u79ef(m\\u00b2)": "343.64", "\\u5176\\u4ed6": ""}, "\\u571f\\u5730\\u72b6\\u51b5": {"\\u5730\\u53f7": "", "\\u571f\\u5730\\u4f7f\\u7528\\u6743\\u53d6\\u5f97\\u65b9\\u5f0f": "", "\\u571f\\u5730\\u4f7f\\u7528\\u5e74\\u9650": ""}}, "bboxes": []}	\N	\N	\N	\N	\N	\N	2026-05-10 09:27:19.293279+00	2026-05-10 09:27:19.293288+00	76	f	\N	100.00
\.


--
-- Data for Name: bdc_template_version; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_template_version (id, template_id, version, change_type, change_description, change_reason, snapshot_data, is_active, created_by, created_at, updated_at, system_prompt, user_prompt, output_schema, division_id) FROM stdin;
1	1	1.0.0	MAJOR	初始版本	\N	{"type": "object", "properties": {"contract_no": {"type": "string"}, "contract_date": {"type": "string"}, "property_address": {"type": "string"}},"required": ["contract_no", "contract_date"]}	t	1	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	\N	\N	\N	0
2	2	1.0.0	MAJOR	初始版本	\N	{"type": "object", "properties": {"name": {"type": "string"}, "id_card_no": {"type": "string"}, "address": {"type": "string"}},"required": ["name", "id_card_no"]}	t	1	2026-04-24 14:08:21.637709+00	2026-04-24 14:08:21.637709+00	\N	\N	\N	0
4	5	1.0.1	PATCH	验证测试3	\N	\N	f	\N	2026-05-07 08:14:17.262357+00	2026-05-07 08:14:17.262365+00	\N	\N	null	0
5	5	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-07 08:16:02.89418+00	2026-05-07 08:16:02.894193+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况、总层数\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 现不动产权证号：提取现不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 总层数：提取房屋总层数的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2]}, "total_floors": {"type": "number", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570"}}	0
6	5	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-07 08:21:14.195842+00	2026-05-07 08:21:14.195857+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况、总层数\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 现不动产权证号：提取现不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 总层数：提取房屋总层数的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2]}, "total_floors": {"type": "number", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570"}}	0
7	5	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-07 08:21:36.94048+00	2026-05-07 08:21:36.940488+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况、总层数\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 现不动产权证号：提取现不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 总层数：提取房屋总层数的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2]}, "total_floors": {"type": "number", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570"}}	0
8	5	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-07 10:24:11.111926+00	2026-05-07 10:24:11.111933+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况、总层数\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 现不动产权证号：提取现不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 总层数：提取房屋总层数的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2]}, "total_floors": {"type": "number", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570"}}	0
9	5	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-07 10:25:16.01862+00	2026-05-07 10:25:16.018655+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况、总层数\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 现不动产权证号：提取现不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 总层数：提取房屋总层数的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2]}, "total_floors": {"type": "number", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570"}}	0
11	5	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-07 10:25:57.730314+00	2026-05-07 10:25:57.730341+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况、总层数\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 现不动产权证号：提取现不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 总层数：提取房屋总层数的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2]}, "total_floors": {"type": "number", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570"}}	0
10	5	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-07 10:25:48.547607+00	2026-05-07 10:25:48.547614+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况、总层数\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 现不动产权证号：提取现不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 总层数：提取房屋总层数的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2]}, "total_floors": {"type": "number", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570"}}	0
12	5	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-08 09:53:35.030444+00	2026-05-08 09:53:35.030456+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况、总层数\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 现不动产权证号：提取现不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 总层数：提取房屋总层数的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}]}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "xian_bu_dong_chan_quan_zheng_hao", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5"}]}, "total_floors": {"type": "number", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570", "mappings": [{"label": "\\u603b\\u5c42\\u6570", "json_key": "zong_ceng_shu", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570"}]}}	0
13	6	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-08 09:55:57.602622+00	2026-05-08 09:55:57.602631+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取现不动产权证号、登记时间、房屋共有情况、总层数\n\n提取关键字说明：\n\n- 现不动产权证号：提取现不动产权证号的内容\n- 登记时间：提取登记时间的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 总层数：提取房屋总层数的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "xian_bu_dong_chan_quan_zheng_hao", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5"}]}, "total_floors": {"type": "number", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570", "mappings": [{"label": "\\u603b\\u5c42\\u6570", "json_key": "zong_ceng_shu", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570"}]}}	0
14	6	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-08 10:06:14.909591+00	2026-05-08 10:06:14.909604+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取现不动产权证号、登记时间、房屋共有情况、总层数\n\n提取关键字说明：\n\n- 现不动产权证号：提取现不动产权证号的内容\n- 登记时间：提取登记时间的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 总层数：提取房屋总层数的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "xian_bu_dong_chan_quan_zheng_hao", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5"}]}, "total_floors": {"type": "number", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570", "mappings": [{"label": "\\u603b\\u5c42\\u6570", "json_key": "zong_ceng_shu", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570"}]}}	0
15	7	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-08 11:07:42.892005+00	2026-05-08 11:07:42.892024+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 现不动产权证号：提取现不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}]}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "xian_bu_dong_chan_quan_zheng_hao", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5"}]}}	0
16	7	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-08 13:55:24.710988+00	2026-05-08 13:55:24.711001+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 现不动产权证号：提取现不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}]}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "xian_bu_dong_chan_quan_zheng_hao", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5"}]}}	0
17	7	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-08 14:01:41.369206+00	2026-05-08 14:01:41.369222+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 现不动产权证号：提取现不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}]}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "xian_bu_dong_chan_quan_zheng_hao", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5"}]}}	0
18	7	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-08 14:30:14.389985+00	2026-05-08 14:30:14.389997+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 现不动产权证号：提取现不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}]}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "xian_bu_dong_chan_quan_zheng_hao", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5"}]}}	0
19	7	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-08 14:30:29.16959+00	2026-05-08 14:30:29.169598+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 现不动产权证号：提取现不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}]}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "xian_bu_dong_chan_quan_zheng_hao", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5"}]}}	0
20	7	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-08 14:44:58.497462+00	2026-05-08 14:44:58.497474+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 现不动产权证号：提取现不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}]}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "xian_bu_dong_chan_quan_zheng_hao", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5"}]}}	0
21	7	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-08 14:48:26.524907+00	2026-05-08 14:48:26.524922+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 现不动产权证号：提取不动产权证号的内容，包含“第”和“号”的内容\n- 房屋所有权人：提取房屋所有权人的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}]}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "xian_bu_dong_chan_quan_zheng_hao", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5"}]}}	0
22	7	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-08 14:48:46.213396+00	2026-05-08 14:48:46.213405+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 现不动产权证号：提取不动产权证号的内容，包含“第”和“号”的内容\n- 房屋所有权人：提取房屋所有权人的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}]}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "xian_bu_dong_chan_quan_zheng_hao", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5"}]}}	0
23	7	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-08 14:50:04.098193+00	2026-05-08 14:50:04.098207+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、现不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 现不动产权证号：提取不动产权证号的内容，包含“第”和“号”的内容\n- 房屋所有权人：提取房屋所有权人的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}]}, "current_certificate_no": {"type": "text", "description": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "xian_bu_dong_chan_quan_zheng_hao", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5"}]}}	0
24	8	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-09 16:12:50.460188+00	2026-05-09 16:12:50.460196+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、竣工日期、不动产权证号、房屋所有权人、登记时间、坐落、证件种类、证件号、房屋共有情况、房屋结构\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 竣工日期：提取房屋竣工日期的内容，格式为 YYYY-MM-DD\n- 不动产权证号：提取不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 证件种类：提取证件种类的内容\n- 证件号：提取证件号码的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 房屋结构：提取房屋结构的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}]}, "completion_date": {"type": "date", "description": "\\u623f\\u5c4b\\u7ae3\\u5de5\\u65e5\\u671f", "mappings": [{"label": "\\u7ae3\\u5de5\\u65e5\\u671f", "json_key": "jun_gong_ri_qi", "description": "\\u623f\\u5c4b\\u7ae3\\u5de5\\u65e5\\u671f"}]}, "certificate_no": {"type": "text", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "bu_dong_chan_quan_zheng_hao", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}]}, "document_type": {"type": "enum", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "enum": [0, 1, 2, 3], "mappings": [{"label": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "json_key": "zheng_jian_zhong_lei", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b"}]}, "document_no": {"type": "text", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801", "mappings": [{"label": "\\u8bc1\\u4ef6\\u53f7", "json_key": "zheng_jian_hao", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801"}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5"}]}, "building_structure": {"type": "enum", "description": "\\u623f\\u5c4b\\u7ed3\\u6784", "enum": [0, 1, 2, 3], "mappings": [{"label": "\\u623f\\u5c4b\\u7ed3\\u6784", "json_key": "fang_wu_jie_gou", "description": "\\u623f\\u5c4b\\u7ed3\\u6784"}]}}	0
25	8	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-09 16:29:41.199736+00	2026-05-09 16:29:41.199749+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、竣工日期、不动产权证号、房屋所有权人、登记时间、坐落、证件种类、证件号、房屋共有情况、房屋结构\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 竣工日期：提取房屋竣工日期的内容，格式为 YYYY-MM-DD\n- 不动产权证号：提取不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 证件种类：提取证件种类的内容\n- 证件号：提取证件号码的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 房屋结构：提取房屋结构的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}]}, "completion_date": {"type": "date", "description": "\\u623f\\u5c4b\\u7ae3\\u5de5\\u65e5\\u671f", "mappings": [{"label": "\\u7ae3\\u5de5\\u65e5\\u671f", "json_key": "jun_gong_ri_qi", "description": "\\u623f\\u5c4b\\u7ae3\\u5de5\\u65e5\\u671f"}]}, "certificate_no": {"type": "text", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "bu_dong_chan_quan_zheng_hao", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}]}, "document_type": {"type": "enum", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "enum": [0, 1, 2, 3], "mappings": [{"label": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "json_key": "zheng_jian_zhong_lei", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b"}]}, "document_no": {"type": "text", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801", "mappings": [{"label": "\\u8bc1\\u4ef6\\u53f7", "json_key": "zheng_jian_hao", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801"}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5"}]}, "building_structure": {"type": "enum", "description": "\\u623f\\u5c4b\\u7ed3\\u6784", "enum": [0, 1, 2, 3], "mappings": [{"label": "\\u623f\\u5c4b\\u7ed3\\u6784", "json_key": "fang_wu_jie_gou", "description": "\\u623f\\u5c4b\\u7ed3\\u6784"}]}}	0
26	8	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-09 16:29:53.908729+00	2026-05-09 16:29:53.908736+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、竣工日期、不动产权证号、房屋所有权人、登记时间、坐落、证件种类、证件号、房屋共有情况、房屋结构\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 竣工日期：提取房屋竣工日期的内容，格式为 YYYY-MM-DD\n- 不动产权证号：提取不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 证件种类：提取证件种类的内容\n- 证件号：提取证件号码的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 房屋结构：提取房屋结构的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef"}]}, "completion_date": {"type": "date", "description": "\\u623f\\u5c4b\\u7ae3\\u5de5\\u65e5\\u671f", "mappings": [{"label": "\\u7ae3\\u5de5\\u65e5\\u671f", "json_key": "jun_gong_ri_qi", "description": "\\u623f\\u5c4b\\u7ae3\\u5de5\\u65e5\\u671f"}]}, "certificate_no": {"type": "text", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "bu_dong_chan_quan_zheng_hao", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7"}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d"}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4"}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740"}]}, "document_type": {"type": "enum", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "enum": [0, 1, 2, 3], "mappings": [{"label": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "json_key": "zheng_jian_zhong_lei", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b"}]}, "document_no": {"type": "text", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801", "mappings": [{"label": "\\u8bc1\\u4ef6\\u53f7", "json_key": "zheng_jian_hao", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801"}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5"}]}, "building_structure": {"type": "enum", "description": "\\u623f\\u5c4b\\u7ed3\\u6784", "enum": [0, 1, 2, 3], "mappings": [{"label": "\\u623f\\u5c4b\\u7ed3\\u6784", "json_key": "fang_wu_jie_gou", "description": "\\u623f\\u5c4b\\u7ed3\\u6784"}]}}	0
27	8	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-09 16:49:34.069558+00	2026-05-09 16:49:34.069569+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、竣工日期、不动产权证号、房屋所有权人、登记时间、坐落、证件种类、证件号、房屋共有情况、房屋结构\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 竣工日期：提取房屋竣工日期的内容，格式为 YYYY-MM-DD\n- 不动产权证号：提取不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 证件种类：提取证件种类的内容\n- 证件号：提取证件号码的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 房屋结构：提取房屋结构的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "extraction_result": {"field_name": "\\u5efa\\u7b51\\u9762\\u79ef", "keyword_name": "\\u5efa\\u7b51\\u9762\\u79ef", "recognized_value": "", "bbox": null, "page": null}}]}, "completion_date": {"type": "date", "description": "\\u623f\\u5c4b\\u7ae3\\u5de5\\u65e5\\u671f", "mappings": [{"label": "\\u7ae3\\u5de5\\u65e5\\u671f", "json_key": "jun_gong_ri_qi", "description": "\\u623f\\u5c4b\\u7ae3\\u5de5\\u65e5\\u671f", "extraction_result": {"field_name": "\\u7ae3\\u5de5\\u65e5\\u671f", "keyword_name": "\\u7ae3\\u5de5\\u65e5\\u671f", "recognized_value": "", "bbox": null, "page": null}}]}, "certificate_no": {"type": "text", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "bu_dong_chan_quan_zheng_hao", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "extraction_result": {"field_name": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "keyword_name": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "recognized_value": "", "bbox": null, "page": null}}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "keyword_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "recognized_value": "", "bbox": null, "page": null}}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "extraction_result": {"field_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "keyword_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "recognized_value": "", "bbox": null, "page": null}}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "extraction_result": {"field_name": "\\u5750\\u843d", "keyword_name": "\\u5750\\u843d", "recognized_value": "", "bbox": null, "page": null}}]}, "document_type": {"type": "enum", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "enum": [0, 1, 2, 3], "mappings": [{"label": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "json_key": "zheng_jian_zhong_lei", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "extraction_result": {"field_name": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "keyword_name": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "recognized_value": "", "bbox": null, "page": null}}]}, "document_no": {"type": "text", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801", "mappings": [{"label": "\\u8bc1\\u4ef6\\u53f7", "json_key": "zheng_jian_hao", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801", "extraction_result": {"field_name": "\\u8bc1\\u4ef6\\u53f7", "keyword_name": "\\u8bc1\\u4ef6\\u53f7", "recognized_value": "", "bbox": null, "page": null}}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "keyword_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "recognized_value": "", "bbox": null, "page": null}}]}, "building_structure": {"type": "enum", "description": "\\u623f\\u5c4b\\u7ed3\\u6784", "enum": [0, 1, 2, 3], "mappings": [{"label": "\\u623f\\u5c4b\\u7ed3\\u6784", "json_key": "fang_wu_jie_gou", "description": "\\u623f\\u5c4b\\u7ed3\\u6784", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u7ed3\\u6784", "keyword_name": "\\u623f\\u5c4b\\u7ed3\\u6784", "recognized_value": "", "bbox": null, "page": null}}]}}	0
28	8	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-09 16:49:52.869396+00	2026-05-09 16:49:52.869403+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、竣工日期、不动产权证号、房屋所有权人、登记时间、坐落、证件种类、证件号、房屋共有情况、房屋结构\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 竣工日期：提取房屋竣工日期的内容，格式为 YYYY-MM-DD\n- 不动产权证号：提取不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 证件种类：提取证件种类的内容\n- 证件号：提取证件号码的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 房屋结构：提取房屋结构的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "extraction_result": {"field_name": "\\u5efa\\u7b51\\u9762\\u79ef", "keyword_name": "\\u5efa\\u7b51\\u9762\\u79ef", "recognized_value": "", "bbox": null, "page": null}}]}, "completion_date": {"type": "date", "description": "\\u623f\\u5c4b\\u7ae3\\u5de5\\u65e5\\u671f", "mappings": [{"label": "\\u7ae3\\u5de5\\u65e5\\u671f", "json_key": "jun_gong_ri_qi", "description": "\\u623f\\u5c4b\\u7ae3\\u5de5\\u65e5\\u671f", "extraction_result": {"field_name": "\\u7ae3\\u5de5\\u65e5\\u671f", "keyword_name": "\\u7ae3\\u5de5\\u65e5\\u671f", "recognized_value": "", "bbox": null, "page": null}}]}, "certificate_no": {"type": "text", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "bu_dong_chan_quan_zheng_hao", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "extraction_result": {"field_name": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "keyword_name": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "recognized_value": "", "bbox": null, "page": null}}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "keyword_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "recognized_value": "", "bbox": null, "page": null}}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "extraction_result": {"field_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "keyword_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "recognized_value": "", "bbox": null, "page": null}}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "extraction_result": {"field_name": "\\u5750\\u843d", "keyword_name": "\\u5750\\u843d", "recognized_value": "", "bbox": null, "page": null}}]}, "document_type": {"type": "enum", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "enum": [0, 1, 2, 3], "mappings": [{"label": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "json_key": "zheng_jian_zhong_lei", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "extraction_result": {"field_name": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "keyword_name": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "recognized_value": "", "bbox": null, "page": null}}]}, "document_no": {"type": "text", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801", "mappings": [{"label": "\\u8bc1\\u4ef6\\u53f7", "json_key": "zheng_jian_hao", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801", "extraction_result": {"field_name": "\\u8bc1\\u4ef6\\u53f7", "keyword_name": "\\u8bc1\\u4ef6\\u53f7", "recognized_value": "", "bbox": null, "page": null}}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "keyword_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "recognized_value": "", "bbox": null, "page": null}}]}, "building_structure": {"type": "enum", "description": "\\u623f\\u5c4b\\u7ed3\\u6784", "enum": [0, 1, 2, 3], "mappings": [{"label": "\\u623f\\u5c4b\\u7ed3\\u6784", "json_key": "fang_wu_jie_gou", "description": "\\u623f\\u5c4b\\u7ed3\\u6784", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u7ed3\\u6784", "keyword_name": "\\u623f\\u5c4b\\u7ed3\\u6784", "recognized_value": "", "bbox": null, "page": null}}]}}	0
29	8	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-09 16:50:02.246658+00	2026-05-09 16:50:02.246667+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、竣工日期、不动产权证号、房屋所有权人、登记时间、坐落、证件种类、证件号、房屋共有情况、房屋结构\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 竣工日期：提取房屋竣工日期的内容，格式为 YYYY-MM-DD\n- 不动产权证号：提取不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 证件种类：提取证件种类的内容\n- 证件号：提取证件号码的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 房屋结构：提取房屋结构的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "extraction_result": {"field_name": "\\u5efa\\u7b51\\u9762\\u79ef", "keyword_name": "\\u5efa\\u7b51\\u9762\\u79ef", "recognized_value": "", "bbox": null, "page": null}}]}, "completion_date": {"type": "date", "description": "\\u623f\\u5c4b\\u7ae3\\u5de5\\u65e5\\u671f", "mappings": [{"label": "\\u7ae3\\u5de5\\u65e5\\u671f", "json_key": "jun_gong_ri_qi", "description": "\\u623f\\u5c4b\\u7ae3\\u5de5\\u65e5\\u671f", "extraction_result": {"field_name": "\\u7ae3\\u5de5\\u65e5\\u671f", "keyword_name": "\\u7ae3\\u5de5\\u65e5\\u671f", "recognized_value": "", "bbox": null, "page": null}}]}, "certificate_no": {"type": "text", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "bu_dong_chan_quan_zheng_hao", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "extraction_result": {"field_name": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "keyword_name": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "recognized_value": "", "bbox": null, "page": null}}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "keyword_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "recognized_value": "", "bbox": null, "page": null}}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "extraction_result": {"field_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "keyword_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "recognized_value": "", "bbox": null, "page": null}}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "extraction_result": {"field_name": "\\u5750\\u843d", "keyword_name": "\\u5750\\u843d", "recognized_value": "", "bbox": null, "page": null}}]}, "document_type": {"type": "enum", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "enum": [0, 1, 2, 3], "mappings": [{"label": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "json_key": "zheng_jian_zhong_lei", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "extraction_result": {"field_name": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "keyword_name": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "recognized_value": "", "bbox": null, "page": null}}]}, "document_no": {"type": "text", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801", "mappings": [{"label": "\\u8bc1\\u4ef6\\u53f7", "json_key": "zheng_jian_hao", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801", "extraction_result": {"field_name": "\\u8bc1\\u4ef6\\u53f7", "keyword_name": "\\u8bc1\\u4ef6\\u53f7", "recognized_value": "", "bbox": null, "page": null}}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "keyword_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "recognized_value": "", "bbox": null, "page": null}}]}, "building_structure": {"type": "enum", "description": "\\u623f\\u5c4b\\u7ed3\\u6784", "enum": [0, 1, 2, 3], "mappings": [{"label": "\\u623f\\u5c4b\\u7ed3\\u6784", "json_key": "fang_wu_jie_gou", "description": "\\u623f\\u5c4b\\u7ed3\\u6784", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u7ed3\\u6784", "keyword_name": "\\u623f\\u5c4b\\u7ed3\\u6784", "recognized_value": "", "bbox": null, "page": null}}]}}	0
30	8	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-09 17:01:49.296736+00	2026-05-09 17:01:49.296747+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、竣工日期、不动产权证号、房屋所有权人、登记时间、坐落、证件种类、证件号、房屋共有情况、房屋结构\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 竣工日期：提取房屋竣工日期的内容，格式为 YYYY-MM-DD\n- 不动产权证号：提取不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 证件种类：提取证件种类的内容\n- 证件号：提取证件号码的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 房屋结构：提取房屋结构的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "extraction_result": {"field_name": "\\u5efa\\u7b51\\u9762\\u79ef", "keyword_name": "\\u5efa\\u7b51\\u9762\\u79ef", "recognized_value": "", "bbox": null, "page": null}}]}, "completion_date": {"type": "date", "description": "\\u623f\\u5c4b\\u7ae3\\u5de5\\u65e5\\u671f", "mappings": [{"label": "\\u7ae3\\u5de5\\u65e5\\u671f", "json_key": "jun_gong_ri_qi", "description": "\\u623f\\u5c4b\\u7ae3\\u5de5\\u65e5\\u671f", "extraction_result": {"field_name": "\\u7ae3\\u5de5\\u65e5\\u671f", "keyword_name": "\\u7ae3\\u5de5\\u65e5\\u671f", "recognized_value": "", "bbox": null, "page": null}}]}, "certificate_no": {"type": "text", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "bu_dong_chan_quan_zheng_hao", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "extraction_result": {"field_name": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "keyword_name": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "recognized_value": "", "bbox": null, "page": null}}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "keyword_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "recognized_value": "", "bbox": null, "page": null}}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "extraction_result": {"field_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "keyword_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "recognized_value": "", "bbox": null, "page": null}}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "extraction_result": {"field_name": "\\u5750\\u843d", "keyword_name": "\\u5750\\u843d", "recognized_value": "", "bbox": null, "page": null}}]}, "document_type": {"type": "enum", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "enum": [0, 1, 2, 3], "mappings": [{"label": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "json_key": "zheng_jian_zhong_lei", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "extraction_result": {"field_name": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "keyword_name": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "recognized_value": "", "bbox": null, "page": null}}]}, "document_no": {"type": "text", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801", "mappings": [{"label": "\\u8bc1\\u4ef6\\u53f7", "json_key": "zheng_jian_hao", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801", "extraction_result": {"field_name": "\\u8bc1\\u4ef6\\u53f7", "keyword_name": "\\u8bc1\\u4ef6\\u53f7", "recognized_value": "", "bbox": null, "page": null}}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "keyword_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "recognized_value": "", "bbox": null, "page": null}}]}, "building_structure": {"type": "enum", "description": "\\u623f\\u5c4b\\u7ed3\\u6784", "enum": [0, 1, 2, 3], "mappings": [{"label": "\\u623f\\u5c4b\\u7ed3\\u6784", "json_key": "fang_wu_jie_gou", "description": "\\u623f\\u5c4b\\u7ed3\\u6784", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u7ed3\\u6784", "keyword_name": "\\u623f\\u5c4b\\u7ed3\\u6784", "recognized_value": "", "bbox": null, "page": null}}]}}	0
31	9	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-10 07:15:42.780129+00	2026-05-10 07:15:42.780136+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、不动产权证号、房屋所有权人、登记时间、坐落、房屋共有情况、总层数\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 不动产权证号：提取不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n- 房屋共有情况：提取房屋共有情况的内容\n- 总层数：提取房屋总层数的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "number", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "extraction_result": {"field_name": "\\u5efa\\u7b51\\u9762\\u79ef", "keyword_name": "\\u5efa\\u7b51\\u9762\\u79ef", "recognized_value": "", "bbox": null, "page": null}}]}, "certificate_no": {"type": "text", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "bu_dong_chan_quan_zheng_hao", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "extraction_result": {"field_name": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "keyword_name": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "recognized_value": "", "bbox": null, "page": null}}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "keyword_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "recognized_value": "", "bbox": null, "page": null}}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "extraction_result": {"field_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "keyword_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "recognized_value": "", "bbox": null, "page": null}}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "extraction_result": {"field_name": "\\u5750\\u843d", "keyword_name": "\\u5750\\u843d", "recognized_value": "", "bbox": null, "page": null}}]}, "co_ownership": {"type": "enum", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "enum": [0, 1, 2], "mappings": [{"label": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "json_key": "fang_wu_gong_you_qing_kuang", "description": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "keyword_name": "\\u623f\\u5c4b\\u5171\\u6709\\u60c5\\u51b5", "recognized_value": "", "bbox": null, "page": null}}]}, "total_floors": {"type": "number", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570", "mappings": [{"label": "\\u603b\\u5c42\\u6570", "json_key": "zong_ceng_shu", "description": "\\u623f\\u5c4b\\u603b\\u5c42\\u6570", "extraction_result": {"field_name": "\\u603b\\u5c42\\u6570", "keyword_name": "\\u603b\\u5c42\\u6570", "recognized_value": "", "bbox": null, "page": null}}]}}	0
32	10	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-10 09:22:19.265579+00	2026-05-10 09:22:19.265602+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、不动产权证号、房屋所有权人、登记时间、坐落\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 不动产权证号：提取不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "text", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "extraction_result": {"field_name": "\\u5efa\\u7b51\\u9762\\u79ef", "keyword_name": "\\u5efa\\u7b51\\u9762\\u79ef", "recognized_value": "", "bbox": null, "page": null}}]}, "certificate_no": {"type": "text", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "bu_dong_chan_quan_zheng_hao", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "extraction_result": {"field_name": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "keyword_name": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "recognized_value": "", "bbox": null, "page": null}}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "keyword_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "recognized_value": "", "bbox": null, "page": null}}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "extraction_result": {"field_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "keyword_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "recognized_value": "", "bbox": null, "page": null}}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "extraction_result": {"field_name": "\\u5750\\u843d", "keyword_name": "\\u5750\\u843d", "recognized_value": "", "bbox": null, "page": null}}]}}	0
33	10	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-10 09:25:07.632187+00	2026-05-10 09:25:07.632202+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、不动产权证号、房屋所有权人、登记时间、坐落\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 不动产权证号：提取不动产权证号的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 登记时间：提取登记时间的内容\n- 坐落：提取房屋坐落地址的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "text", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "extraction_result": {"field_name": "\\u5efa\\u7b51\\u9762\\u79ef", "keyword_name": "\\u5efa\\u7b51\\u9762\\u79ef", "recognized_value": "", "bbox": null, "page": null}}]}, "certificate_no": {"type": "text", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "bu_dong_chan_quan_zheng_hao", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "extraction_result": {"field_name": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "keyword_name": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "recognized_value": "", "bbox": null, "page": null}}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "keyword_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "recognized_value": "", "bbox": null, "page": null}}]}, "registration_date": {"type": "datetime", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "mappings": [{"label": "\\u767b\\u8bb0\\u65f6\\u95f4", "json_key": "deng_ji_shi_jian", "description": "\\u767b\\u8bb0\\u65f6\\u95f4", "extraction_result": {"field_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "keyword_name": "\\u767b\\u8bb0\\u65f6\\u95f4", "recognized_value": "", "bbox": null, "page": null}}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "extraction_result": {"field_name": "\\u5750\\u843d", "keyword_name": "\\u5750\\u843d", "recognized_value": "", "bbox": null, "page": null}}]}}	0
34	10	1.0.1	PATCH	验证测试	\N	\N	f	\N	2026-05-10 09:27:19.163776+00	2026-05-10 09:27:19.163817+00	## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值	任务：提取建筑面积、房屋所有权人、坐落、证件种类、证件号、房屋结构、共有情况、现不动产权证号\n\n提取关键字说明：\n\n- 建筑面积：提取房屋建筑面积的内容\n- 房屋所有权人：提取房屋所有权人姓名的内容\n- 坐落：提取房屋坐落地址的内容\n- 证件种类：提取证件种类的内容\n- 证件号：提取证件号码的内容\n- 房屋结构：提取房屋结构的内容\n- 共有情况：提取共有情况的内容\n- 现不动产权证号：提取不动产权证号的内容\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范\n	{"building_area": {"type": "text", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "mappings": [{"label": "\\u5efa\\u7b51\\u9762\\u79ef", "json_key": "jian_zhu_mian_ji", "description": "\\u623f\\u5c4b\\u5efa\\u7b51\\u9762\\u79ef", "extraction_result": {"field_name": "\\u5efa\\u7b51\\u9762\\u79ef", "keyword_name": "\\u5efa\\u7b51\\u9762\\u79ef", "recognized_value": "", "bbox": null, "page": null}}]}, "owner_name": {"type": "text", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "mappings": [{"label": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "json_key": "fang_wu_suo_you_quan_ren", "description": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba\\u59d3\\u540d", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "keyword_name": "\\u623f\\u5c4b\\u6240\\u6709\\u6743\\u4eba", "recognized_value": "", "bbox": null, "page": null}}]}, "location": {"type": "text", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "mappings": [{"label": "\\u5750\\u843d", "json_key": "zuo_luo", "description": "\\u623f\\u5c4b\\u5750\\u843d\\u5730\\u5740", "extraction_result": {"field_name": "\\u5750\\u843d", "keyword_name": "\\u5750\\u843d", "recognized_value": "", "bbox": null, "page": null}}]}, "document_type": {"type": "text", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "mappings": [{"label": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "json_key": "zheng_jian_zhong_lei", "description": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "extraction_result": {"field_name": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "keyword_name": "\\u8bc1\\u4ef6\\u79cd\\u7c7b", "recognized_value": "", "bbox": null, "page": null}}]}, "document_no": {"type": "text", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801", "mappings": [{"label": "\\u8bc1\\u4ef6\\u53f7", "json_key": "zheng_jian_hao", "description": "\\u8bc1\\u4ef6\\u53f7\\u7801", "extraction_result": {"field_name": "\\u8bc1\\u4ef6\\u53f7", "keyword_name": "\\u8bc1\\u4ef6\\u53f7", "recognized_value": "", "bbox": null, "page": null}}]}, "building_structure": {"type": "text", "description": "\\u623f\\u5c4b\\u7ed3\\u6784", "mappings": [{"label": "\\u623f\\u5c4b\\u7ed3\\u6784", "json_key": "fang_wu_jie_gou", "description": "\\u623f\\u5c4b\\u7ed3\\u6784", "extraction_result": {"field_name": "\\u623f\\u5c4b\\u7ed3\\u6784", "keyword_name": "\\u623f\\u5c4b\\u7ed3\\u6784", "recognized_value": "", "bbox": null, "page": null}}]}, "co_ownership_type": {"type": "text", "description": "\\u5171\\u6709\\u60c5\\u51b5", "mappings": [{"label": "\\u5171\\u6709\\u60c5\\u51b5", "json_key": "gong_you_qing_kuang", "description": "\\u5171\\u6709\\u60c5\\u51b5", "extraction_result": {"field_name": "\\u5171\\u6709\\u60c5\\u51b5", "keyword_name": "\\u5171\\u6709\\u60c5\\u51b5", "recognized_value": "", "bbox": null, "page": null}}]}, "current_certificate_no": {"type": "text", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "mappings": [{"label": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "json_key": "xian_bu_dong_chan_quan_zheng_hao", "description": "\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "extraction_result": {"field_name": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "keyword_name": "\\u73b0\\u4e0d\\u52a8\\u4ea7\\u6743\\u8bc1\\u53f7", "recognized_value": "", "bbox": null, "page": null}}]}}	0
\.


--
-- Data for Name: bdc_user; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_user (id, username, hashed_password, real_name, email, phone, avatar_url, is_active, is_superuser, last_login_at, last_login_ip, created_at, updated_at) FROM stdin;
2	operator1	$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5cRy1p/eD.EFG	操作员1	operator1@bdc-aiop.local	13800000001	\N	t	f	\N	\N	2026-04-24 14:06:57.274795+00	2026-04-24 14:06:57.274795+00
3	operator2	$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5cRy1p/eD.EFG	操作员2	operator2@bdc-aiop.local	13800000002	\N	t	f	\N	\N	2026-04-24 14:06:57.274795+00	2026-04-24 14:06:57.274795+00
4	auditor1	$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5cRy1p/eD.EFG	审核员1	auditor1@bdc-aiop.local	13800000003	\N	t	f	\N	\N	2026-04-24 14:06:57.274795+00	2026-04-24 14:06:57.274795+00
5	viewer1	$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5cRy1p/eD.EFG	查看员1	viewer1@bdc-aiop.local	13800000004	\N	t	f	\N	\N	2026-04-24 14:06:57.274795+00	2026-04-24 14:06:57.274795+00
1	admin	$2b$12$f9bkN29RMqht6LEdxQgPW.Z95yvI3guwXv3Mbx84L5K5AUqebQk8u	系统管理员	admin@bdc-aiop.local	13800000000	\N	t	t	2026-05-22 08:16:16.049848+00	178.128.69.202	2026-04-24 14:06:57.274795+00	2026-04-24 14:06:57.274795+00
\.


--
-- Data for Name: bdc_user_division; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_user_division (id, user_id, division_id, role_id, is_primary, created_at) FROM stdin;
1	1	2	1	t	2026-04-24 14:06:57.274795+00
2	2	2	2	t	2026-04-24 14:06:57.274795+00
3	3	3	2	t	2026-04-24 14:06:57.274795+00
4	4	2	3	t	2026-04-24 14:06:57.274795+00
5	5	2	5	t	2026-04-24 14:06:57.274795+00
\.


--
-- Data for Name: bdc_user_group; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_user_group (id, group_name, group_code, description, is_active, created_by, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: bdc_user_role; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_user_role (id, user_id, role_id, created_at) FROM stdin;
\.


--
-- Data for Name: bdc_user_user_group; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_user_user_group (id, user_id, group_id, created_at) FROM stdin;
\.


--
-- Data for Name: bdc_verification_task; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bdc_verification_task (validation_id, archive_id, field_name, ocr_value, confidence, verification_type, verified_value, status, verified_by, verified_at, notes, id, created_at, updated_at, is_deleted, deleted_at, division_id) FROM stdin;
37	136	房屋所有权人	X京房权证海字第076442号	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	1	2026-05-08 14:37:18.410243	2026-05-08 14:37:18.410275	f	\N	0
38	136	房屋所有权人	X京房权证海字第076442号	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	2	2026-05-08 14:37:18.44449	2026-05-08 14:37:18.444502	f	\N	0
37	136	共有情况	按份共有	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	3	2026-05-08 14:37:18.46016	2026-05-08 14:37:18.460169	f	\N	0
38	136	共有情况	按份共有	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	4	2026-05-08 14:37:18.467106	2026-05-08 14:37:18.467122	f	\N	0
37	136	房屋坐落	海淀区清琴麓苑168号楼-1至3层101	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	5	2026-05-08 14:37:18.483163	2026-05-08 14:37:18.483172	f	\N	0
38	136	房屋坐落	海淀区清琴麓苑168号楼-1至3层101	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	6	2026-05-08 14:37:18.486909	2026-05-08 14:37:18.486916	f	\N	0
37	136	登记时间	2009-03-30	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	7	2026-05-08 14:37:18.499843	2026-05-08 14:37:18.499852	f	\N	0
38	136	登记时间	2009-03-30	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	8	2026-05-08 14:37:18.503327	2026-05-08 14:37:18.503335	f	\N	0
38	136	坐落	海淀区清琴麓苑168号楼-1至3层101	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	9	2026-05-08 14:37:18.518282	2026-05-08 14:37:18.518291	f	\N	0
37	136	坐落	海淀区清琴麓苑168号楼-1至3层101	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	10	2026-05-08 14:37:18.537868	2026-05-08 14:37:18.537876	f	\N	0
37	136	房屋共有情况	按份共有	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	11	2026-05-08 14:37:18.553725	2026-05-08 14:37:18.553734	f	\N	0
38	136	房屋共有情况	按份共有	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	12	2026-05-08 14:37:18.557184	2026-05-08 14:37:18.557213	f	\N	0
38	136	规划用途	住宅	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	13	2026-05-08 14:37:18.572023	2026-05-08 14:37:18.572033	f	\N	0
37	136	规划用途	住宅	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	14	2026-05-08 14:37:18.575518	2026-05-08 14:37:18.575528	f	\N	0
39	136	房屋所有权人	X京房权证海字第076442号	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	15	2026-05-08 14:45:10.165215	2026-05-08 14:45:10.165246	f	\N	0
39	136	共有情况	按份共有	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	16	2026-05-08 14:45:10.202874	2026-05-08 14:45:10.202883	f	\N	0
39	136	房屋坐落	海淀区清琴麓苑168号楼-1至3层101	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	17	2026-05-08 14:45:10.219425	2026-05-08 14:45:10.219435	f	\N	0
39	136	登记时间	2009-03-30	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	18	2026-05-08 14:45:10.234075	2026-05-08 14:45:10.234084	f	\N	0
39	136	坐落	海淀区清琴麓苑168号楼-1至3层101	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	19	2026-05-08 14:45:10.247664	2026-05-08 14:45:10.247674	f	\N	0
39	136	房屋共有情况	按份共有	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	20	2026-05-08 14:45:10.261431	2026-05-08 14:45:10.26146	f	\N	0
39	136	规划用途	住宅	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	21	2026-05-08 14:45:10.279512	2026-05-08 14:45:10.279538	f	\N	0
40	136	房屋所有权人	X京房权证海字第076442号	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	22	2026-05-08 14:48:30.206891	2026-05-08 14:48:30.206906	f	\N	0
40	136	共有情况	按份共有	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	23	2026-05-08 14:48:30.223713	2026-05-08 14:48:30.223722	f	\N	0
40	136	房屋坐落	海淀区清琴麓苑168号楼-1至3层101	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	24	2026-05-08 14:48:30.236855	2026-05-08 14:48:30.236864	f	\N	0
40	136	登记时间	2009-03-30	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	25	2026-05-08 14:48:30.251931	2026-05-08 14:48:30.251941	f	\N	0
40	136	坐落	海淀区清琴麓苑168号楼-1至3层101	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	26	2026-05-08 14:48:30.266828	2026-05-08 14:48:30.266837	f	\N	0
40	136	房屋共有情况	按份共有	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	27	2026-05-08 14:48:30.279033	2026-05-08 14:48:30.279057	f	\N	0
40	136	规划用途	住宅	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	28	2026-05-08 14:48:30.293334	2026-05-08 14:48:30.293344	f	\N	0
41	136	房屋所有权人	X京房权证海字第076442号	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	29	2026-05-08 14:48:49.683168	2026-05-08 14:48:49.683179	f	\N	0
41	136	共有情况	按份共有	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	30	2026-05-08 14:48:49.695733	2026-05-08 14:48:49.695743	f	\N	0
41	136	房屋坐落	海淀区清琴麓苑168号楼-1至3层101	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	31	2026-05-08 14:48:49.709126	2026-05-08 14:48:49.709136	f	\N	0
41	136	登记时间	2009-03-30	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	32	2026-05-08 14:48:49.723925	2026-05-08 14:48:49.723934	f	\N	0
41	136	坐落	海淀区清琴麓苑168号楼-1至3层101	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	33	2026-05-08 14:48:49.735268	2026-05-08 14:48:49.735276	f	\N	0
41	136	房屋共有情况	按份共有	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	34	2026-05-08 14:48:49.748986	2026-05-08 14:48:49.749008	f	\N	0
41	136	规划用途	住宅	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	35	2026-05-08 14:48:49.761317	2026-05-08 14:48:49.761329	f	\N	0
42	136	房屋所有权人	X京房权证海字第076442号	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	36	2026-05-08 14:50:07.896064	2026-05-08 14:50:07.89608	f	\N	0
42	136	共有情况	按份共有	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	37	2026-05-08 14:50:07.921485	2026-05-08 14:50:07.921499	f	\N	0
42	136	房屋坐落	海淀区清琴麓苑168号楼-1至3层101	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	38	2026-05-08 14:50:07.935188	2026-05-08 14:50:07.935197	f	\N	0
42	136	登记时间	2009-03-30	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	39	2026-05-08 14:50:07.948031	2026-05-08 14:50:07.94804	f	\N	0
42	136	坐落	海淀区清琴麓苑168号楼-1至3层101	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	40	2026-05-08 14:50:07.964735	2026-05-08 14:50:07.964744	f	\N	0
42	136	房屋共有情况	按份共有	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	41	2026-05-08 14:50:07.97708	2026-05-08 14:50:07.97709	f	\N	0
42	136	规划用途	住宅	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	42	2026-05-08 14:50:07.988522	2026-05-08 14:50:07.988532	f	\N	0
43	136	房屋所有权人	X京房权证海字第076442号	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	43	2026-05-08 16:46:06.471743	2026-05-08 16:46:06.471759	f	\N	0
43	136	共有情况	按份共有	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	44	2026-05-08 16:46:06.514978	2026-05-08 16:46:06.515032	f	\N	0
43	136	房屋坐落	海淀区清琴麓苑168号楼-1至3层101	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	45	2026-05-08 16:46:06.533255	2026-05-08 16:46:06.533264	f	\N	0
43	136	登记时间	2009-03-30	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	46	2026-05-08 16:46:06.546659	2026-05-08 16:46:06.546676	f	\N	0
43	136	坐落	海淀区清琴麓苑168号楼-1至3层101	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	47	2026-05-08 16:46:06.562483	2026-05-08 16:46:06.562492	f	\N	0
43	136	房屋共有情况	按份共有	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	48	2026-05-08 16:46:06.575502	2026-05-08 16:46:06.575511	f	\N	0
43	136	规划用途	住宅	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	49	2026-05-08 16:46:06.587372	2026-05-08 16:46:06.587381	f	\N	0
50	143	房屋所有权人	X京房权证海字第076442号	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	50	2026-05-09 17:02:02.391717	2026-05-09 17:02:02.391784	f	\N	0
50	143	共有情况	按份共有	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	51	2026-05-09 17:02:02.433796	2026-05-09 17:02:02.433807	f	\N	0
50	143	房屋坐落	海淀区清琴麓苑168号楼-1至3层101	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	52	2026-05-09 17:02:02.459327	2026-05-09 17:02:02.459336	f	\N	0
50	143	登记时间	2009-03-30	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	53	2026-05-09 17:02:02.478504	2026-05-09 17:02:02.478524	f	\N	0
50	143	坐落	海淀区清琴麓苑168号楼-1至3层101	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	54	2026-05-09 17:02:02.500212	2026-05-09 17:02:02.500221	f	\N	0
50	143	证件种类	不动产权证	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	55	2026-05-09 17:02:02.516561	2026-05-09 17:02:02.51657	f	\N	0
50	143	证件号	X京房权证海字第076442号	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	56	2026-05-09 17:02:02.530166	2026-05-09 17:02:02.530176	f	\N	0
50	143	房屋共有情况	按份共有	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	57	2026-05-09 17:02:02.544696	2026-05-09 17:02:02.544708	f	\N	0
50	143	房屋结构	住宅	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	58	2026-05-09 17:02:02.557304	2026-05-09 17:02:02.557314	f	\N	0
51	186	房屋所有权人	X京房权证海字第076442号	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	59	2026-05-10 07:15:54.272007	2026-05-10 07:15:54.27204	f	\N	0
51	186	共有情况	按份共有	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	60	2026-05-10 07:15:54.298976	2026-05-10 07:15:54.298986	f	\N	0
51	186	房屋坐落	海淀区清琴麓苑168号楼-1至3层101	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	61	2026-05-10 07:15:54.315674	2026-05-10 07:15:54.315683	f	\N	0
51	186	登记时间	2009-03-30	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	62	2026-05-10 07:15:54.330983	2026-05-10 07:15:54.330993	f	\N	0
51	186	坐落	海淀区清琴麓苑168号楼-1至3层101	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	63	2026-05-10 07:15:54.343424	2026-05-10 07:15:54.343434	f	\N	0
51	186	房屋共有情况	按份共有	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	64	2026-05-10 07:15:54.357581	2026-05-10 07:15:54.35759	f	\N	0
51	186	总层数	3(-1)	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	65	2026-05-10 07:15:54.372587	2026-05-10 07:15:54.372595	f	\N	0
51	186	建筑面积	360.50	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	66	2026-05-10 07:15:54.389643	2026-05-10 07:15:54.389653	f	\N	0
51	186	套内建筑面积	343.64	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	67	2026-05-10 07:15:54.402947	2026-05-10 07:15:54.402958	f	\N	0
51	186	其他		0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	68	2026-05-10 07:15:54.415886	2026-05-10 07:15:54.415896	f	\N	0
54	186	房屋所有权人	X京房权证海字第076442号	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	69	2026-05-10 09:27:22.393716	2026-05-10 09:27:22.393746	f	\N	0
54	186	共有情况	按份共有	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	70	2026-05-10 09:27:22.417787	2026-05-10 09:27:22.417797	f	\N	0
54	186	房屋坐落	海淀区清琴麓苑168号楼-1至3层101	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	71	2026-05-10 09:27:22.438919	2026-05-10 09:27:22.438929	f	\N	0
54	186	登记时间	2009-03-30	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	72	2026-05-10 09:27:22.453187	2026-05-10 09:27:22.4532	f	\N	0
54	186	房屋性质		0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	73	2026-05-10 09:27:22.465532	2026-05-10 09:27:22.46554	f	\N	0
54	186	规划用途	住宅	0	LOW_CONFIDENCE	\N	pending	\N	\N	\N	74	2026-05-10 09:27:22.478963	2026-05-10 09:27:22.478971	f	\N	0
\.


--
-- Data for Name: item; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.item (title, description, id, created_at, owner_id) FROM stdin;
\.


--
-- Data for Name: user; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."user" (email, is_active, is_superuser, full_name, id, hashed_password, created_at) FROM stdin;
\.


--
-- Name: bdc_alert_record_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_alert_record_id_seq', 1, false);


--
-- Name: bdc_alert_rule_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_alert_rule_id_seq', 1, false);


--
-- Name: bdc_archive_batch_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_archive_batch_id_seq', 151, true);


--
-- Name: bdc_archive_file_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_archive_file_id_seq', 88, true);


--
-- Name: bdc_archive_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_archive_id_seq', 213, true);


--
-- Name: bdc_archive_type_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_archive_type_id_seq', 51, true);


--
-- Name: bdc_audit_log_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_audit_log_id_seq', 1, false);


--
-- Name: bdc_business_field_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_business_field_id_seq', 26, true);


--
-- Name: bdc_business_source_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_business_source_id_seq', 17, true);


--
-- Name: bdc_data_source_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_data_source_id_seq', 5, true);


--
-- Name: bdc_data_source_sql_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_data_source_sql_id_seq', 4, true);


--
-- Name: bdc_division_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_division_id_seq', 6, true);


--
-- Name: bdc_field_conflict_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_field_conflict_id_seq', 1, false);


--
-- Name: bdc_interface_config_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_interface_config_id_seq', 1, false);


--
-- Name: bdc_menu_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_menu_id_seq', 18, true);


--
-- Name: bdc_ocr_model_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_ocr_model_id_seq', 6, true);


--
-- Name: bdc_ocr_result_fields_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_ocr_result_fields_id_seq', 334, true);


--
-- Name: bdc_ocr_result_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_ocr_result_id_seq', 43, true);


--
-- Name: bdc_ocr_result_union_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_ocr_result_union_id_seq', 1, false);


--
-- Name: bdc_ocr_return_field_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_ocr_return_field_id_seq', 3, true);


--
-- Name: bdc_ocr_subtask_his_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_ocr_subtask_his_id_seq', 1, false);


--
-- Name: bdc_ocr_subtask_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_ocr_subtask_id_seq', 70, true);


--
-- Name: bdc_ocr_task_his_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_ocr_task_his_id_seq', 1, false);


--
-- Name: bdc_ocr_task_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_ocr_task_id_seq', 82, true);


--
-- Name: bdc_ocr_template_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_ocr_template_id_seq', 10, true);


--
-- Name: bdc_permission_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_permission_id_seq', 20, true);


--
-- Name: bdc_prompt_template_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_prompt_template_id_seq', 1, false);


--
-- Name: bdc_role_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_role_id_seq', 5, true);


--
-- Name: bdc_role_menu_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_role_menu_id_seq', 3, true);


--
-- Name: bdc_role_permission_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_role_permission_id_seq', 22, true);


--
-- Name: bdc_system_param_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_system_param_id_seq', 7, true);


--
-- Name: bdc_template_field_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_template_field_id_seq', 4, true);


--
-- Name: bdc_template_field_mapping_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_template_field_mapping_id_seq', 1, false);


--
-- Name: bdc_template_history_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_template_history_id_seq', 1, false);


--
-- Name: bdc_template_validation_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_template_validation_id_seq', 54, true);


--
-- Name: bdc_template_version_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_template_version_id_seq', 34, true);


--
-- Name: bdc_user_division_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_user_division_id_seq', 5, true);


--
-- Name: bdc_user_group_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_user_group_id_seq', 1, false);


--
-- Name: bdc_user_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_user_id_seq', 5, true);


--
-- Name: bdc_user_role_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_user_role_id_seq', 1, false);


--
-- Name: bdc_user_user_group_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_user_user_group_id_seq', 1, false);


--
-- Name: bdc_verification_task_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bdc_verification_task_id_seq', 74, true);


--
-- Name: bdc_alert_record bdc_alert_record_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_alert_record
    ADD CONSTRAINT bdc_alert_record_pkey PRIMARY KEY (id);


--
-- Name: bdc_alert_rule bdc_alert_rule_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_alert_rule
    ADD CONSTRAINT bdc_alert_rule_pkey PRIMARY KEY (id);


--
-- Name: bdc_archive_batch bdc_archive_batch_batch_no_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive_batch
    ADD CONSTRAINT bdc_archive_batch_batch_no_key UNIQUE (batch_no);


--
-- Name: bdc_archive_batch bdc_archive_batch_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive_batch
    ADD CONSTRAINT bdc_archive_batch_pkey PRIMARY KEY (id);


--
-- Name: bdc_archive bdc_archive_business_id_archive_type_datasource_archive_cod_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive
    ADD CONSTRAINT bdc_archive_business_id_archive_type_datasource_archive_cod_key UNIQUE (business_id, archive_type, datasource, archive_code);


--
-- Name: bdc_archive_file bdc_archive_file_file_uuid_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive_file
    ADD CONSTRAINT bdc_archive_file_file_uuid_key UNIQUE (file_uuid);


--
-- Name: bdc_archive_file bdc_archive_file_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive_file
    ADD CONSTRAINT bdc_archive_file_pkey PRIMARY KEY (id);


--
-- Name: bdc_archive bdc_archive_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive
    ADD CONSTRAINT bdc_archive_pkey PRIMARY KEY (id);


--
-- Name: bdc_archive_type bdc_archive_type_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive_type
    ADD CONSTRAINT bdc_archive_type_pkey PRIMARY KEY (id);


--
-- Name: bdc_archive_type bdc_archive_type_type_code_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive_type
    ADD CONSTRAINT bdc_archive_type_type_code_key UNIQUE (type_code);


--
-- Name: bdc_audit_log bdc_audit_log_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_audit_log
    ADD CONSTRAINT bdc_audit_log_pkey PRIMARY KEY (id);


--
-- Name: bdc_business_field bdc_business_field_field_code_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_business_field
    ADD CONSTRAINT bdc_business_field_field_code_key UNIQUE (field_code);


--
-- Name: bdc_business_field bdc_business_field_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_business_field
    ADD CONSTRAINT bdc_business_field_pkey PRIMARY KEY (id);


--
-- Name: bdc_business_source bdc_business_source_batch_id_business_id_datasource_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_business_source
    ADD CONSTRAINT bdc_business_source_batch_id_business_id_datasource_key UNIQUE (batch_id, business_id, datasource);


--
-- Name: bdc_business_source bdc_business_source_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_business_source
    ADD CONSTRAINT bdc_business_source_pkey PRIMARY KEY (id);


--
-- Name: bdc_data_source bdc_data_source_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_data_source
    ADD CONSTRAINT bdc_data_source_pkey PRIMARY KEY (id);


--
-- Name: bdc_data_source_sql bdc_data_source_sql_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_data_source_sql
    ADD CONSTRAINT bdc_data_source_sql_pkey PRIMARY KEY (id);


--
-- Name: bdc_division bdc_division_division_code_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_division
    ADD CONSTRAINT bdc_division_division_code_key UNIQUE (division_code);


--
-- Name: bdc_division bdc_division_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_division
    ADD CONSTRAINT bdc_division_pkey PRIMARY KEY (id);


--
-- Name: bdc_field_conflict bdc_field_conflict_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_field_conflict
    ADD CONSTRAINT bdc_field_conflict_pkey PRIMARY KEY (id);


--
-- Name: bdc_interface_config bdc_interface_config_interface_code_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_interface_config
    ADD CONSTRAINT bdc_interface_config_interface_code_key UNIQUE (interface_code);


--
-- Name: bdc_interface_config bdc_interface_config_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_interface_config
    ADD CONSTRAINT bdc_interface_config_pkey PRIMARY KEY (id);


--
-- Name: bdc_menu bdc_menu_code_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_menu
    ADD CONSTRAINT bdc_menu_code_key UNIQUE (code);


--
-- Name: bdc_menu bdc_menu_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_menu
    ADD CONSTRAINT bdc_menu_pkey PRIMARY KEY (id);


--
-- Name: bdc_ocr_model bdc_ocr_model_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_model
    ADD CONSTRAINT bdc_ocr_model_pkey PRIMARY KEY (id);


--
-- Name: bdc_ocr_result_fields bdc_ocr_result_fields_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_result_fields
    ADD CONSTRAINT bdc_ocr_result_fields_pkey PRIMARY KEY (id);


--
-- Name: bdc_ocr_result bdc_ocr_result_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_result
    ADD CONSTRAINT bdc_ocr_result_pkey PRIMARY KEY (id);


--
-- Name: bdc_ocr_result_union bdc_ocr_result_union_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_result_union
    ADD CONSTRAINT bdc_ocr_result_union_pkey PRIMARY KEY (id);


--
-- Name: bdc_ocr_return_field bdc_ocr_return_field_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_return_field
    ADD CONSTRAINT bdc_ocr_return_field_pkey PRIMARY KEY (id);


--
-- Name: bdc_ocr_subtask_his bdc_ocr_subtask_his_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_subtask_his
    ADD CONSTRAINT bdc_ocr_subtask_his_pkey PRIMARY KEY (id);


--
-- Name: bdc_ocr_subtask bdc_ocr_subtask_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_subtask
    ADD CONSTRAINT bdc_ocr_subtask_pkey PRIMARY KEY (id);


--
-- Name: bdc_ocr_subtask bdc_ocr_subtask_subtask_no_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_subtask
    ADD CONSTRAINT bdc_ocr_subtask_subtask_no_key UNIQUE (subtask_no);


--
-- Name: bdc_ocr_task_his bdc_ocr_task_his_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_task_his
    ADD CONSTRAINT bdc_ocr_task_his_pkey PRIMARY KEY (id);


--
-- Name: bdc_ocr_task bdc_ocr_task_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_task
    ADD CONSTRAINT bdc_ocr_task_pkey PRIMARY KEY (id);


--
-- Name: bdc_ocr_task bdc_ocr_task_task_no_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_task
    ADD CONSTRAINT bdc_ocr_task_task_no_key UNIQUE (task_no);


--
-- Name: bdc_ocr_template bdc_ocr_template_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_template
    ADD CONSTRAINT bdc_ocr_template_pkey PRIMARY KEY (id);


--
-- Name: bdc_permission bdc_permission_perm_code_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_permission
    ADD CONSTRAINT bdc_permission_perm_code_key UNIQUE (perm_code);


--
-- Name: bdc_permission bdc_permission_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_permission
    ADD CONSTRAINT bdc_permission_pkey PRIMARY KEY (id);


--
-- Name: bdc_prompt_template bdc_prompt_template_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_prompt_template
    ADD CONSTRAINT bdc_prompt_template_pkey PRIMARY KEY (id);


--
-- Name: bdc_role_menu bdc_role_menu_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_role_menu
    ADD CONSTRAINT bdc_role_menu_pkey PRIMARY KEY (id);


--
-- Name: bdc_role_menu bdc_role_menu_role_id_menu_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_role_menu
    ADD CONSTRAINT bdc_role_menu_role_id_menu_id_key UNIQUE (role_id, menu_id);


--
-- Name: bdc_role_permission bdc_role_permission_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_role_permission
    ADD CONSTRAINT bdc_role_permission_pkey PRIMARY KEY (id);


--
-- Name: bdc_role_permission bdc_role_permission_role_id_permission_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_role_permission
    ADD CONSTRAINT bdc_role_permission_role_id_permission_id_key UNIQUE (role_id, permission_id);


--
-- Name: bdc_role bdc_role_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_role
    ADD CONSTRAINT bdc_role_pkey PRIMARY KEY (id);


--
-- Name: bdc_role bdc_role_role_code_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_role
    ADD CONSTRAINT bdc_role_role_code_key UNIQUE (role_code);


--
-- Name: bdc_system_param bdc_system_param_param_key_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_system_param
    ADD CONSTRAINT bdc_system_param_param_key_key UNIQUE (param_key);


--
-- Name: bdc_system_param bdc_system_param_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_system_param
    ADD CONSTRAINT bdc_system_param_pkey PRIMARY KEY (id);


--
-- Name: bdc_template_field_mapping bdc_template_field_mapping_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_field_mapping
    ADD CONSTRAINT bdc_template_field_mapping_pkey PRIMARY KEY (id);


--
-- Name: bdc_template_field bdc_template_field_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_field
    ADD CONSTRAINT bdc_template_field_pkey PRIMARY KEY (id);


--
-- Name: bdc_template_field bdc_template_field_version_id_business_field_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_field
    ADD CONSTRAINT bdc_template_field_version_id_business_field_id_key UNIQUE (version_id, business_field_id);


--
-- Name: bdc_template_history bdc_template_history_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_history
    ADD CONSTRAINT bdc_template_history_pkey PRIMARY KEY (id);


--
-- Name: bdc_template_validation bdc_template_validation_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_validation
    ADD CONSTRAINT bdc_template_validation_pkey PRIMARY KEY (id);


--
-- Name: bdc_template_version bdc_template_version_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_version
    ADD CONSTRAINT bdc_template_version_pkey PRIMARY KEY (id);


--
-- Name: bdc_user_division bdc_user_division_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user_division
    ADD CONSTRAINT bdc_user_division_pkey PRIMARY KEY (id);


--
-- Name: bdc_user_division bdc_user_division_user_id_division_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user_division
    ADD CONSTRAINT bdc_user_division_user_id_division_id_key UNIQUE (user_id, division_id);


--
-- Name: bdc_user_group bdc_user_group_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user_group
    ADD CONSTRAINT bdc_user_group_pkey PRIMARY KEY (id);


--
-- Name: bdc_user bdc_user_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user
    ADD CONSTRAINT bdc_user_pkey PRIMARY KEY (id);


--
-- Name: bdc_user_role bdc_user_role_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user_role
    ADD CONSTRAINT bdc_user_role_pkey PRIMARY KEY (id);


--
-- Name: bdc_user_role bdc_user_role_user_id_role_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user_role
    ADD CONSTRAINT bdc_user_role_user_id_role_id_key UNIQUE (user_id, role_id);


--
-- Name: bdc_user_user_group bdc_user_user_group_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user_user_group
    ADD CONSTRAINT bdc_user_user_group_pkey PRIMARY KEY (id);


--
-- Name: bdc_user_user_group bdc_user_user_group_user_id_group_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user_user_group
    ADD CONSTRAINT bdc_user_user_group_user_id_group_id_key UNIQUE (user_id, group_id);


--
-- Name: bdc_user bdc_user_username_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user
    ADD CONSTRAINT bdc_user_username_key UNIQUE (username);


--
-- Name: bdc_verification_task bdc_verification_task_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_verification_task
    ADD CONSTRAINT bdc_verification_task_pkey PRIMARY KEY (id);


--
-- Name: item item_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.item
    ADD CONSTRAINT item_pkey PRIMARY KEY (id);


--
-- Name: user user_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."user"
    ADD CONSTRAINT user_pkey PRIMARY KEY (id);


--
-- Name: idx_archive_batch_category; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_archive_batch_category ON public.bdc_archive_batch USING btree (category);


--
-- Name: idx_bdc_alert_record_division; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_alert_record_division ON public.bdc_alert_record USING btree (division_id);


--
-- Name: idx_bdc_alert_record_rule; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_alert_record_rule ON public.bdc_alert_record USING btree (rule_id);


--
-- Name: idx_bdc_alert_rule_division; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_alert_rule_division ON public.bdc_alert_rule USING btree (division_id);


--
-- Name: idx_bdc_alert_rule_type; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_alert_rule_type ON public.bdc_alert_rule USING btree (alert_type);


--
-- Name: idx_bdc_archive_batch; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_archive_batch ON public.bdc_archive USING btree (batch_id);


--
-- Name: idx_bdc_archive_batch_division; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_archive_batch_division ON public.bdc_archive_batch USING btree (division_id);


--
-- Name: idx_bdc_archive_batch_source_sql; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_archive_batch_source_sql ON public.bdc_archive_batch USING btree (data_source_sql_id);


--
-- Name: idx_bdc_archive_batch_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_archive_batch_status ON public.bdc_archive_batch USING btree (status);


--
-- Name: idx_bdc_archive_business; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_archive_business ON public.bdc_archive USING btree (business_id);


--
-- Name: idx_bdc_archive_datasource; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_archive_datasource ON public.bdc_archive USING btree (datasource);


--
-- Name: idx_bdc_archive_division; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_archive_division ON public.bdc_archive USING btree (division_id);


--
-- Name: idx_bdc_archive_file_archive; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_archive_file_archive ON public.bdc_archive_file USING btree (archive_id);


--
-- Name: idx_bdc_archive_file_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_archive_file_status ON public.bdc_archive USING btree (file_status);


--
-- Name: idx_bdc_archive_fileuuid; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_archive_fileuuid ON public.bdc_archive_file USING btree (file_uuid);


--
-- Name: idx_bdc_archive_type; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_archive_type ON public.bdc_archive USING btree (archive_type);


--
-- Name: idx_bdc_archive_type_code; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_archive_type_code ON public.bdc_archive_type USING btree (type_code);


--
-- Name: idx_bdc_archive_type_division; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_archive_type_division ON public.bdc_archive_type USING btree (division_id);


--
-- Name: idx_bdc_audit_log_created; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_audit_log_created ON public.bdc_audit_log USING btree (created_at);


--
-- Name: idx_bdc_audit_log_division; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_audit_log_division ON public.bdc_audit_log USING btree (division_id);


--
-- Name: idx_bdc_audit_log_operation; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_audit_log_operation ON public.bdc_audit_log USING btree (operation);


--
-- Name: idx_bdc_audit_log_resource; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_audit_log_resource ON public.bdc_audit_log USING btree (resource_type, resource_id);


--
-- Name: idx_bdc_audit_log_user; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_audit_log_user ON public.bdc_audit_log USING btree (user_id);


--
-- Name: idx_bdc_business_field_division; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_business_field_division ON public.bdc_business_field USING btree (division_id);


--
-- Name: idx_bdc_business_field_enum; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_business_field_enum ON public.bdc_business_field USING btree (is_enum);


--
-- Name: idx_bdc_business_field_type; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_business_field_type ON public.bdc_business_field USING btree (field_type);


--
-- Name: idx_bdc_business_source_batch; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_business_source_batch ON public.bdc_business_source USING btree (batch_id);


--
-- Name: idx_bdc_business_source_business; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_business_source_business ON public.bdc_business_source USING btree (business_id);


--
-- Name: idx_bdc_business_source_datasource; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_business_source_datasource ON public.bdc_business_source USING btree (datasource);


--
-- Name: idx_bdc_business_source_division; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_business_source_division ON public.bdc_business_source USING btree (division_id);


--
-- Name: idx_bdc_data_source_division; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_data_source_division ON public.bdc_data_source USING btree (division_id);


--
-- Name: idx_bdc_data_source_public; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_data_source_public ON public.bdc_data_source USING btree (is_public);


--
-- Name: idx_bdc_data_source_sql_source; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_data_source_sql_source ON public.bdc_data_source_sql USING btree (data_source_id);


--
-- Name: idx_bdc_data_source_sql_type; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_data_source_sql_type ON public.bdc_data_source_sql USING btree (source_type, archive_type);


--
-- Name: idx_bdc_field_conflict_business; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_field_conflict_business ON public.bdc_field_conflict USING btree (business_id);


--
-- Name: idx_bdc_field_conflict_field; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_field_conflict_field ON public.bdc_field_conflict USING btree (field_name);


--
-- Name: idx_bdc_interface_config_code; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_interface_config_code ON public.bdc_interface_config USING btree (interface_code);


--
-- Name: idx_bdc_interface_config_type; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_interface_config_type ON public.bdc_interface_config USING btree (interface_type);


--
-- Name: idx_bdc_ocr_model_provider; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_ocr_model_provider ON public.bdc_ocr_model USING btree (provider);


--
-- Name: idx_bdc_ocr_return_field_template_field; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_ocr_return_field_template_field ON public.bdc_ocr_return_field USING btree (template_field_id);


--
-- Name: idx_bdc_ocr_subtask_business; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_ocr_subtask_business ON public.bdc_ocr_subtask USING btree (business_id);


--
-- Name: idx_bdc_ocr_subtask_his_archived; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_ocr_subtask_his_archived ON public.bdc_ocr_subtask_his USING btree (archived_at);


--
-- Name: idx_bdc_ocr_subtask_his_task; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_ocr_subtask_his_task ON public.bdc_ocr_subtask_his USING btree (task_id);


--
-- Name: idx_bdc_ocr_subtask_queue; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_ocr_subtask_queue ON public.bdc_ocr_subtask USING btree (queue_name);


--
-- Name: idx_bdc_ocr_subtask_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_ocr_subtask_status ON public.bdc_ocr_subtask USING btree (status);


--
-- Name: idx_bdc_ocr_subtask_task; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_ocr_subtask_task ON public.bdc_ocr_subtask USING btree (task_id);


--
-- Name: idx_bdc_ocr_task_batch; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_ocr_task_batch ON public.bdc_ocr_task USING btree (batch_id);


--
-- Name: idx_bdc_ocr_task_division; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_ocr_task_division ON public.bdc_ocr_task USING btree (division_id);


--
-- Name: idx_bdc_ocr_task_his_archived; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_ocr_task_his_archived ON public.bdc_ocr_task_his USING btree (archived_at);


--
-- Name: idx_bdc_ocr_task_his_division; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_ocr_task_his_division ON public.bdc_ocr_task_his USING btree (division_id);


--
-- Name: idx_bdc_ocr_task_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_ocr_task_status ON public.bdc_ocr_task USING btree (status);


--
-- Name: idx_bdc_ocr_task_template_version; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_ocr_task_template_version ON public.bdc_ocr_task USING btree (template_version_id);


--
-- Name: idx_bdc_ocr_template_archive_type; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_ocr_template_archive_type ON public.bdc_ocr_template USING btree (archive_type);


--
-- Name: idx_bdc_ocr_template_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_ocr_template_status ON public.bdc_ocr_template USING btree (status);


--
-- Name: idx_bdc_permission_code; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_permission_code ON public.bdc_permission USING btree (perm_code);


--
-- Name: idx_bdc_prompt_template_archive; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_prompt_template_archive ON public.bdc_prompt_template USING btree (archive_type);


--
-- Name: idx_bdc_prompt_template_type; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_prompt_template_type ON public.bdc_prompt_template USING btree (template_type);


--
-- Name: idx_bdc_role_permission_role; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_role_permission_role ON public.bdc_role_permission USING btree (role_id);


--
-- Name: idx_bdc_system_param_key; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_system_param_key ON public.bdc_system_param USING btree (param_key);


--
-- Name: idx_bdc_template_field_business; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_template_field_business ON public.bdc_template_field USING btree (business_field_id);


--
-- Name: idx_bdc_template_field_version; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_template_field_version ON public.bdc_template_field USING btree (version_id);


--
-- Name: idx_bdc_template_history_template; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_template_history_template ON public.bdc_template_history USING btree (template_id);


--
-- Name: idx_bdc_template_validation_archive; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_template_validation_archive ON public.bdc_template_validation USING btree (archive_id);


--
-- Name: idx_bdc_template_validation_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_template_validation_status ON public.bdc_template_validation USING btree (status);


--
-- Name: idx_bdc_template_validation_template; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_template_validation_template ON public.bdc_template_validation USING btree (template_id);


--
-- Name: idx_bdc_template_version_active; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_template_version_active ON public.bdc_template_version USING btree (is_active);


--
-- Name: idx_bdc_template_version_template; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_template_version_template ON public.bdc_template_version USING btree (template_id);


--
-- Name: idx_bdc_user_division_division; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_user_division_division ON public.bdc_user_division USING btree (division_id);


--
-- Name: idx_bdc_user_division_user; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_user_division_user ON public.bdc_user_division USING btree (user_id);


--
-- Name: idx_bdc_user_group_code; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_user_group_code ON public.bdc_user_group USING btree (group_code);


--
-- Name: idx_bdc_user_role_role; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_user_role_role ON public.bdc_user_role USING btree (role_id);


--
-- Name: idx_bdc_user_role_user; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_user_role_user ON public.bdc_user_role USING btree (user_id);


--
-- Name: idx_bdc_user_user_group_group; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_user_user_group_group ON public.bdc_user_user_group USING btree (group_id);


--
-- Name: idx_bdc_user_user_group_user; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_user_user_group_user ON public.bdc_user_user_group USING btree (user_id);


--
-- Name: idx_bdc_user_username; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bdc_user_username ON public.bdc_user USING btree (username);


--
-- Name: idx_field_mapping_priority; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_field_mapping_priority ON public.bdc_template_field_mapping USING btree (template_field_id, priority);


--
-- Name: idx_field_mapping_template; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_field_mapping_template ON public.bdc_template_field_mapping USING btree (template_field_id);


--
-- Name: idx_ocr_result_archive; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_ocr_result_archive ON public.bdc_ocr_result USING btree (archive_id);


--
-- Name: idx_ocr_result_audit; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_ocr_result_audit ON public.bdc_ocr_result USING btree (audit_status);


--
-- Name: idx_ocr_result_business; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_ocr_result_business ON public.bdc_ocr_result USING btree (business_id);


--
-- Name: idx_ocr_result_parse; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_ocr_result_parse ON public.bdc_ocr_result USING btree (parse_status);


--
-- Name: idx_ocr_result_subtask; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_ocr_result_subtask ON public.bdc_ocr_result USING btree (subtask_id);


--
-- Name: idx_result_fields_key; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_result_fields_key ON public.bdc_ocr_result_fields USING btree (field_key);


--
-- Name: idx_result_fields_parent; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_result_fields_parent ON public.bdc_ocr_result_fields USING btree (parent_key, line_index);


--
-- Name: idx_result_fields_result; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_result_fields_result ON public.bdc_ocr_result_fields USING btree (ocr_result_id);


--
-- Name: idx_result_union_business; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_result_union_business ON public.bdc_ocr_result_union USING btree (business_id);


--
-- Name: idx_result_union_division; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_result_union_division ON public.bdc_ocr_result_union USING btree (division_id);


--
-- Name: idx_result_union_field; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_result_union_field ON public.bdc_ocr_result_union USING btree (business_field_id);


--
-- Name: idx_result_union_result; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_result_union_result ON public.bdc_ocr_result_union USING btree (ocr_result_id);


--
-- Name: ix_bdc_alert_rule_is_deleted; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_alert_rule_is_deleted ON public.bdc_alert_rule USING btree (is_deleted);


--
-- Name: ix_bdc_archive_batch_is_deleted; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_archive_batch_is_deleted ON public.bdc_archive_batch USING btree (is_deleted);


--
-- Name: ix_bdc_archive_file_batch_no; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_archive_file_batch_no ON public.bdc_archive_file USING btree (batch_no);


--
-- Name: ix_bdc_archive_file_division_id_new; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_archive_file_division_id_new ON public.bdc_archive_file USING btree (division_id);


--
-- Name: ix_bdc_archive_file_has_task; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_archive_file_has_task ON public.bdc_archive_file USING btree (has_task);


--
-- Name: ix_bdc_archive_file_imgno; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_archive_file_imgno ON public.bdc_archive_file USING btree (imgno);


--
-- Name: ix_bdc_archive_file_is_deleted; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_archive_file_is_deleted ON public.bdc_archive_file USING btree (is_deleted);


--
-- Name: ix_bdc_archive_file_ocr_img_type; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_archive_file_ocr_img_type ON public.bdc_archive_file USING btree (ocr_img_type);


--
-- Name: ix_bdc_archive_is_deleted; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_archive_is_deleted ON public.bdc_archive USING btree (is_deleted);


--
-- Name: ix_bdc_business_source_batch_business_division_dyid; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_business_source_batch_business_division_dyid ON public.bdc_business_source USING btree (batch_id, business_id, division_id, dyid);


--
-- Name: ix_bdc_business_source_batch_no; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_business_source_batch_no ON public.bdc_business_source USING btree (batch_no);


--
-- Name: ix_bdc_business_source_datasource_new; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_business_source_datasource_new ON public.bdc_business_source USING btree (datasource);


--
-- Name: ix_bdc_business_source_division_id_new; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_business_source_division_id_new ON public.bdc_business_source USING btree (division_id);


--
-- Name: ix_bdc_business_source_is_deleted; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_business_source_is_deleted ON public.bdc_business_source USING btree (is_deleted);


--
-- Name: ix_bdc_ocr_result_bizid; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_ocr_result_bizid ON public.bdc_ocr_result USING btree (bizid);


--
-- Name: ix_bdc_ocr_result_datasource_division_batch; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_ocr_result_datasource_division_batch ON public.bdc_ocr_result USING btree (datasource, division_id, batch_no);


--
-- Name: ix_bdc_ocr_result_fields_biz_img_division; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_ocr_result_fields_biz_img_division ON public.bdc_ocr_result_fields USING btree (bizid, img_type, imgno, division_id);


--
-- Name: ix_bdc_ocr_result_fields_bizid; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_ocr_result_fields_bizid ON public.bdc_ocr_result_fields USING btree (bizid);


--
-- Name: ix_bdc_ocr_result_fields_business_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_ocr_result_fields_business_id ON public.bdc_ocr_result_fields USING btree (business_id);


--
-- Name: ix_bdc_ocr_result_fields_field_type_class; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_ocr_result_fields_field_type_class ON public.bdc_ocr_result_fields USING btree (field_type_class);


--
-- Name: ix_bdc_ocr_result_fields_img_type_class; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_ocr_result_fields_img_type_class ON public.bdc_ocr_result_fields USING btree (img_type, field_type_class);


--
-- Name: ix_bdc_ocr_result_fields_is_select; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_ocr_result_fields_is_select ON public.bdc_ocr_result_fields USING btree (is_select);


--
-- Name: ix_bdc_ocr_result_fields_issue_category; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_ocr_result_fields_issue_category ON public.bdc_ocr_result_fields USING btree (issue_category);


--
-- Name: ix_bdc_ocr_result_fields_processed_same_select; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_ocr_result_fields_processed_same_select ON public.bdc_ocr_result_fields USING btree (is_processed, is_same, is_select);


--
-- Name: ix_bdc_ocr_result_fields_review_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_ocr_result_fields_review_status ON public.bdc_ocr_result_fields USING btree (review_status);


--
-- Name: ix_bdc_ocr_result_fields_sync_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_ocr_result_fields_sync_status ON public.bdc_ocr_result_fields USING btree (sync_status);


--
-- Name: ix_bdc_ocr_result_img_type; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_ocr_result_img_type ON public.bdc_ocr_result USING btree (img_type);


--
-- Name: ix_bdc_ocr_result_imgno; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_ocr_result_imgno ON public.bdc_ocr_result USING btree (imgno);


--
-- Name: ix_bdc_ocr_result_is_processed; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_ocr_result_is_processed ON public.bdc_ocr_result USING btree (is_processed);


--
-- Name: ix_bdc_ocr_result_union_review_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_ocr_result_union_review_status ON public.bdc_ocr_result_union USING btree (review_status);


--
-- Name: ix_bdc_ocr_subtask_datasource_division_batch; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_ocr_subtask_datasource_division_batch ON public.bdc_ocr_subtask USING btree (datasource, division_id, batch_no);


--
-- Name: ix_bdc_ocr_subtask_imgno_ocr_image_type; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_ocr_subtask_imgno_ocr_image_type ON public.bdc_ocr_subtask USING btree (imgno, ocr_image_type);


--
-- Name: ix_bdc_ocr_subtask_legacy_task_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_ocr_subtask_legacy_task_status ON public.bdc_ocr_subtask USING btree (legacy_task_status);


--
-- Name: ix_bdc_prompt_template_category; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_prompt_template_category ON public.bdc_prompt_template USING btree (category);


--
-- Name: ix_bdc_prompt_template_is_deleted; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_prompt_template_is_deleted ON public.bdc_prompt_template USING btree (is_deleted);


--
-- Name: ix_bdc_verification_task_is_deleted; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bdc_verification_task_is_deleted ON public.bdc_verification_task USING btree (is_deleted);


--
-- Name: ix_user_email; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX ix_user_email ON public."user" USING btree (email);


--
-- Name: bdc_alert_record bdc_alert_record_division_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_alert_record
    ADD CONSTRAINT bdc_alert_record_division_id_fkey FOREIGN KEY (division_id) REFERENCES public.bdc_division(id);


--
-- Name: bdc_alert_record bdc_alert_record_resolved_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_alert_record
    ADD CONSTRAINT bdc_alert_record_resolved_by_fkey FOREIGN KEY (resolved_by) REFERENCES public.bdc_user(id);


--
-- Name: bdc_alert_record bdc_alert_record_rule_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_alert_record
    ADD CONSTRAINT bdc_alert_record_rule_id_fkey FOREIGN KEY (rule_id) REFERENCES public.bdc_alert_rule(id);


--
-- Name: bdc_alert_rule bdc_alert_rule_division_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_alert_rule
    ADD CONSTRAINT bdc_alert_rule_division_id_fkey FOREIGN KEY (division_id) REFERENCES public.bdc_division(id);


--
-- Name: bdc_archive_batch bdc_archive_batch_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive_batch
    ADD CONSTRAINT bdc_archive_batch_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.bdc_user(id);


--
-- Name: bdc_archive_batch bdc_archive_batch_data_source_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive_batch
    ADD CONSTRAINT bdc_archive_batch_data_source_id_fkey FOREIGN KEY (data_source_id) REFERENCES public.bdc_data_source(id);


--
-- Name: bdc_archive_batch bdc_archive_batch_data_source_sql_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive_batch
    ADD CONSTRAINT bdc_archive_batch_data_source_sql_id_fkey FOREIGN KEY (data_source_sql_id) REFERENCES public.bdc_data_source_sql(id);


--
-- Name: bdc_archive_batch bdc_archive_batch_division_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive_batch
    ADD CONSTRAINT bdc_archive_batch_division_id_fkey FOREIGN KEY (division_id) REFERENCES public.bdc_division(id);


--
-- Name: bdc_archive bdc_archive_batch_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive
    ADD CONSTRAINT bdc_archive_batch_id_fkey FOREIGN KEY (batch_id) REFERENCES public.bdc_archive_batch(id);


--
-- Name: bdc_archive bdc_archive_division_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive
    ADD CONSTRAINT bdc_archive_division_id_fkey FOREIGN KEY (division_id) REFERENCES public.bdc_division(id);


--
-- Name: bdc_archive_file bdc_archive_file_archive_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive_file
    ADD CONSTRAINT bdc_archive_file_archive_id_fkey FOREIGN KEY (archive_id) REFERENCES public.bdc_archive(id) ON DELETE CASCADE;


--
-- Name: bdc_archive_type bdc_archive_type_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive_type
    ADD CONSTRAINT bdc_archive_type_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.bdc_user(id);


--
-- Name: bdc_archive_type bdc_archive_type_division_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_archive_type
    ADD CONSTRAINT bdc_archive_type_division_id_fkey FOREIGN KEY (division_id) REFERENCES public.bdc_division(id);


--
-- Name: bdc_audit_log bdc_audit_log_division_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_audit_log
    ADD CONSTRAINT bdc_audit_log_division_id_fkey FOREIGN KEY (division_id) REFERENCES public.bdc_division(id);


--
-- Name: bdc_audit_log bdc_audit_log_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_audit_log
    ADD CONSTRAINT bdc_audit_log_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.bdc_user(id);


--
-- Name: bdc_business_field bdc_business_field_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_business_field
    ADD CONSTRAINT bdc_business_field_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.bdc_user(id);


--
-- Name: bdc_business_field bdc_business_field_division_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_business_field
    ADD CONSTRAINT bdc_business_field_division_id_fkey FOREIGN KEY (division_id) REFERENCES public.bdc_division(id);


--
-- Name: bdc_business_source bdc_business_source_batch_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_business_source
    ADD CONSTRAINT bdc_business_source_batch_id_fkey FOREIGN KEY (batch_id) REFERENCES public.bdc_archive_batch(id);


--
-- Name: bdc_business_source bdc_business_source_division_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_business_source
    ADD CONSTRAINT bdc_business_source_division_id_fkey FOREIGN KEY (division_id) REFERENCES public.bdc_division(id);


--
-- Name: bdc_data_source bdc_data_source_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_data_source
    ADD CONSTRAINT bdc_data_source_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.bdc_user(id);


--
-- Name: bdc_data_source bdc_data_source_division_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_data_source
    ADD CONSTRAINT bdc_data_source_division_id_fkey FOREIGN KEY (division_id) REFERENCES public.bdc_division(id);


--
-- Name: bdc_data_source_sql bdc_data_source_sql_data_source_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_data_source_sql
    ADD CONSTRAINT bdc_data_source_sql_data_source_id_fkey FOREIGN KEY (data_source_id) REFERENCES public.bdc_data_source(id) ON DELETE CASCADE;


--
-- Name: bdc_division bdc_division_parent_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_division
    ADD CONSTRAINT bdc_division_parent_id_fkey FOREIGN KEY (parent_id) REFERENCES public.bdc_division(id);


--
-- Name: bdc_field_conflict bdc_field_conflict_division_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_field_conflict
    ADD CONSTRAINT bdc_field_conflict_division_id_fkey FOREIGN KEY (division_id) REFERENCES public.bdc_division(id);


--
-- Name: bdc_field_conflict bdc_field_conflict_override_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_field_conflict
    ADD CONSTRAINT bdc_field_conflict_override_user_id_fkey FOREIGN KEY (override_user_id) REFERENCES public.bdc_user(id);


--
-- Name: bdc_menu bdc_menu_parent_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_menu
    ADD CONSTRAINT bdc_menu_parent_id_fkey FOREIGN KEY (parent_id) REFERENCES public.bdc_menu(id);


--
-- Name: bdc_ocr_result_fields bdc_ocr_result_fields_ocr_result_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_result_fields
    ADD CONSTRAINT bdc_ocr_result_fields_ocr_result_id_fkey FOREIGN KEY (ocr_result_id) REFERENCES public.bdc_ocr_result(id) ON DELETE CASCADE;


--
-- Name: bdc_ocr_result bdc_ocr_result_subtask_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_result
    ADD CONSTRAINT bdc_ocr_result_subtask_id_fkey FOREIGN KEY (subtask_id) REFERENCES public.bdc_ocr_subtask(id);


--
-- Name: bdc_ocr_result_union bdc_ocr_result_union_ocr_result_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_result_union
    ADD CONSTRAINT bdc_ocr_result_union_ocr_result_id_fkey FOREIGN KEY (ocr_result_id) REFERENCES public.bdc_ocr_result(id) ON DELETE CASCADE;


--
-- Name: bdc_ocr_return_field bdc_ocr_return_field_template_field_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_return_field
    ADD CONSTRAINT bdc_ocr_return_field_template_field_id_fkey FOREIGN KEY (template_field_id) REFERENCES public.bdc_template_field(id) ON DELETE CASCADE;


--
-- Name: bdc_ocr_subtask bdc_ocr_subtask_archive_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_subtask
    ADD CONSTRAINT bdc_ocr_subtask_archive_id_fkey FOREIGN KEY (archive_id) REFERENCES public.bdc_archive(id);


--
-- Name: bdc_ocr_subtask bdc_ocr_subtask_task_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_subtask
    ADD CONSTRAINT bdc_ocr_subtask_task_id_fkey FOREIGN KEY (task_id) REFERENCES public.bdc_ocr_task(id) ON DELETE CASCADE;


--
-- Name: bdc_ocr_subtask bdc_ocr_subtask_template_version_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_subtask
    ADD CONSTRAINT bdc_ocr_subtask_template_version_id_fkey FOREIGN KEY (template_version_id) REFERENCES public.bdc_template_version(id);


--
-- Name: bdc_ocr_task bdc_ocr_task_batch_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_task
    ADD CONSTRAINT bdc_ocr_task_batch_id_fkey FOREIGN KEY (batch_id) REFERENCES public.bdc_archive_batch(id);


--
-- Name: bdc_ocr_task bdc_ocr_task_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_task
    ADD CONSTRAINT bdc_ocr_task_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.bdc_user(id);


--
-- Name: bdc_ocr_task bdc_ocr_task_template_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_task
    ADD CONSTRAINT bdc_ocr_task_template_id_fkey FOREIGN KEY (template_id) REFERENCES public.bdc_ocr_template(id);


--
-- Name: bdc_ocr_task bdc_ocr_task_template_version_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_task
    ADD CONSTRAINT bdc_ocr_task_template_version_id_fkey FOREIGN KEY (template_version_id) REFERENCES public.bdc_template_version(id);


--
-- Name: bdc_ocr_template bdc_ocr_template_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_ocr_template
    ADD CONSTRAINT bdc_ocr_template_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.bdc_user(id);


--
-- Name: bdc_prompt_template bdc_prompt_template_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_prompt_template
    ADD CONSTRAINT bdc_prompt_template_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.bdc_user(id);


--
-- Name: bdc_prompt_template bdc_prompt_template_division_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_prompt_template
    ADD CONSTRAINT bdc_prompt_template_division_id_fkey FOREIGN KEY (division_id) REFERENCES public.bdc_division(id);


--
-- Name: bdc_role_menu bdc_role_menu_menu_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_role_menu
    ADD CONSTRAINT bdc_role_menu_menu_id_fkey FOREIGN KEY (menu_id) REFERENCES public.bdc_menu(id) ON DELETE CASCADE;


--
-- Name: bdc_role_menu bdc_role_menu_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_role_menu
    ADD CONSTRAINT bdc_role_menu_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.bdc_role(id) ON DELETE CASCADE;


--
-- Name: bdc_role_permission bdc_role_permission_permission_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_role_permission
    ADD CONSTRAINT bdc_role_permission_permission_id_fkey FOREIGN KEY (permission_id) REFERENCES public.bdc_permission(id) ON DELETE CASCADE;


--
-- Name: bdc_role_permission bdc_role_permission_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_role_permission
    ADD CONSTRAINT bdc_role_permission_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.bdc_role(id) ON DELETE CASCADE;


--
-- Name: bdc_system_param bdc_system_param_division_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_system_param
    ADD CONSTRAINT bdc_system_param_division_id_fkey FOREIGN KEY (division_id) REFERENCES public.bdc_division(id);


--
-- Name: bdc_template_field_mapping bdc_template_field_mapping_template_field_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_field_mapping
    ADD CONSTRAINT bdc_template_field_mapping_template_field_id_fkey FOREIGN KEY (template_field_id) REFERENCES public.bdc_template_field(id);


--
-- Name: bdc_template_field bdc_template_field_version_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_field
    ADD CONSTRAINT bdc_template_field_version_id_fkey FOREIGN KEY (version_id) REFERENCES public.bdc_template_version(id) ON DELETE CASCADE;


--
-- Name: bdc_template_history bdc_template_history_operator_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_history
    ADD CONSTRAINT bdc_template_history_operator_id_fkey FOREIGN KEY (operator_id) REFERENCES public.bdc_user(id);


--
-- Name: bdc_template_history bdc_template_history_template_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_history
    ADD CONSTRAINT bdc_template_history_template_id_fkey FOREIGN KEY (template_id) REFERENCES public.bdc_ocr_template(id) ON DELETE CASCADE;


--
-- Name: bdc_template_validation bdc_template_validation_archive_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_validation
    ADD CONSTRAINT bdc_template_validation_archive_id_fkey FOREIGN KEY (archive_id) REFERENCES public.bdc_archive(id);


--
-- Name: bdc_template_validation bdc_template_validation_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_validation
    ADD CONSTRAINT bdc_template_validation_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.bdc_user(id);


--
-- Name: bdc_template_validation bdc_template_validation_template_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_validation
    ADD CONSTRAINT bdc_template_validation_template_id_fkey FOREIGN KEY (template_id) REFERENCES public.bdc_ocr_template(id);


--
-- Name: bdc_template_validation bdc_template_validation_validated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_validation
    ADD CONSTRAINT bdc_template_validation_validated_by_fkey FOREIGN KEY (validated_by) REFERENCES public.bdc_user(id);


--
-- Name: bdc_template_version bdc_template_version_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_version
    ADD CONSTRAINT bdc_template_version_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.bdc_user(id);


--
-- Name: bdc_template_version bdc_template_version_template_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_template_version
    ADD CONSTRAINT bdc_template_version_template_id_fkey FOREIGN KEY (template_id) REFERENCES public.bdc_ocr_template(id) ON DELETE CASCADE;


--
-- Name: bdc_user_division bdc_user_division_division_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user_division
    ADD CONSTRAINT bdc_user_division_division_id_fkey FOREIGN KEY (division_id) REFERENCES public.bdc_division(id) ON DELETE CASCADE;


--
-- Name: bdc_user_division bdc_user_division_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user_division
    ADD CONSTRAINT bdc_user_division_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.bdc_role(id);


--
-- Name: bdc_user_division bdc_user_division_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user_division
    ADD CONSTRAINT bdc_user_division_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.bdc_user(id) ON DELETE CASCADE;


--
-- Name: bdc_user_group bdc_user_group_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user_group
    ADD CONSTRAINT bdc_user_group_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.bdc_user(id);


--
-- Name: bdc_user_role bdc_user_role_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user_role
    ADD CONSTRAINT bdc_user_role_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.bdc_role(id) ON DELETE CASCADE;


--
-- Name: bdc_user_role bdc_user_role_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user_role
    ADD CONSTRAINT bdc_user_role_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.bdc_user(id) ON DELETE CASCADE;


--
-- Name: bdc_user_user_group bdc_user_user_group_group_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user_user_group
    ADD CONSTRAINT bdc_user_user_group_group_id_fkey FOREIGN KEY (group_id) REFERENCES public.bdc_user_group(id) ON DELETE CASCADE;


--
-- Name: bdc_user_user_group bdc_user_user_group_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bdc_user_user_group
    ADD CONSTRAINT bdc_user_user_group_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.bdc_user(id) ON DELETE CASCADE;


--
-- Name: item item_owner_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.item
    ADD CONSTRAINT item_owner_id_fkey FOREIGN KEY (owner_id) REFERENCES public."user"(id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--

\unrestrict NRW2UowHxe1Iaks0INWOpam5G4c9LZ5sbDeAU1x0IOcuH2ZHjeb8ZhO4g4D66pt

