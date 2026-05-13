/**
 * 档案选择组件
 * 支持从已有档案选择或上传新档案
 *
 * @module systems/data_governance/template/components/ArchiveSelector
 */

import { ChevronLeft, ChevronRight, Search, Upload } from "lucide-react"
import { useCallback, useState } from "react"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import type { Archive, ArchiveBatch } from "../types"

/** 单文件大小限制：20MB */
const MAX_FILE_SIZE = 20 * 1024 * 1024
const MAX_UPLOAD_FILES = 10

export interface ArchiveSelectorProps {
  /** 档案批次列表 */
  archiveBatches: ArchiveBatch[]
  /** 档案列表 */
  archives: Archive[]
  /** 档案总数 */
  archiveTotal: number
  /** 当前页码 */
  archivePage: number
  /** 总页数 */
  archiveTotalPages: number
  /** 选中的档案ID */
  selectedArchiveId: string
  /** 选中的档案类型 */
  selectedArchiveType: string
  /** 选中的批次ID */
  selectedBatchId: string
  /** 搜索关键词 */
  archiveKeyword: string
  /** 上传模式 */
  uploadMode: "existing" | "upload"
  /** 上传的档案类别 */
  uploadArchiveType: string
  /** 档案类型列表（从 API 加载） */
  archiveTypes: string[]
  /** 上传的文件列表 */
  uploadedFiles: File[]
  /** 拖拽状态 */
  uploadDragOver: boolean
  /** 加载档案回调 */
  onLoadArchives: (page: number) => void
  /** 重置搜索回调 */
  onResetSearch: () => void
  /** 选择档案回调 */
  onSelectArchive: (id: string) => void
  /** 切换上传模式回调 */
  onSetUploadMode: (mode: "existing" | "upload") => void
  /** 设置批次回调 */
  onSetBatchId: (id: string) => void
  /** 设置档案类型回调 */
  onSetArchiveType: (type: string) => void
  /** 设置搜索关键词回调 */
  onSetKeyword: (keyword: string) => void
  /** 设置上传档案类型回调 */
  onSetUploadArchiveType: (type: string) => void
  /** 设置拖拽状态回调 */
  onSetDragOver: (over: boolean) => void
  /** 添加上传文件回调 */
  onAddFiles: (files: File[]) => void
  /** 移除上传文件回调 */
  onRemoveFile: (index: number) => void
  /** 搜索档案回调（支持关键词） */
  onSearch: () => void
}

/**
 * 档案选择组件
 */
