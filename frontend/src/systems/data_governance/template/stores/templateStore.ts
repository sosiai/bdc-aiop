/**
 * 模板验证 Zustand Store
 * 管理模板验证全流程状态
 *
 * @module systems/data_governance/template/stores/templateStore
 */

import { create } from "zustand"
import type {
  Archive,
  ArchiveBatch,
  BusinessField,
  OcrResult,
  OcrReturnField,
  OcrTask,
  ProcessState,
  TemplateStatus,
} from "../types"
import { toPinyin } from "../utils/pinyin"

/** 业务字段常量（默认空，加载后替换） */
export const BUSINESS_FIELDS: BusinessField[] = []

/** 档案相关状态 */
interface ArchiveState {
  uploadMode: "existing" | "upload"
  archiveBatches: ArchiveBatch[]
  selectedBatchId: string
  selectedArchiveType: string
  archiveKeyword: string
  archives: Archive[]
  archivePage: number
  archiveTotal: number
  archiveTotalPages: number
  selectedArchiveId: string
  uploadedFiles: File[]
  uploadDragOver: boolean
  uploadArchiveType: string
  loadingBatches: boolean
  loadingArchives: boolean
  /** 上传模式下的档案ID（创建档案后设置） */
  uploadedArchiveId: number | null
  /** 档案类型名称到 code 的映射 */
  archiveTypeNameToCode: Record<string, string>
  /** 档案类型 code 到名称的映射（用于从模板加载时反查） */
  archiveTypeCodeToName: Record<string, string>
}

/** 字段配置状态 */
interface FieldState {
  selectedFieldIds: string[]
  fieldMappings: Record<string, OcrReturnField[]>
  expandedFieldIds: Set<string>
}

/** 模型设置状态 */
interface ModelState {
  ocrModel: string
  workflowId: string
  systemPrompt: string
  userPrompt: string
  /** 用户提示词历史记录 */
  promptHistory: string[]
}

/** 结果查看状态 */
interface ResultState {
  task: OcrTask | null
  result: OcrResult | null
  processState: ProcessState
  progress: number
  currentStep: string
  estimatedTime: number
  satisfactionRating: "satisfied" | "neutral" | "unsatisfied" | undefined
  satisfactionFeedback: string
  validationId: string | null
}

/** 图片预览状态 */
interface PreviewState {
  previewPage: number
  zoom: number
  rotation: number
  showAnnotations: boolean
  highlightedAnnotationId: string | null
  archiveFiles: {
    id: number
    file_path?: string
    file_name: string
    page_number: number
  }[]
  uploadedPreviewUrls: string[]
}

/** 模板保存状态 */
interface TemplateState {
  templateName: string
  templateStatus: TemplateStatus
  changeDescription: string
  currentTemplateId: string | null
}

/** 区县状态 */
interface DistrictState {
  divisions: Array<{ id: number; name: string }>
  userDivisionIds: number[]
  selectedDivisionId: number | null
  loadingDivisions: boolean
}

/** UI 状态 */
interface UIState {
  expandedModules: Set<string>
  /** 当前需要聚焦的区块（用于表单校验失败后滚动聚焦） */
  focusSection: string | null
  /** 全局表单校验错误 */
  validationError: {
    section: string
    message: string
    /** 可选：指定聚焦的目标字段 selector */
    targetSelector?: string
  } | null
}

/** 主数据状态 */
interface SystemDataState {
  businessFields: BusinessField[]
  archiveTypes: string[]
  ocrModels: Array<{
    id: string
    name: string
    provider: "internal" | "ollama" | "custom" | "ceyuan" | "paddleocr" | "http" | "aliyun" | "ppocrv6"
  }>
  loadingBusinessFields: boolean
  loadingArchiveTypes: boolean
  loadingOcrModels: boolean
}

