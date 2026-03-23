/**
 * OCR 模板验证模块
 * 提供 OCR 模板的配置、验证和保存功能
 *
 * @module systems/data_governance/template
 */

// 类型
export * from "./types"

// 工具函数
export * from "./utils/pinyin"
export * from "./utils/promptGenerator"
export * from "./utils/bbox"

// 组件
export { ArchiveSelector } from "./components/ArchiveSelector"
export { FieldConfiguration } from "./components/FieldConfiguration"
export { ImagePreview } from "./components/ImagePreview"
export { ModelSettings } from "./components/ModelSettings"
export { ResultViewer } from "./components/ResultViewer"
export { TemplateSaver } from "./components/TemplateSaver"

// 页面
export { TemplateValidationPage } from "./pages/TemplateValidationPage"
