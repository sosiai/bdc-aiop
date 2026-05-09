import type { OcrTemplateCreate, OcrTemplateUpdate } from "../api/ocr-types"

interface TemplatePayloadOptions {
  name: string
  archiveType: string
  archiveId?: string
  ocrModel: string
  systemPrompt: string
  userPrompt: string
  outputSchema: Record<string, unknown>
  workflowId?: string
  changeDescription: string
}

/** 构建创建模板的 payload（createTemplate） */
export function buildTemplateCreatePayload(
  options: TemplatePayloadOptions,
): OcrTemplateCreate {
  const {
    name,
    archiveType,
    ocrModel,
    systemPrompt,
    userPrompt,
    outputSchema,
    workflowId,
  } = options

  return {
    name,
    archive_type: archiveType,
    model_name: ocrModel,
    system_prompt: systemPrompt,
    user_prompt: userPrompt,
    output_schema: outputSchema,
    workflow_id: workflowId || undefined,
  } as OcrTemplateCreate
}

/** 构建更新模板的 payload（updateTemplate） */
export function buildTemplateUpdatePayload(
  options: TemplatePayloadOptions,
): OcrTemplateUpdate {
  const {
    name,
    archiveType,
    ocrModel,
    systemPrompt,
    userPrompt,
    outputSchema,
    workflowId,
    changeDescription,
  } = options

  return {
    name,
    archive_type: archiveType,
    model_name: ocrModel,
    change_description: changeDescription,
    system_prompt: systemPrompt,
    user_prompt: userPrompt,
    output_schema: outputSchema,
    workflow_id: workflowId || undefined,
  } as OcrTemplateUpdate
}