export function ArchiveSelector({
  archiveBatches,
  archives,
  archiveTotal,
  archivePage,
  archiveTotalPages,
  selectedArchiveId,
  selectedArchiveType,
  selectedBatchId,
  archiveKeyword,
  uploadMode,
  uploadArchiveType,
  archiveTypes,
  uploadedFiles,
  uploadDragOver,
  onLoadArchives,
  onResetSearch,
  onSelectArchive,
  onSetUploadMode,
  onSetBatchId,
  onSetArchiveType,
  onSetKeyword,
  onSetUploadArchiveType,
  onSetDragOver,
  onAddFiles,
  onRemoveFile,
  onSearch,
}: ArchiveSelectorProps) {
  const [uploadFeedback, setUploadFeedback] = useState<string | null>(null)

  const validateFiles = useCallback((files: File[]) => {
    const accepted: File[] = []
    const rejectedMessages: string[] = []

    files.forEach((file) => {
      if (!["image/jpeg", "image/png", "application/pdf"].includes(file.type)) {
        rejectedMessages.push(`${file.name} 格式不支持`)
        return
      }

      if (file.size > MAX_FILE_SIZE) {
        rejectedMessages.push(`${file.name} 超过 20MB`)
        return
      }

      accepted.push(file)
    })

    if (accepted.length > MAX_UPLOAD_FILES) {
      rejectedMessages.push(`单次最多上传 ${MAX_UPLOAD_FILES} 个文件`)
    }

    setUploadFeedback(
      rejectedMessages.length > 0 ? rejectedMessages.join("；") : null,
    )

    return accepted.slice(0, MAX_UPLOAD_FILES)
  }, [])

  /** 处理文件拖拽 */
  const handleFileDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault()
      onSetDragOver(false)

      const files = validateFiles(Array.from(e.dataTransfer.files))
      if (files.length > 0) {
        onAddFiles(files)
      }
    },
    [onAddFiles, onSetDragOver, validateFiles],
  )

  /** 处理文件选择 */
  const handleFileSelect = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const files = validateFiles(Array.from(e.target.files || []))
      if (files.length > 0) {
        onAddFiles(files)
      }
      // 重置 input 以便重复选择同一文件
      e.target.value = ""
    },
    [onAddFiles, validateFiles],
  )

  return (
    <div className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl p-3 shadow-sm">
      {/* 标题 */}
      <div className="flex items-center gap-2 mb-3 border-b border-slate-50 dark:border-slate-700 pb-2">
        <span className="w-5 h-5 bg-primary text-primary-foreground rounded-full flex items-center justify-center text-[10px] font-black">
          1
        </span>
        <h3 className="text-sm font-bold text-slate-700 dark:text-slate-200">
          档案选择
        </h3>
      </div>

      {/* 模式切换 */}
      <div className="flex bg-slate-100 dark:bg-slate-700/50 p-0.5 rounded-lg mb-3 w-fit">
        <Button
          type="button"
          variant={uploadMode === "existing" ? "default" : "ghost"}
          size="sm"
          onClick={() => onSetUploadMode("existing")}
          className="text-xs font-bold rounded-md"
        >
          选择已有档案
        </Button>
        <Button
          type="button"
          variant={uploadMode === "upload" ? "default" : "ghost"}
          size="sm"
          onClick={() => onSetUploadMode("upload")}
          className="text-xs font-bold rounded-md"
          id="btn-upload-mode"
        >
          上传新档案
        </Button>
      </div>

      {/* 选择已有档案 */}
      {uploadMode === "existing" ? (
        <div className="space-y-3">
          {/* 搜索条件 */}
          <div className="grid grid-cols-2 gap-2">
            <div className="min-w-0">
              <Select
                value={selectedBatchId || "all"}
                onValueChange={(value) =>
                  onSetBatchId(value === "all" ? "" : value)
                }
              >
                <SelectTrigger
                  className={`h-9 w-full text-xs ${
                    !selectedBatchId
                      ? "border-red-300 dark:border-red-500/50"
                      : "border-input"
                  }`}
                >
                  <SelectValue placeholder="请选择档案批次" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">请选择档案批次</SelectItem>
                  {archiveBatches.map((b) => (
                    <SelectItem key={b.id} value={String(b.id)}>
                      {b.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="min-w-0">
              <Select
                value={selectedArchiveType || "all"}
                onValueChange={(value) =>
                  onSetArchiveType(value === "all" ? "" : value)
                }
              >
                <SelectTrigger
                  className={`h-9 w-full text-xs ${
                    !selectedArchiveType
                      ? "border-red-300 dark:border-red-500/50"
                      : "border-input"
                  }`}
                >
                  <SelectValue placeholder="请选择档案类型" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">请选择档案类型</SelectItem>
                  {archiveTypes.map((t) => (
                    <SelectItem key={t} value={t}>
                      {t}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>

          {/* 业务号搜索 */}
          <div className="flex items-center gap-2">
            <div className="relative min-w-0 flex-1">
              <Search className="absolute left-2.5 top-2 h-3.5 w-3.5 text-slate-400" />
              <Input
                placeholder="业务号"
                value={archiveKeyword}
                onChange={(e) => onSetKeyword(e.target.value)}
                className="h-9 w-full pl-8 text-xs"
              />
            </div>
            <Button
              variant="outline"
              size="sm"
              onClick={onResetSearch}
              className="h-9 shrink-0 px-3 text-xs"
            >
              重置
            </Button>
            <Button
              size="sm"
              onClick={onSearch}
              className="h-9 shrink-0 px-3 text-xs bg-primary hover:bg-primary/90"
            >
              查询
            </Button>
          </div>

          {/* 档案列表 */}
          <div className="border border-slate-100 dark:border-slate-700 rounded-lg overflow-hidden">
            <Table>
              <TableHeader>
                <TableRow className="bg-slate-50 dark:bg-slate-700/50">
                  <TableHead className="w-8 p-2" />
                  <TableHead className="p-2 text-xs font-bold">
                    业务号
                  </TableHead>
                  <TableHead className="p-2 text-xs font-bold">
                    档案类型
                  </TableHead>
                  <TableHead className="p-2 text-right text-xs font-bold">
                    页数
                  </TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {archives.map((archive) => (
                  <TableRow
                    key={archive.id}
                    onClick={() => onSelectArchive(archive.id)}
                    className={`cursor-pointer ${
                      selectedArchiveId === archive.id
                        ? "bg-blue-50 dark:bg-blue-900/20"
                        : "hover:bg-slate-50 dark:hover:bg-slate-700/50"
                    }`}
                  >
                    <TableCell className="p-2 w-8">
                      <RadioGroup
                        value={selectedArchiveId}
                        onValueChange={onSelectArchive}
                      >
                        <RadioGroupItem
                          value={archive.id}
                          id={`archive-${archive.id}`}
                        />
                      </RadioGroup>
                    </TableCell>
                    <TableCell className="p-2 text-xs font-medium tracking-tight text-slate-800 dark:text-slate-100">
                      {archive.businessId}
                    </TableCell>
                    <TableCell className="p-2 text-xs text-slate-500 dark:text-slate-300">
                      <div className="space-y-1">
                        <div>{archive.archiveTypeName || archive.archiveType}</div>
                        <Badge variant="outline" className="text-[10px]">
                          {archive.pages > 0 ? "可预览" : "待处理"}
                        </Badge>
                      </div>
                    </TableCell>
                    <TableCell className="p-2 text-right text-xs text-slate-400 dark:text-slate-400">
                      {archive.pages}页
                    </TableCell>
                  </TableRow>
                ))}
                {archives.length === 0 ? (
                  <TableRow>
                    <TableCell
                      colSpan={4}
                      className="p-6 text-center text-xs text-slate-500"
                    >
                      当前筛选条件下没有档案，请调整批次、档案类型或业务号关键词。
                    </TableCell>
                  </TableRow>
                ) : null}
              </TableBody>
            </Table>
          </div>

          {/* 分页 */}
          <div className="flex items-center justify-between text-xs">
            <span className="text-slate-500 dark:text-slate-300">
              共 {archiveTotal} 条
            </span>
            <div className="flex items-center gap-2">
              <Button
                variant="ghost"
                size="icon"
                disabled={archivePage <= 1}
                onClick={() => onLoadArchives(archivePage - 1)}
                className="h-7 w-7"
              >
                <ChevronLeft className="h-4 w-4" />
              </Button>
              <span className="font-bold">
                第 {archivePage} / {archiveTotalPages} 页
              </span>
              <Button
                variant="ghost"
                size="icon"
                disabled={archivePage >= archiveTotalPages}
                onClick={() => onLoadArchives(archivePage + 1)}
                className="h-7 w-7"
              >
                <ChevronRight className="h-4 w-4" />
              </Button>
            </div>
          </div>
        </div>
      ) : (
        /* 上传新档案 */
        <div className="space-y-4">
          {/* 档案类别选择 */}
          <div className="flex items-center gap-2">
            <Label className="text-xs font-bold text-slate-700 dark:text-slate-200 shrink-0">
              档案类别 <span className="text-red-500">*</span>
            </Label>
            <Select
              value={uploadArchiveType}
              onValueChange={onSetUploadArchiveType}
            >
              <SelectTrigger
                id="select-upload-archive-type"
                className={`flex-1 text-xs ${
                  !uploadArchiveType
                    ? "border-red-300 dark:border-red-500/50"
                    : ""
                }`}
              >
                <SelectValue placeholder="-- 请选择档案类别 --" />
              </SelectTrigger>
                <SelectContent position="item-aligned">
                  {archiveTypes.map((t) => (
                    <SelectItem key={t} value={t}>
                      {t}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          {/* 拖拽上传区域 */}
          <button
            type="button"
            className={`border-2 border-dashed rounded-xl py-8 text-center transition-all w-full max-w-2xl mx-auto ${
              uploadArchiveType
                ? uploadDragOver
                  ? "border-blue-400 bg-blue-50/30 dark:bg-blue-900/20 cursor-pointer"
                  : "border-slate-200 dark:border-slate-600 hover:border-blue-400 cursor-pointer bg-slate-50/50 dark:bg-slate-800/50"
                : "border-slate-100 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 opacity-50 cursor-not-allowed"
            }`}
            onClick={() =>
              uploadArchiveType &&
              document.getElementById("file-upload-input")?.click()
            }
            onDragOver={(e) => {
              e.preventDefault()
              if (uploadArchiveType) onSetDragOver(true)
            }}
            onDragLeave={() => onSetDragOver(false)}
            onDrop={uploadArchiveType ? handleFileDrop : undefined}
          >
            <input
              id="file-upload-input"
              type="file"
              accept="image/jpeg,image/png,application/pdf"
              multiple
              className="hidden"
              onChange={handleFileSelect}
            />
            <Upload className="mx-auto h-8 w-8 text-slate-400 dark:text-slate-500 mb-2" />
            <p className="text-xs text-slate-600 dark:text-slate-300">
              点击或拖拽文件到此处上传
            </p>
            <p className="text-[10px] text-slate-400 dark:text-slate-500 mt-1">
              支持 JPG、PNG、PDF 格式，单文件最大 20MB，单次最多 10 个文件
            </p>
          </button>

          {uploadFeedback ? (
            <div className="rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-xs text-amber-700 dark:border-amber-800 dark:bg-amber-950/20 dark:text-amber-300">
              {uploadFeedback}
            </div>
          ) : null}

          {/* 已上传文件列表 */}
          {uploadedFiles.length > 0 && (
            <div className="space-y-2">
              <p className="text-xs font-bold text-slate-700 dark:text-slate-200">
                已选文件：
              </p>
              <div className="space-y-1">
                {uploadedFiles.map((file, index) => (
                  <div
                    key={index}
                    className="flex items-center justify-between p-2 bg-slate-50 dark:bg-slate-700/50 rounded text-xs"
                  >
                    <span className="truncate max-w-[200px]">{file.name}</span>
                    <span className="text-slate-400">
                      {(file.size / 1024 / 1024).toFixed(2)}MB
                    </span>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => onRemoveFile(index)}
                      className="text-red-500 hover:text-red-600 h-6 px-2"
                    >
                      删除
                    </Button>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
