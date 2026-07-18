/**
 * OCR 模板验证主页面
 * 整合所有子组件，实现完整的模板验证流程
 *
 * @module systems/data_governance/template/pages/TemplateValidationPage
 */

import { useNavigate, useParams } from "@tanstack/react-router"
import { useCallback, useEffect, useRef, useState } from "react"
import { Card } from "@/components/ui/card"
import { ScrollArea } from "@/components/ui/scroll-area"
import { usePageTitle } from "@/routes/_layout"
import {
  useArchiveSearch,
  useFieldMapping,
  useModelConfig,
  useOCRRecognition,
  usePromptTemplates,
  useSystemData,
  useTemplate,
  useTemplateStore,
} from ".."
import { archiveApi, ocrApi } from "../api"
import { ArchiveSelector } from "../components/ArchiveSelector"
import { FieldConfiguration } from "../components/FieldConfiguration"
import { ImagePreview } from "../components/ImagePreview"
import { ModelSettings } from "../components/ModelSettings"
import { ResultViewer } from "../components/ResultViewer"
import { TemplateSaver } from "../components/TemplateSaver"
import { ValidationStepBar } from "../components/ValidationStepBar"
import { ValidationWorkbenchHeader } from "../components/ValidationWorkbenchHeader"
import { generateUserPrompt } from "../utils/promptGenerator"
import {
  buildNextTemplateName,
  shouldAutoGenerateTemplateName,
} from "../utils/templateName"