/** 完整 Store 类型 */
export interface TemplateStore
  extends ArchiveState,
    FieldState,
    ModelState,
    ResultState,
    PreviewState,
    TemplateState,
    DistrictState,
    UIState,
    SystemDataState {
  // ===== 计算属性 =====
  selectedFields: BusinessField[]
  selectedArchive: Archive | null
  previewTotalPages: number

  // ===== 档案 Actions =====
  setUploadMode: (mode: "existing" | "upload") => void
  setArchiveBatches: (batches: ArchiveBatch[]) => void
  setSelectedBatchId: (id: string) => void
  setSelectedArchiveType: (type: string) => void
  setArchiveKeyword: (keyword: string) => void
  setArchives: (archives: Archive[]) => void
  setArchivePage: (page: number) => void
  setArchiveTotal: (total: number) => void
  setArchiveTotalPages: (pages: number) => void
  setSelectedArchiveId: (id: string) => void
  setUploadedFiles: (files: File[]) => void
  addUploadedFiles: (files: File[]) => void
  removeUploadedFile: (index: number) => void
  setUploadDragOver: (over: boolean) => void
  setUploadArchiveType: (type: string) => void
  setLoadingBatches: (loading: boolean) => void
  setLoadingArchives: (loading: boolean) => void
  setUploadedArchiveId: (id: number | null) => void
  setArchiveTypeNameToCode: (map: Record<string, string>) => void
  setArchiveTypeCodeToName: (map: Record<string, string>) => void
  resetArchiveSearch: () => void
  loadArchives: (page?: number) => Promise<void>

  // ===== 字段 Actions =====
  toggleFieldSelection: (fieldId: string) => void
  setSelectedFieldIds: (ids: string[]) => void
  setFieldMappings: (mappings: Record<string, OcrReturnField[]>) => void
  addMapping: (fieldId: string) => void
  removeMapping: (fieldId: string, mappingId: string) => void
  moveMapping: (
    fieldId: string,
    mappingId: string,
    direction: "up" | "down",
  ) => void
  reorderMapping: (
    fieldId: string,
    fromMappingId: string,
    toMappingId: string,
  ) => void
  updateMapping: (
    fieldId: string,
    mappingId: string,
    patch: Partial<OcrReturnField>,
  ) => void
  toggleExpand: (fieldId: string) => void
  setExpandedFieldIds: (ids: Set<string>) => void

  // ===== 模型 Actions =====
  setOcrModel: (model: string) => void
  setWorkflowId: (workflowId: string) => void
  setSystemPrompt: (prompt: string) => void
  setUserPrompt: (prompt: string) => void
  loadPromptHistory: () => void

  // ===== 结果 Actions =====
  setTask: (task: OcrTask | null) => void
  setResult: (result: OcrResult | null) => void
  setProcessState: (state: ProcessState) => void
  setProgress: (progress: number) => void
  setCurrentStep: (step: string) => void
  setEstimatedTime: (time: number) => void
  setSatisfactionRating: (
    rating: "satisfied" | "neutral" | "unsatisfied" | undefined,
  ) => void
  setSatisfactionFeedback: (feedback: string) => void
  setValidationId: (id: string | null) => void

  // ===== 预览 Actions =====
  setPreviewPage: (page: number) => void
  setZoom: (zoom: number) => void
  setRotation: (rotation: number) => void
  setShowAnnotations: (show: boolean) => void
  setHighlightedAnnotationId: (id: string | null) => void
  setArchiveFiles: (
    files: {
      id: number
      file_path?: string
      file_name: string
      page_number: number
    }[],
  ) => void
  setUploadedPreviewUrls: (urls: string[]) => void
  rotateImage: () => void

  // ===== 模板 Actions =====
  setTemplateName: (name: string) => void
  setTemplateStatus: (status: TemplateStatus) => void
  setChangeDescription: (desc: string) => void
  setCurrentTemplateId: (id: string | null) => void

  // ===== 区县 Actions =====
  setDivisions: (divisions: Array<{ id: number; name: string }>) => void
  setUserDivisionIds: (ids: number[]) => void
  setSelectedDivisionId: (id: number | null) => void
  setLoadingDivisions: (loading: boolean) => void

  // ===== UI Actions =====
  toggleModule: (key: string) => void
  setFocusSection: (section: string | null) => void
  setValidationError: (error: {
    section: string
    message: string
    targetSelector?: string
  }) => void
  clearValidationError: () => void

  // ===== 主数据 Actions =====
  setBusinessFields: (fields: BusinessField[]) => void
  setArchiveTypes: (types: string[]) => void
  setOcrModels: (
    models: Array<{
      id: string
      name: string
      provider: "internal" | "ollama" | "custom" | "ceyuan" | "paddleocr" | "http" | "aliyun" | "ppocrv6"
    }>,
  ) => void
  setLoadingBusinessFields: (loading: boolean) => void
  setLoadingArchiveTypes: (loading: boolean) => void
  setLoadingOcrModels: (loading: boolean) => void

  // ===== 初始化 Actions =====
  resetAll: () => void
  loadTemplateForEdit: (templateId: string) => Promise<void>
}

