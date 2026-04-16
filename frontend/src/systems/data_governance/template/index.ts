/**
 * OCR 模板验证模块
 * 提供 OCR 模板的配置、验证和保存功能
 *
 * @module systems/data_governance/template
 */

// API 客户端
export { archiveApi } from "./api/client"
export { ocrApi } from "./api/ocr-client"
// 组件
export { ArchiveSelector } from "./components/ArchiveSelector"
export { FieldConfiguration } from "./components/FieldConfiguration"
export { ImagePreview } from "./components/ImagePreview"
export { ModelSettings } from "./components/ModelSettings"
export { ResultViewer } from "./components/ResultViewer"
export { TemplateSaver } from "./components/TemplateSaver"
// Hooks
export { useArchiveSearch } from "./hooks/useArchiveSearch"
export { useDistrict } from "./hooks/useDistrict"
export { useFieldMapping } from "./hooks/useFieldMapping"
export { useModelConfig } from "./hooks/useModelConfig"
export { useOCRRecognition } from "./hooks/useOCRRecognition"
export { usePromptTemplates } from "./hooks/usePromptTemplates"
export { useSystemData } from "./hooks/useSystemData"
export { useTemplate } from "./hooks/useTemplate"
// 页面
export { TemplateListPage } from "./pages/TemplateListPage"
export { TemplateValidationPage } from "./pages/TemplateValidationPage"
// Store
export { BUSINESS_FIELDS, useTemplateStore } from "./stores/templateStore"
// 类型
export * from "./types"
export * from "./utils/bbox"
// 工具函数
export * from "./utils/pinyin"
export * from "./utils/promptGenerator"
