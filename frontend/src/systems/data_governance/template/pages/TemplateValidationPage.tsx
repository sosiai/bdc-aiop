/**
 * OCR 模板验证主页面
 * 整合所有子组件，实现完整的模板验证流程
 *
 * @module systems/data_governance/template/pages/TemplateValidationPage
 */

import { useNavigate, useParams } from "@tanstack/react-router"
import { ArrowLeft, Loader2, Play } from "lucide-react"
import { useCallback, useEffect, useMemo } from "react"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { ScrollArea } from "@/components/ui/scroll-area"
import {
  useArchiveSearch,
  useFieldMapping,
  useModelConfig,
  useOCRRecognition,
  useSystemData,
  useTemplate,
  useTemplateStore,
} from ".."
import { archiveApi } from "../api"
import { ArchiveSelector } from "../components/ArchiveSelector"
import { FieldConfiguration } from "../components/FieldConfiguration"
import { ImagePreview } from "../components/ImagePreview"
import { ModelSettings } from "../components/ModelSettings"
import { ResultViewer } from "../components/ResultViewer"
import { TemplateSaver } from "../components/TemplateSaver"
import { generateUserPrompt } from "../utils/promptGenerator"

/**
 * OCR 模板验证主页面
 */
export function TemplateValidationPage() {
  const navigate = useNavigate()
  const params = useParams({ strict: false })
  const templateId = params.id

  // ===== Store =====
  const store = useTemplateStore()
  const {
    // Archive
    uploadMode,
    archiveBatches,
    selectedBatchId,
    selectedArchiveType,
    archiveKeyword,
    archives,
    archivePage,
    archiveTotal,
    archiveTotalPages,
    selectedArchiveId,
    uploadedFiles,
    uploadDragOver,
    uploadArchiveType,
    loadingBatches,
    loadingArchives,
    setSelectedArchiveId,
    setUploadMode,
    setSelectedBatchId,
    setSelectedArchiveType,
    setArchiveKeyword,
    setUploadDragOver,
    setUploadArchiveType,
    setUploadedFiles,
    addUploadedFiles,
    removeUploadedFile,
    // Preview
    previewPage,
    zoom,
    rotation,
    showAnnotations,
    highlightedAnnotationId,
    archiveFiles,
    uploadedPreviewUrls,
    setPreviewPage,
    setZoom,
    setRotation,
    setShowAnnotations,
    setHighlightedAnnotationId,
    setArchiveFiles,
    setUploadedPreviewUrls,
    // Template
    templateName,
    templateStatus,
    changeDescription,
    currentTemplateId,
    setTemplateName,
    setTemplateStatus,
    setChangeDescription,
    // UI
    expandedModules,
    toggleModule,
    validationError,
    setValidationError,
    clearValidationError,
    // Result (read from store for UI)
    result,
  } = store

  // ===== Hooks =====
  const { loadBatches, loadArchives, searchArchives } = useArchiveSearch()
  const { businessFields, archiveTypes, ocrModels } = useSystemData()
  const {
    selectedFieldIds,
    fieldMappings,
    expandedFieldIds,
    toggleField,
    handleAddMapping,
    handleRemoveMapping,
    handleMoveMapping,
    handleUpdateMapping,
    handleToggleExpand,
    selectedFields,
  } = useFieldMapping()
  const {
    ocrModel,
    systemPrompt,
    userPrompt,
    setOcrModel,
    setSystemPrompt,
    setUserPrompt,
  } = useModelConfig()
  const {
    processState,
    progress,
    currentStep,
    estimatedTime,
    executeOcr,
    submitFeedback,
    setSatisfactionRating,
    setSatisfactionFeedback,
    resumeValidation,
  } = useOCRRecognition()
  const { saveTemplate, saveAndTest, loadTemplate } = useTemplate()

  // ===== 计算属性 =====
  const selectedArchive =
    archives.find((a) => a.id === selectedArchiveId) ?? null
  const previewTotalPages =
    uploadMode === "upload"
      ? Math.max(1, uploadedFiles.length)
      : (selectedArchive?.pages ?? 1)

  // ===== 初始化加载 =====
  useEffect(() => {
    // 直接调用 loadBatches，避免 useCallback 循环依赖问题
    const load = async () => {
      const { setLoadingBatches, setArchiveBatches } =
        useTemplateStore.getState()
      setLoadingBatches(true)
      try {
        const response = await archiveApi.listBatches({ page_size: 100 })
        setArchiveBatches(
          response.items.map((b: { id: number; batch_name: string }) => ({
            id: String(b.id),
            name: b.batch_name,
          })),
        )
      } catch (error) {
        console.error("加载批次失败:", error)
      } finally {
        setLoadingBatches(false)
      }
    }
    load()
  }, [])

  // ===== 字段变化时自动生成用户提示词 =====
  // 使用 useMemo 稳定 selectedFields 引用，避免无限循环
  const stableSelectedFields = useMemo(() => {
    return businessFields.filter((f) => selectedFieldIds.includes(f.id))
  }, [businessFields, selectedFieldIds])

  useEffect(() => {
    if (stableSelectedFields.length > 0) {
      const newPrompt = generateUserPrompt(stableSelectedFields)
      setUserPrompt(newPrompt)
    } else {
      setUserPrompt("")
    }
  }, [stableSelectedFields, setUserPrompt])

  // ===== 档案类型变化时自动设置模板名称（仅新建模板时） =====
  useEffect(() => {
    // 只有新建模板时才自动设置名称，编辑已有模板时不覆盖
    if (currentTemplateId) return

    const archiveType =
      uploadMode === "upload"
        ? uploadArchiveType
        : (selectedArchive?.archiveType ?? "")

    if (archiveType) {
      setTemplateName(`${archiveType} OCR 模板 v1.0`)
    }
  }, [
    uploadArchiveType,
    selectedArchive?.archiveType,
    uploadMode,
    currentTemplateId,
    setTemplateName,
  ])

  // ===== 编辑/新建模式初始化 =====
  useEffect(() => {
    if (templateId) {
      // 编辑模式：加载已有模板数据
      loadTemplate(templateId)
    } else {
      // 新建模式：重置所有状态
      // 使用 getState() 避免 store 引用作为依赖项导致无限循环
      useTemplateStore.getState().resetAll()
    }
  }, [templateId, loadTemplate])

  // ===== 恢复验证状态（刷新页面后） =====
  useEffect(() => {
    // 等待模板加载完成后再恢复验证状态
    const timer = setTimeout(() => {
      resumeValidation()
    }, 500)
    return () => clearTimeout(timer)
  }, [resumeValidation])

  // ===== 表单校验失败时滚动聚焦 =====
  useEffect(() => {
    if (validationError) {
      const sectionEl = document.getElementById(
        `section-${validationError.section}`,
      )
      if (sectionEl) {
        sectionEl.scrollIntoView({ behavior: "smooth", block: "start" })
      }

      // 如果有指定目标 selector，聚焦/点击目标元素
      if (validationError.targetSelector) {
        // 优先从 document 级别查找（按钮等元素可能在 section 外部）
        const selector = validationError.targetSelector
        const target = document.querySelector<HTMLElement>(selector)

        if (target) {
          if (target.tagName === "BUTTON") {
            // 按钮：先点击触发操作（如切换 tab），再聚焦
            target.click()
            // 延迟聚焦到目标元素，等待 DOM 更新
            setTimeout(() => {
              const delayedTarget =
                document.querySelector<HTMLElement>(selector)
              delayedTarget?.focus()
            }, 100)
          } else {
            target.focus()
          }
        } else if (sectionEl) {
          // fallback: 聚焦区块内第一个可交互元素
          const firstInput = sectionEl.querySelector<HTMLElement>(
            "input, select, textarea, button:not(:disabled)",
          )
          firstInput?.focus()
        }
      } else if (sectionEl) {
        const firstInput = sectionEl.querySelector<HTMLElement>(
          "input, select, textarea, button:not(:disabled)",
        )
        firstInput?.focus()
      }

      // 滚动聚焦后清除错误（用户交互后由各模块自行清除）
      clearValidationError()
    }
  }, [validationError, clearValidationError])

  // ===== 加载档案预览 =====
  const loadArchivePreview = useCallback(
    async (archiveId: string) => {
      try {
        const files = await archiveApi.getArchiveFiles(Number(archiveId))
        setArchiveFiles(files)
        const previewUrls = files.map((f) =>
          f.file_path ? `/api/v1/dg/archive/files/${f.id}/preview` : "",
        )
        if (previewUrls.length > 0) {
          setUploadedPreviewUrls(previewUrls)
        }
      } catch (error) {
        console.error("加载档案文件失败:", error)
        setArchiveFiles([])
        setUploadedPreviewUrls([])
      }
    },
    [setArchiveFiles, setUploadedPreviewUrls],
  )

  // ===== 选择档案时加载预览 =====
  useEffect(() => {
    if (selectedArchiveId && uploadMode === "existing") {
      loadArchivePreview(selectedArchiveId)
    }
  }, [selectedArchiveId, uploadMode, loadArchivePreview])

  // ===== 加载上传文件的预览 URL =====
  useEffect(() => {
    const urls = uploadedFiles.map((file) => URL.createObjectURL(file))
    setUploadedPreviewUrls(urls)
    return () => {
      urls.forEach((url) => URL.revokeObjectURL(url))
    }
  }, [uploadedFiles, setUploadedPreviewUrls])

  // ===== 文件操作 =====
  const addFiles = (files: File[]) => addUploadedFiles(files)
  const removeFile = (index: number) => removeUploadedFile(index)

  // ===== 搜索档案 =====
  const handleSearch = () => searchArchives()

  // ===== 渲染 =====
  return (
    <div className="flex flex-col h-full bg-slate-50 dark:bg-slate-900">
      {/* 页面标题 */}
      <header className="bg-white dark:bg-slate-800 border-b border-slate-200 dark:border-slate-700 px-4 flex items-center justify-between sticky top-0 z-20 shadow-sm">
        <div className="flex items-center gap-2 text-sm">
          <span className="text-slate-400 dark:text-slate-500 font-bold">
            业务治理
          </span>
          <span className="text-slate-300 dark:text-slate-600">/</span>
          <span className="text-slate-900 dark:text-slate-100 font-black">
            OCR 模板验证
          </span>
        </div>
        <Button
          variant="default"
          size="sm"
          onClick={() => navigate({ to: "/data-governance/template" })}
          className="text-xs gap-1"
        >
          <ArrowLeft className="h-4 w-4" />
          返回列表
        </Button>
      </header>

      {/* 全局错误提示 */}
      {validationError && (
        <div className="mx-4 mt-3 px-4 py-3 text-sm text-red-600 bg-red-50 border border-red-200 rounded-lg dark:bg-red-900/20 dark:text-red-400 dark:border-red-800 flex items-center justify-between">
          <span>{validationError.message}</span>
          <Button
            variant="ghost"
            size="sm"
            onClick={clearValidationError}
            className="text-red-500 hover:text-red-600 h-6 px-2 text-xs"
          >
            关闭
          </Button>
        </div>
      )}

      {/* 主内容区 */}
      <div className="flex-1 flex gap-3 p-4 overflow-hidden">
        {/* 左侧配置面板 */}
        <div className="w-1/2 overflow-y-auto pr-1 space-y-2 scrollbar-thin scrollbar-thumb-slate-200">
          <ScrollArea className="h-full">
            {/* 模块 1: 档案选择 */}
            {expandedModules.has("archive") && (
              <div id="section-archive">
                <ArchiveSelector
                  archiveBatches={archiveBatches}
                  archives={archives}
                  archiveTotal={archiveTotal}
                  archivePage={archivePage}
                  archiveTotalPages={archiveTotalPages}
                  selectedArchiveId={selectedArchiveId}
                  selectedArchiveType={selectedArchiveType}
                  selectedBatchId={selectedBatchId}
                  archiveKeyword={archiveKeyword}
                  uploadMode={uploadMode}
                  uploadArchiveType={uploadArchiveType}
                  archiveTypes={archiveTypes}
                  uploadedFiles={uploadedFiles}
                  uploadDragOver={uploadDragOver}
                  onLoadArchives={loadArchives}
                  onResetSearch={() => {
                    setSelectedBatchId("")
                    setSelectedArchiveType("")
                    setArchiveKeyword("")
                    setSelectedArchiveId("")
                    loadArchives(1)
                  }}
                  onSelectArchive={setSelectedArchiveId}
                  onSetUploadMode={setUploadMode}
                  onSetBatchId={setSelectedBatchId}
                  onSetArchiveType={setSelectedArchiveType}
                  onSetKeyword={setArchiveKeyword}
                  onSetUploadArchiveType={setUploadArchiveType}
                  onSetDragOver={setUploadDragOver}
                  onAddFiles={addFiles}
                  onRemoveFile={removeFile}
                  onSearch={handleSearch}
                />
              </div>
            )}

            {/* 模块 2: 字段配置 */}
            {expandedModules.has("field") && (
              <div id="section-field">
                <FieldConfiguration
                  businessFields={businessFields}
                  selectedFieldIds={selectedFieldIds}
                  fieldMappings={fieldMappings}
                  expandedFieldIds={expandedFieldIds}
                  onToggleField={toggleField}
                  onAddMapping={handleAddMapping}
                  onRemoveMapping={handleRemoveMapping}
                  onMoveMapping={handleMoveMapping}
                  onUpdateMapping={handleUpdateMapping}
                  onToggleExpand={handleToggleExpand}
                />
              </div>
            )}

            {/* 模块 3: 模型设置 */}
            {expandedModules.has("model") && (
              <div id="section-model">
                <ModelSettings
                  ocrModel={ocrModel}
                  systemPrompt={systemPrompt}
                  userPrompt={userPrompt}
                  ocrModels={ocrModels}
                  onSetOcrModel={setOcrModel}
                  onSetSystemPrompt={setSystemPrompt}
                  onSetUserPrompt={setUserPrompt}
                />
              </div>
            )}

            {/* 模块 4: 执行按钮 */}
            {expandedModules.has("result") && (
              <div id="section-result">
                <Card className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl p-4 shadow-sm">
                  <div className="flex items-center gap-2 mb-4 border-b border-slate-50 dark:border-slate-700 pb-2">
                    <span className="w-5 h-5 bg-primary text-primary-foreground rounded-full flex items-center justify-center text-[10px] font-black">
                      4
                    </span>
                    <h3 className="text-sm font-bold text-slate-700 dark:text-slate-200">
                      处理结果
                    </h3>
                  </div>
                  <Button
                    onClick={executeOcr}
                    disabled={processState === "loading"}
                    className="w-full bg-primary hover:bg-primary/90"
                    size="lg"
                  >
                    {processState === "loading" ? (
                      <>
                        <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                        处理中...
                      </>
                    ) : (
                      <>
                        <Play className="mr-2 h-4 w-4" />
                        执行提取
                      </>
                    )}
                  </Button>
                  {processState === "loading" && (
                    <div className="mt-3 space-y-2">
                      <div className="flex items-center justify-between text-xs">
                        <span className="text-slate-600 dark:text-slate-300">
                          {currentStep}
                        </span>
                        <span className="font-bold text-blue-600">
                          {progress}%
                        </span>
                      </div>
                      <Progress value={progress} className="h-2" />
                      {estimatedTime !== undefined && estimatedTime > 0 && (
                        <p className="text-xs text-slate-500 dark:text-slate-400">
                          预计剩余时间：
                          {estimatedTime < 60
                            ? `${estimatedTime}秒`
                            : `${Math.floor(estimatedTime / 60)}分${estimatedTime % 60 > 0 ? `${estimatedTime % 60}秒` : ""}`}
                        </p>
                      )}
                    </div>
                  )}
                </Card>
              </div>
            )}

            {/* 模块 5: 模板保存 */}
            {expandedModules.has("save") && (
              <div id="section-save">
                <TemplateSaver
                  templateName={templateName}
                  templateStatus={templateStatus}
                  changeDescription={changeDescription}
                  fieldCount={selectedFields.length}
                  archiveType={
                    uploadMode === "upload"
                      ? uploadArchiveType
                      : (selectedArchive?.archiveType ?? "")
                  }
                  onSetTemplateName={setTemplateName}
                  onSetTemplateStatus={setTemplateStatus}
                  onSetChangeDescription={setChangeDescription}
                  onSave={saveTemplate}
                  onSaveAndTest={saveAndTest}
                  onExecuteOcr={executeOcr}
                />
              </div>
            )}
          </ScrollArea>
        </div>

        {/* 右侧预览区域 */}
        <div className="w-1/2 flex flex-col gap-3">
          {/* 上方：图片预览 */}
          <Card className="flex-1 overflow-hidden">
            <ImagePreview
              imageUrls={uploadedPreviewUrls}
              currentPage={previewPage}
              totalPages={previewTotalPages}
              zoom={zoom}
              rotation={rotation}
              showAnnotations={showAnnotations}
              annotations={
                result?.fields.map((f) => ({
                  id: f.name,
                  label: f.name,
                  confidence: f.confidence,
                  bbox: { x: 0, y: 0, width: 0, height: 0, page: 1 },
                })) ?? []
              }
              archiveFiles={archiveFiles}
              onPrevPage={() => setPreviewPage(previewPage - 1)}
              onNextPage={() => setPreviewPage(previewPage + 1)}
              onGoToPage={setPreviewPage}
              onZoom={setZoom}
              onRotate={() => setRotation((rotation + 90) % 360)}
              onToggleAnnotations={() => setShowAnnotations(!showAnnotations)}
              onAnnotationClick={(id) => setHighlightedAnnotationId(id)}
            />
          </Card>

          {/* 下方：完整结果查看器 */}
          <Card className="h-1/2 overflow-hidden">
            <ResultViewer
              processState={processState}
              progress={progress}
              currentStep={currentStep}
              estimatedTime={estimatedTime}
              result={result}
              highlightedAnnotationId={highlightedAnnotationId}
              satisfactionRating={store.satisfactionRating}
              satisfactionFeedback={store.satisfactionFeedback}
              onExecute={executeOcr}
              onSetSatisfactionRating={setSatisfactionRating}
              onSetSatisfactionFeedback={setSatisfactionFeedback}
              onSubmitFeedback={submitFeedback}
            />
          </Card>
        </div>
      </div>
    </div>
  )
}