export function TemplateValidationPage() {
  const navigate = useNavigate()
  const params = useParams({ strict: false })
  const templateId = params.id
  const { setTitle } = usePageTitle()

  // 追踪是否首次渲染，用于 userPrompt 初始化
  const isFirstRender = useRef(true)

  const store = useTemplateStore()
  const {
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
    uploadedArchiveId,
    setSelectedArchiveId,
    setUploadMode,
    setSelectedBatchId,
    setSelectedArchiveType,
    setArchiveKeyword,
    setUploadDragOver,
    setUploadArchiveType,
    addUploadedFiles,
    removeUploadedFile,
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
    templateName,
    templateStatus,
    changeDescription,
    currentTemplateId,
    setTemplateName,
    setTemplateStatus,
    setChangeDescription,
    expandedModules,
    validationError,
    clearValidationError,
    result,
    archiveTypeCodeToName,
  } = store

  const { loadArchives, searchArchives } = useArchiveSearch()
  // 用 ref 保持 searchArchives 最新引用，避免其变化触发 loadTemplate effect 重入
  const searchArchivesRef = useRef(searchArchives)
  searchArchivesRef.current = searchArchives
  const { businessFields, archiveTypes, ocrModels } = useSystemData()
  const { promptTemplates, loadPromptTemplates } = usePromptTemplates()
  const {
    selectedFieldIds,
    fieldMappings,
    expandedFieldIds,
    toggleField,
    handleAddMapping,
    handleRemoveMapping,
    handleMoveMapping,
    handleReorderMapping,
    handleUpdateMapping,
    handleToggleExpand,
    selectedFields,
  } = useFieldMapping()
  const {
    ocrModel,
    workflowId,
    systemPrompt,
    userPrompt,
    setOcrModel,
    setWorkflowId,
    setSystemPrompt,
    setUserPrompt,
    regenerateUserPrompt,
    promptHistory,
    loadPromptHistory,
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
    loadLatestValidation,
  } = useOCRRecognition()
  const {
    saveTemplate,
    saveAndTest,
    loadTemplate,
    startAutoSave,
    stopAutoSave,
    draftStatus,
  } = useTemplate()

  const selectedArchive =
    archives.find((archive) => archive.id === selectedArchiveId) ?? null
  const hasLocalImagePreview = uploadedFiles.some((file) =>
    file.type.startsWith("image/"),
  )
  const [localPreviewUrls, setLocalPreviewUrls] = useState<string[]>([])
  const effectivePreviewUrls =
    uploadMode === "upload" && uploadedPreviewUrls.length === 0
      ? localPreviewUrls
      : uploadedPreviewUrls
  const isPreparingUploadPreview =
    uploadMode === "upload" &&
    uploadedFiles.length > 0 &&
    effectivePreviewUrls.length === 0
  const previewTotalPages =
    uploadMode === "upload"
      ? Math.max(
          1,
          effectivePreviewUrls.length ||
            (hasLocalImagePreview ? uploadedFiles.length : 0),
        )
      : (selectedArchive?.pages ?? 1)
  const archiveTypeLabel =
    uploadMode === "upload"
      ? uploadArchiveType
      : (
          selectedArchiveType ||
          selectedArchive?.archiveTypeName ||
          (selectedArchive?.archiveType
            ? archiveTypeCodeToName[selectedArchive.archiveType] ??
              selectedArchive.archiveType
            : "")
        )

  useEffect(() => {
    setTitle("OCR工作台")
    // 加载提示词历史和模板库
    loadPromptHistory()
    loadPromptTemplates()
    return () => setTitle("")
  }, [setTitle, loadPromptHistory, loadPromptTemplates])

  useEffect(() => {
    const loadBatches = async () => {
      const { setLoadingBatches, setArchiveBatches } =
        useTemplateStore.getState()
      setLoadingBatches(true)
      try {
        const response = await archiveApi.listBatches({
          page_size: 100,
        })
        const batchItems =
          (response as { items?: Array<{ id: number; batch_name: string }> })
            .items ??
          ((response as {
            data?: { items?: Array<{ id: number; batch_name: string }> }
          }).data?.items ?? [])
        setArchiveBatches(
          batchItems.map((batch: { id: number; batch_name: string }) => ({
            id: String(batch.id),
            name: batch.batch_name,
          })),
        )
      } catch (error) {
        console.error("加载批次失败:", error)
      } finally {
        setLoadingBatches(false)
      }
    }

    loadBatches()
  }, [])

  // 仅在 mount 时填充一次初始提示词（空白模板场景）
  // 后续提示词调整必须通过"重新生成"显式操作，不会被字段变化覆盖
  useEffect(() => {
    if (!isFirstRender.current) return
    isFirstRender.current = false

    if (!userPrompt.trim() && !templateId) {
      const initialFields = businessFields.filter((field) =>
        selectedFieldIds.includes(field.id),
      )
      if (initialFields.length > 0) {
        setUserPrompt(generateUserPrompt(initialFields))
      }
    }
  }, [businessFields, selectedFieldIds, setUserPrompt, templateId, userPrompt])

  useEffect(() => {
    if (currentTemplateId) return

    if (archiveTypeLabel) {
      const { currentTemplateId: latestTemplateId, templateName: currentName } =
        useTemplateStore.getState()
      if (!shouldAutoGenerateTemplateName(currentName, latestTemplateId)) return

      const loadNextTemplateName = async () => {
        try {
          const { archiveTypeNameToCode } = useTemplateStore.getState()
          const archiveTypeCode =
            archiveTypeNameToCode[archiveTypeLabel] ?? archiveTypeLabel
          const resp = await ocrApi.listTemplates({
            page: 1,
            page_size: 200,
            archive_type: archiveTypeCode,
          })

          const nextName = buildNextTemplateName(
            archiveTypeLabel,
            resp.data.map((t: { name?: string }) => t.name ?? ""),
          )
          const {
            currentTemplateId: newestTemplateId,
            templateName: newestName,
          } = useTemplateStore.getState()
          if (!shouldAutoGenerateTemplateName(newestName, newestTemplateId)) {
            return
          }
          setTemplateName(nextName)
        } catch (error) {
          console.error("加载模板名称序号失败:", error)
          const {
            currentTemplateId: newestTemplateId,
            templateName: newestName,
          } = useTemplateStore.getState()
          if (!shouldAutoGenerateTemplateName(newestName, newestTemplateId)) {
            return
          }
          setTemplateName(`${archiveTypeLabel} OCR 模板 v1.0-001`)
        }
      }

      void loadNextTemplateName()
    }
  }, [archiveTypeLabel, currentTemplateId, setTemplateName])

  useEffect(() => {
    if (templateId) {
      // 加载模板后，自动触发档案查询和最新验证结果
      loadTemplate(templateId, () => {
        // 检查 store 中的实际状态
        const { uploadMode: storeUploadMode } = useTemplateStore.getState()
        if (storeUploadMode === "existing") {
          searchArchivesRef.current()
        }
      })
      // 加载该模板的最新验证结果（用于展示历史识别结果）
      loadLatestValidation(templateId)
      return
    }
    // searchArchives 通过 ref 调用，不加入依赖，避免 archiveType 变化时重入
    // biome-ignore lint/correctness/useExhaustiveDependencies: searchArchives via ref
  }, [templateId, loadTemplate, loadLatestValidation])

  useEffect(() => {
    if (!Object.keys(archiveTypeCodeToName).length) return

    const normalizedSelectedArchiveType =
      archiveTypeCodeToName[selectedArchiveType] ?? selectedArchiveType
    if (normalizedSelectedArchiveType !== selectedArchiveType) {
      setSelectedArchiveType(normalizedSelectedArchiveType)
    }

    const normalizedUploadArchiveType =
      archiveTypeCodeToName[uploadArchiveType] ?? uploadArchiveType
    if (normalizedUploadArchiveType !== uploadArchiveType) {
      setUploadArchiveType(normalizedUploadArchiveType)
    }
  }, [
    archiveTypeCodeToName,
    selectedArchiveType,
    setSelectedArchiveType,
    setUploadArchiveType,
    uploadArchiveType,
  ])

  useEffect(() => {
    if (templateId) return

    // 新建模板时仅在进入页面时初始化一次。
    // 不能依赖会随筛选条件变化而重建的回调，否则会在选择批次/类型后被意外 reset。
    useTemplateStore.getState().resetAll()
    localStorage.removeItem("template_draft")
  }, [templateId])

  useEffect(() => {
    startAutoSave()
    return () => stopAutoSave()
  }, [startAutoSave, stopAutoSave])

  useEffect(() => {
    const timer = setTimeout(() => {
      resumeValidation()
    }, 500)
    return () => clearTimeout(timer)
  }, [resumeValidation])

  useEffect(() => {
    if (!validationError) return

    const sectionEl = document.getElementById(
      `section-${validationError.section}`,
    )
    if (sectionEl) {
      sectionEl.scrollIntoView({ behavior: "smooth", block: "start" })
    }

    if (validationError.targetSelector) {
      const selector = validationError.targetSelector
      const target = document.querySelector<HTMLElement>(selector)

      if (target) {
        if (target.tagName === "BUTTON") {
          target.click()
          setTimeout(() => {
            document.querySelector<HTMLElement>(selector)?.focus()
          }, 100)
        } else {
          target.focus()
        }
      } else if (sectionEl) {
        sectionEl
          .querySelector<HTMLElement>(
            "input, select, textarea, button:not(:disabled)",
          )
          ?.focus()
      }
    } else if (sectionEl) {
      sectionEl
        .querySelector<HTMLElement>(
          "input, select, textarea, button:not(:disabled)",
        )
        ?.focus()
    }

    clearValidationError()
  }, [clearValidationError, validationError])

  const loadArchivePreview = useCallback(
    async (archiveId: string) => {
      try {
        const files = await archiveApi.getArchiveFiles(Number(archiveId))
        setArchiveFiles(files.items)

        // 检查是否需要预处理（存在未处理的文件）
        const needsPreprocess = files.items.some(
          (f) => !f.is_preprocessed && f.file_path,
        )
        if (needsPreprocess) {
          console.log("[OCR] 档案包含未预处理的文件，触发预处理...")
          await archiveApi.preprocessArchive(
            Number(archiveId),
            "pdf_to_image",
            150,
          )
          // 重新获取文件列表（预处理后会生成多页图片）
          const processedFiles = await archiveApi.getArchiveFiles(
            Number(archiveId),
          )
          setArchiveFiles(processedFiles.items)
          const previewUrls = processedFiles.items.map(
            (file: (typeof processedFiles.items)[number]) =>
              file.file_path
                ? `/api/v1/dg/archive/files/${file.id}/preview`
                : "",
          )
          setUploadedPreviewUrls(previewUrls.filter(Boolean))
        } else {
          const previewUrls = files.items.map(
            (file: (typeof files.items)[number]) =>
              file.file_path
                ? `/api/v1/dg/archive/files/${file.id}/preview`
                : "",
          )
          setUploadedPreviewUrls(previewUrls.filter(Boolean))
        }
      } catch (error) {
        console.error("加载档案文件失败:", error)
        setArchiveFiles([])
        setUploadedPreviewUrls([])
      }
    },
    [setArchiveFiles, setUploadedPreviewUrls],
  )

  useEffect(() => {
    if (selectedArchiveId && uploadMode === "existing") {
      loadArchivePreview(selectedArchiveId)
    }
  }, [loadArchivePreview, selectedArchiveId, uploadMode])

  useEffect(() => {
    const urls = uploadedFiles
      .filter((file) => file.type.startsWith("image/"))
      .map((file) => URL.createObjectURL(file))
    setLocalPreviewUrls(urls)
    return () => {
      urls.forEach((url) => {
        URL.revokeObjectURL(url)
      })
    }
  }, [uploadedFiles])

  // 上传模式下，文件添加后自动触发实际上传和预处理
  const isUploadingRef = useRef(false)
  useEffect(() => {
    if (
      uploadMode === "upload" &&
      uploadedFiles.length > 0 &&
      !uploadedArchiveId &&
      !isUploadingRef.current &&
      processState === "idle"
    ) {
      const doUpload = async () => {
        if (!uploadArchiveType) {
          console.log("[OCR] 上传模式需要先选择档案类型")
          return
        }
        isUploadingRef.current = true
        try {
          const { archiveTypeNameToCode } = useTemplateStore.getState()
          const archiveTypeCode =
            archiveTypeNameToCode[uploadArchiveType] ?? uploadArchiveType
          const { selectedDivisionId } = useTemplateStore.getState()

          const result = await archiveApi.createArchiveWithFiles({
            business_id: `TMP_${Date.now()}`,
            business_type: "临时档案",
            division_id: selectedDivisionId ?? undefined,
            archive_type: archiveTypeCode,
            datasource: "1100",
            files: uploadedFiles,
          })

          useTemplateStore.getState().setUploadedArchiveId(result.archiveId)
          useTemplateStore.getState().setUploadedPreviewUrls(result.previewUrls)
          useTemplateStore.getState().setArchiveFiles(
            result.files.map((f) => ({
              id: f.id,
              file_path: f.file_path,
              file_name: f.file_name,
              page_number: f.page_number,
            })),
          )
        } catch (error) {
          console.error("[OCR] 上传文件失败:", error)
        } finally {
          isUploadingRef.current = false
        }
      }
      doUpload()
    }
  }, [
    uploadMode,
    uploadedFiles,
    uploadedArchiveId,
    uploadArchiveType,
    processState,
  ])

  const addFiles = (files: File[]) => addUploadedFiles(files)
  const removeFile = (index: number) => removeUploadedFile(index)
  const handleSearch = () => searchArchives()
  const previewAnnotations =
    result?.fields
      .filter((field) => field.bbox)
      .map((field) => ({
        id: field.name,
        label: field.name,
        confidence: field.confidence,
        bbox: field.bbox!,
      })) ?? []

  const handleSelectResultField = (fieldName: string, page?: number) => {
    setHighlightedAnnotationId(fieldName)
    if (page && page !== previewPage) {
      setPreviewPage(page)
    }
  }

  // 计算当前工作流步骤（1-5）
  const validationStep = (() => {
    if (processState === "success") return 5
    if (processState === "loading") return 4
    if (selectedFieldIds.length > 0) return 3
    if (selectedArchiveId || uploadedFiles.length > 0) return 2
    return 1
  })()
  const hasResultViewer =
    (result?.fields && result.fields.length > 0) || processState === "loading"

  return (
    <div className="flex h-full flex-col bg-slate-50 dark:bg-slate-900">
      <ValidationWorkbenchHeader
        templateName={templateName}
        archiveType={archiveTypeLabel}
        draftStatus={draftStatus}
        processState={processState}
        onBack={() => navigate({ to: "/data-governance/template" })}
        onExecute={() => void executeOcr()}
        onSave={() => void saveTemplate()}
        onSaveAndTest={() => void saveAndTest(executeOcr)}
      />

      <ValidationStepBar currentStep={validationStep} />

      {validationError ? (
        <div className="mx-4 mt-3 flex items-center justify-between rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600 dark:border-red-800 dark:bg-red-900/20 dark:text-red-400">
          <span>{validationError.message}</span>
        </div>
      ) : null}

      <div className="flex min-h-0 min-w-0 flex-1 flex-col gap-1.5 overflow-x-hidden overflow-y-hidden p-2 min-[1200px]:grid min-[1200px]:grid-cols-[minmax(0,1.12fr)_minmax(0,1fr)] min-[1200px]:items-stretch min-[1200px]:gap-2.5 min-[1200px]:p-3">
        <div className="order-2 min-h-0 min-w-0 w-full overflow-y-auto pr-1 scrollbar-thin scrollbar-thumb-slate-200 min-[1200px]:order-1">
          <ScrollArea className="h-full">
            <div className="space-y-2">
              {expandedModules.has("archive") ? (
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
              ) : null}

              {expandedModules.has("field") ? (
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
                    onReorderMapping={handleReorderMapping}
                    onUpdateMapping={handleUpdateMapping}
                    onToggleExpand={handleToggleExpand}
                  />
                </div>
              ) : null}

              {expandedModules.has("model") ? (
                <div id="section-model">
                  <ModelSettings
                    ocrModel={ocrModel}
                    systemPrompt={systemPrompt}
                    userPrompt={userPrompt}
                    workflowId={workflowId}
                    ocrModels={ocrModels}
                    archiveTypes={archiveTypes.map((t) => ({
                      type_code: t,
                      type_name: t,
                    }))}
                    currentArchiveType={archiveTypeLabel}
                    promptHistory={promptHistory}
                    promptTemplates={promptTemplates}
                    onSetOcrModel={setOcrModel}
                    onSetWorkflowId={setWorkflowId}
                    onSetSystemPrompt={setSystemPrompt}
                    onSetUserPrompt={setUserPrompt}
                    onRegenerateUserPrompt={regenerateUserPrompt}
                  />
                </div>
              ) : null}

            </div>
          </ScrollArea>
        </div>

        <div className="order-1 flex h-full min-h-0 min-w-0 w-full flex-col gap-2 overflow-hidden min-[1200px]:order-2 min-[1200px]:gap-2.5">
          {/* ResultViewer - 有结果数据或处理中时显示，带过渡动画 */}
          {hasResultViewer ? (
            <div className="shrink-0 overflow-hidden transition-all duration-300 ease-in-out">
              <Card className="!bg-white dark:!bg-slate-800 !border-slate-200 dark:!border-slate-700">
                <ResultViewer
                  processState={processState}
                  progress={progress}
                  currentStep={currentStep}
                  estimatedTime={estimatedTime}
                  result={result}
                  highlightedAnnotationId={highlightedAnnotationId}
                  onSelectField={handleSelectResultField}
                  satisfactionRating={store.satisfactionRating}
                  satisfactionFeedback={store.satisfactionFeedback}
                  onSetSatisfactionRating={setSatisfactionRating}
                  onSetSatisfactionFeedback={setSatisfactionFeedback}
                  onSubmitFeedback={submitFeedback}
                />
              </Card>
            </div>
          ) : null}

          {/* ImagePreview - 始终显示 */}
          <Card className="flex min-h-0 flex-1 overflow-hidden !bg-white dark:!bg-slate-800 !border-slate-200 dark:!border-slate-700">
            <ImagePreview
              imageUrls={effectivePreviewUrls}
              currentPage={previewPage}
              totalPages={previewTotalPages}
              zoom={zoom}
              rotation={rotation}
              showAnnotations={showAnnotations}
              annotations={previewAnnotations}
              archiveFiles={archiveFiles}
              onPrevPage={() => setPreviewPage(previewPage - 1)}
              onNextPage={() => setPreviewPage(previewPage + 1)}
              onGoToPage={setPreviewPage}
              onZoom={setZoom}
              onRotate={() => setRotation((rotation + 90) % 360)}
              onToggleAnnotations={() => setShowAnnotations(!showAnnotations)}
              onAnnotationClick={(id) => handleSelectResultField(id)}
              highlightedAnnotationId={highlightedAnnotationId}
              isPreparingPreview={isPreparingUploadPreview}
            />
          </Card>

          <div id="section-save" className="shrink-0">
            <TemplateSaver
              templateName={templateName}
              templateStatus={templateStatus}
              changeDescription={changeDescription}
              fieldCount={selectedFields.length}
              archiveType={archiveTypeLabel}
              onSetTemplateName={setTemplateName}
              onSetTemplateStatus={setTemplateStatus}
              onSetChangeDescription={setChangeDescription}
            />
          </div>
        </div>
      </div>
    </div>
  )
}