/** 创建默认字段映射 */
function _createDefaultMappings(
  fields: BusinessField[],
): Record<string, OcrReturnField[]> {
  return fields.reduce<Record<string, OcrReturnField[]>>((acc, field) => {
    acc[field.id] = [
      {
        id: `${field.id}-1`,
        label: field.name,
        jsonKey: toPinyin(field.name),
        description: field.description,
      },
    ]
    return acc
  }, {})
}

const MODULES = [
  { key: "archive", label: "档案选择" },
  { key: "field", label: "字段设置" },
  { key: "model", label: "模型设置" },
  { key: "result", label: "处理结果" },
  { key: "save", label: "保存模板" },
] as const

type ModuleKey = (typeof MODULES)[number]["key"]

const initialArchiveState: ArchiveState = {
  uploadMode: "existing",
  archiveBatches: [],
  selectedBatchId: "",
  selectedArchiveType: "",
  archiveKeyword: "",
  archives: [],
  archivePage: 1,
  archiveTotal: 0,
  archiveTotalPages: 1,
  selectedArchiveId: "",
  uploadedFiles: [],
  uploadDragOver: false,
  uploadArchiveType: "",
  loadingBatches: false,
  loadingArchives: false,
  uploadedArchiveId: null,
  archiveTypeNameToCode: {},
  archiveTypeCodeToName: {},
}

const initialFieldState: FieldState = {
  // 初始为空，等 useSystemData 加载业务字段后再设置默认值
  selectedFieldIds: [],
  fieldMappings: {},
  expandedFieldIds: new Set(),
}

const initialModelState: ModelState = {
  ocrModel: "qwen2.5vl:7b",
  workflowId: "",
  systemPrompt: `## Role\n你是一位有多年经验的OCR识别专家。\n## Goal\n按照JSON SCHEMA要求输出结果。`,
  userPrompt: "",
  promptHistory: [],
}

const initialResultState: ResultState = {
  task: null,
  result: null,
  processState: "idle",
  progress: 0,
  currentStep: "正在处理...",
  estimatedTime: 0,
  satisfactionRating: undefined,
  satisfactionFeedback: "",
  validationId: null,
}

const initialPreviewState: PreviewState = {
  previewPage: 1,
  zoom: 1,
  rotation: 0,
  showAnnotations: true,
  highlightedAnnotationId: null,
  archiveFiles: [],
  uploadedPreviewUrls: [],
}

const initialTemplateState: TemplateState = {
  templateName: "",
  templateStatus: "DRAFT",
  changeDescription: "",
  currentTemplateId: null,
}

const initialDistrictState: DistrictState = {
  divisions: [],
  userDivisionIds: [],
  selectedDivisionId: null,
  loadingDivisions: false,
}

const initialUIState: UIState = {
  expandedModules: new Set(MODULES.map((m) => m.key)),
  focusSection: null,
  validationError: null,
}

const initialSystemDataState: SystemDataState = {
  businessFields: [],
  archiveTypes: [],
  ocrModels: [],
  loadingBusinessFields: false,
  loadingArchiveTypes: false,
  loadingOcrModels: false,
}

export const useTemplateStore = create<TemplateStore>()((set, get) => ({
  // ===== 初始状态 =====
  ...initialArchiveState,
  ...initialFieldState,
  ...initialModelState,
  ...initialResultState,
  ...initialPreviewState,
  ...initialTemplateState,
  ...initialDistrictState,
  ...initialUIState,
  ...initialSystemDataState,

  // ===== 计算属性 =====
  get selectedFields() {
    const { selectedFieldIds, businessFields } = get()
    return businessFields.filter((f) => selectedFieldIds.includes(f.id))
  },

  get selectedArchive() {
    const { archives, selectedArchiveId } = get()
    return archives.find((a) => a.id === selectedArchiveId) ?? null
  },

  get previewTotalPages() {
    const { uploadMode, uploadedFiles, selectedArchive } = get()
    return uploadMode === "upload"
      ? Math.max(1, uploadedFiles.length)
      : (selectedArchive?.pages ?? 1)
  },

  // ===== 档案 Actions =====
  setUploadMode: (mode) => set({ uploadMode: mode }),
  setArchiveBatches: (batches) => set({ archiveBatches: batches }),
  setSelectedBatchId: (id) => set({ selectedBatchId: id }),
  setSelectedArchiveType: (type) => set({ selectedArchiveType: type }),
  setArchiveKeyword: (keyword) => set({ archiveKeyword: keyword }),
  setArchives: (archives) => set({ archives }),
  setArchivePage: (page) => set({ archivePage: page }),
  setArchiveTotal: (total) => set({ archiveTotal: total }),
  setArchiveTotalPages: (pages) => set({ archiveTotalPages: pages }),
  setSelectedArchiveId: (id) => set({ selectedArchiveId: id }),
  setUploadedFiles: (files) => set({ uploadedFiles: files }),
  addUploadedFiles: (files) =>
    set((s) => {
      const newUploadedFiles = [...s.uploadedFiles, ...files].slice(0, 10)
      const startPage = s.archiveFiles.length
      const newArchiveFiles = files.map((file, i) => ({
        id: -1 - s.archiveFiles.length - i, // 临时负数 ID
        file_name: file.name,
        page_number: startPage + i + 1,
      }))
      return {
        uploadedFiles: newUploadedFiles,
        archiveFiles: [...s.archiveFiles, ...newArchiveFiles],
      }
    }),
  removeUploadedFile: (index) =>
    set((s) => {
      const newUploadedFiles = s.uploadedFiles.filter((_, i) => i !== index)
      const newArchiveFiles = s.archiveFiles.filter((_, i) => {
        // 跳过被删除文件对应的 archiveFiles 条目
        // 上传模式下 archiveFiles 和 uploadedFiles 是一一对应的
        if (s.uploadedFiles.length !== s.archiveFiles.length) return true
        return i !== index
      })
      return {
        uploadedFiles: newUploadedFiles,
        archiveFiles: newArchiveFiles,
      }
    }),
  setUploadDragOver: (over) => set({ uploadDragOver: over }),
  setUploadArchiveType: (type) => set({ uploadArchiveType: type }),
  setLoadingBatches: (loading) => set({ loadingBatches: loading }),
  setLoadingArchives: (loading) => set({ loadingArchives: loading }),
  setUploadedArchiveId: (id) => set({ uploadedArchiveId: id }),
  setArchiveTypeNameToCode: (map) => set({ archiveTypeNameToCode: map }),
  setArchiveTypeCodeToName: (map) => set({ archiveTypeCodeToName: map }),

  resetArchiveSearch: () =>
    set({
      selectedBatchId: "",
      selectedArchiveType: "",
      archiveKeyword: "",
      selectedArchiveId: "",
    }),

  loadArchives: async (_page?: number) => {
    // 实际加载逻辑由 hook 中的 archiveApi 调用后 setArchives 更新
    set({ archivePage: _page ?? 1 })
  },

  // ===== 字段 Actions =====
  toggleFieldSelection: (fieldId) =>
    set((s) => {
      const newIds = s.selectedFieldIds.includes(fieldId)
        ? s.selectedFieldIds.filter((id) => id !== fieldId)
        : [...s.selectedFieldIds, fieldId]
      return { selectedFieldIds: newIds }
    }),

  setSelectedFieldIds: (ids) => set({ selectedFieldIds: ids }),

  setFieldMappings: (mappings) => set({ fieldMappings: mappings }),

  addMapping: (fieldId) =>
    set((s) => {
      const businessField = s.businessFields.find((f) => f.id === fieldId)
      const list = [...(s.fieldMappings[fieldId] ?? [])]
      list.push({
        id: `${fieldId}-${Date.now()}`,
        label: businessField?.name ?? "新字段",
        jsonKey: toPinyin(businessField?.name ?? "新字段"),
        description: businessField?.description ?? "",
      })
      return { fieldMappings: { ...s.fieldMappings, [fieldId]: list } }
    }),

  removeMapping: (fieldId, mappingId) =>
    set((s) => ({
      fieldMappings: {
        ...s.fieldMappings,
        [fieldId]: (s.fieldMappings[fieldId] ?? []).filter(
          (m) => m.id !== mappingId,
        ),
      },
    })),

  moveMapping: (fieldId, mappingId, direction) =>
    set((s) => {
      const list = [...(s.fieldMappings[fieldId] ?? [])]
      const idx = list.findIndex((m) => m.id === mappingId)
      if (idx < 0) return s
      const newIdx = direction === "up" ? idx - 1 : idx + 1
      if (newIdx < 0 || newIdx >= list.length) return s
      ;[list[idx], list[newIdx]] = [list[newIdx], list[idx]]
      return { fieldMappings: { ...s.fieldMappings, [fieldId]: list } }
    }),

  reorderMapping: (fieldId, fromMappingId, toMappingId) =>
    set((s) => {
      if (fromMappingId === toMappingId) return s

      const list = [...(s.fieldMappings[fieldId] ?? [])]
      const fromIndex = list.findIndex(
        (mapping) => mapping.id === fromMappingId,
      )
      const toIndex = list.findIndex((mapping) => mapping.id === toMappingId)

      if (fromIndex < 0 || toIndex < 0) return s

      const [moved] = list.splice(fromIndex, 1)
      list.splice(toIndex, 0, moved)

      return { fieldMappings: { ...s.fieldMappings, [fieldId]: list } }
    }),

  updateMapping: (fieldId, mappingId, patch) =>
    set((s) => ({
      fieldMappings: {
        ...s.fieldMappings,
        [fieldId]: (s.fieldMappings[fieldId] ?? []).map((m) =>
          m.id === mappingId ? { ...m, ...patch } : m,
        ),
      },
    })),

  toggleExpand: (fieldId) =>
    set((s) => {
      const next = new Set(s.expandedFieldIds)
      if (next.has(fieldId)) next.delete(fieldId)
      else next.add(fieldId)
      return { expandedFieldIds: next }
    }),

  setExpandedFieldIds: (ids) => set({ expandedFieldIds: ids }),

  // ===== 模型 Actions =====
  setOcrModel: (model) => set({ ocrModel: model || "qwen2.5vl:7b" }),
  setWorkflowId: (workflowId) => set({ workflowId }),
  setSystemPrompt: (prompt) => set({ systemPrompt: prompt }),
  setUserPrompt: (prompt) => {
    // 添加到历史记录
    set((state) => {
      const history = state.promptHistory.filter((p) => p !== prompt)
      const newHistory = [prompt, ...history].slice(0, 20) // 最多保留20条
      // 保存到 localStorage
      try {
        localStorage.setItem("prompt_history", JSON.stringify(newHistory))
      } catch {}
      return { userPrompt: prompt, promptHistory: newHistory }
    })
  },
  /** 从 localStorage 加载历史记录 */
  loadPromptHistory: () => {
    try {
      const saved = localStorage.getItem("prompt_history")
      if (saved) {
        const history = JSON.parse(saved) as string[]
        set({ promptHistory: history })
      }
    } catch {}
  },

  // ===== 结果 Actions =====
  setTask: (task) => set({ task }),
  setResult: (result) => set({ result }),
  setProcessState: (state) => set({ processState: state }),
  setProgress: (progress) => set({ progress }),
  setCurrentStep: (step) => set({ currentStep: step }),
  setEstimatedTime: (time) => set({ estimatedTime: time }),
  setSatisfactionRating: (rating) => set({ satisfactionRating: rating }),
  setSatisfactionFeedback: (feedback) =>
    set({ satisfactionFeedback: feedback }),
  setValidationId: (id) => set({ validationId: id }),

  // ===== 预览 Actions =====
  setPreviewPage: (page) => set({ previewPage: page }),
  setZoom: (zoom) => set({ zoom }),
  setRotation: (rotation) => set({ rotation }),
  setShowAnnotations: (show) => set({ showAnnotations: show }),
  setHighlightedAnnotationId: (id) => set({ highlightedAnnotationId: id }),
  setArchiveFiles: (files) => set({ archiveFiles: files }),
  setUploadedPreviewUrls: (urls) => set({ uploadedPreviewUrls: urls }),
  rotateImage: () => set((s) => ({ rotation: (s.rotation + 90) % 360 })),

  // ===== 模板 Actions =====
  setTemplateName: (name) => set({ templateName: name }),
  setTemplateStatus: (status) => set({ templateStatus: status }),
  setChangeDescription: (desc) => set({ changeDescription: desc }),
  setCurrentTemplateId: (id) => set({ currentTemplateId: id }),

  // ===== 区县 Actions =====
  setDivisions: (divisions) => set({ divisions }),
  setUserDivisionIds: (ids) => set({ userDivisionIds: ids }),
  setSelectedDivisionId: (id) => set({ selectedDivisionId: id }),
  setLoadingDivisions: (loading) => set({ loadingDivisions: loading }),

  // ===== UI Actions =====
  toggleModule: (key) =>
    set((s) => {
      const next = new Set(s.expandedModules)
      if (next.has(key)) next.delete(key as ModuleKey)
      else next.add(key as ModuleKey)
      return { expandedModules: next }
    }),
  setFocusSection: (section) => set({ focusSection: section }),
  setValidationError: (error) => set({ validationError: error }),
  clearValidationError: () => set({ validationError: null }),

  // ===== 主数据 Actions =====
  setBusinessFields: (fields) => set({ businessFields: fields }),
  setArchiveTypes: (types) => set({ archiveTypes: types }),
  setOcrModels: (models) => set({ ocrModels: models }),
  setLoadingBusinessFields: (loading) =>
    set({ loadingBusinessFields: loading }),
  setLoadingArchiveTypes: (loading) => set({ loadingArchiveTypes: loading }),
  setLoadingOcrModels: (loading) => set({ loadingOcrModels: loading }),

  // ===== 初始化 Actions =====
  resetAll: () =>
    set({
      ...initialArchiveState,
      ...initialFieldState,
      ...initialModelState,
      ...initialResultState,
      ...initialPreviewState,
      ...initialTemplateState,
      ...initialDistrictState,
      ...initialUIState,
      ...initialSystemDataState,
    }),

  loadTemplateForEdit: async (templateId) => {
    // 由 hook 调用 API 后更新状态
    set({ currentTemplateId: templateId })
  },
}))
