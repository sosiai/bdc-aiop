/**
 * 图片预览组件
 * 显示档案原图，支持缩放、旋转、标注、Lightbox 弹屏、页码缩略图导航
 *
 * @module systems/data_governance/template/components/ImagePreview
 */

import {
  ChevronFirst,
  ChevronLast,
  ChevronLeft,
  ChevronRight,
  Download,
  Eye,
  EyeOff,
  Loader2,
  Maximize2,
  RotateCw,
  X,
  ZoomIn,
  ZoomOut,
} from "lucide-react"
import { useCallback, useEffect, useMemo, useRef, useState } from "react"

import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogTitle,
} from "@/components/ui/dialog"
import { Toggle } from "@/components/ui/toggle"
import { cn } from "@/lib/utils"
import type { AbsoluteBBox, BBox } from "../utils/bbox"
import { isValidBBox } from "../utils/bbox"

export interface ImagePreviewProps {
  /** 图片 URL 列表 */
  imageUrls?: string[]
  /** 当前页码 */
  currentPage: number
  /** 总页数 */
  totalPages: number
  /** 缩放比例 */
  zoom: number
  /** 旋转角度 */
  rotation: number
  /** 是否显示标注 */
  showAnnotations: boolean
  /** 标注框列表 */
  annotations?: Array<{
    id: string
    label: string
    confidence: number
    bbox: BBox | AbsoluteBBox
  }>
  /** 档案文件列表（用于下载和缩略图） */
  archiveFiles?: Array<{
    id: number
    file_name: string
    file_path?: string
    page_number: number
  }>
  /** 上一页回调 */
  onPrevPage: () => void
  /** 下一页回调 */
  onNextPage: () => void
  /** 跳转到指定页回调 */
  onGoToPage: (page: number) => void
  /** 缩放回调 */
  onZoom: (zoom: number) => void
  /** 旋转回调 */
  onRotate: () => void
  /** 切换标注显示回调 */
  onToggleAnnotations: () => void
  /** 点击标注框回调 */
  onAnnotationClick?: (id: string, label: string) => void
  /** 当前高亮的标注ID（用于滚动到该标注） */
  highlightedAnnotationId?: string | null
  /** 预览是否仍在生成中 */
  isPreparingPreview?: boolean
}

/** 缩放选项：25% - 200% */
const ZOOM_LEVELS = [0.25, 0.5, 0.75, 1, 1.25, 1.5, 2]
/** 每页缩略图最大显示数量 */
const MAX_THUMBNAIL_PAGES = 20

/**
 * 图片预览组件
 * 支持：缩放、旋转、标注显示、Lightbox 弹屏、页码缩略图导航
 */
export function ImagePreview({
  imageUrls,
  currentPage,
  totalPages,
  zoom,
  rotation,
  showAnnotations,
  annotations = [],
  archiveFiles: _archiveFiles = [],
  onPrevPage,
  onNextPage,
  onGoToPage,
  onZoom,
  onRotate,
  onToggleAnnotations,
  onAnnotationClick,
  highlightedAnnotationId,
  isPreparingPreview = false,
}: ImagePreviewProps) {
  /** 图片滚动容器 ref */
  const scrollContainerRef = useRef<HTMLDivElement>(null)
  const previewViewportRef = useRef<HTMLDivElement>(null)

  /** 当前图片 URL */
  const imageUrl = imageUrls?.[currentPage - 1]

  /** Lightbox 弹窗状态 */
  const [lightboxOpen, setLightboxOpen] = useState(false)
  /** Lightbox 内的缩放（独立于主视图） */
  const [lightboxZoom, setLightboxZoom] = useState(1)
  /** Lightbox 内的旋转（独立于主视图） */
  const [lightboxRotation, setLightboxRotation] = useState(0)

  /** 图片实际尺寸 */
  const [imageDimensions, setImageDimensions] = useState<{
    width: number
    height: number
  }>({
    width: 800,
    height: 600,
  })
  const [viewportSize, setViewportSize] = useState({
    width: 0,
    height: 0,
  })

  /** 打开 Lightbox */
  const openLightbox = useCallback(() => {
    if (imageUrl) {
      setLightboxOpen(true)
      setLightboxZoom(1)
      setLightboxRotation(0)
    }
  }, [imageUrl])

  /** 关闭 Lightbox */
  const closeLightbox = useCallback(() => {
    setLightboxOpen(false)
  }, [])

  /** Lightbox 放大 */
  const handleLightboxZoomIn = () => {
    const currentIndex = ZOOM_LEVELS.findIndex((z) => z >= lightboxZoom)
    const nextIndex = Math.min(currentIndex + 1, ZOOM_LEVELS.length - 1)
    setLightboxZoom(ZOOM_LEVELS[nextIndex])
  }

  /** Lightbox 缩小 */
  const handleLightboxZoomOut = () => {
    const currentIndex = ZOOM_LEVELS.findIndex((z) => z >= lightboxZoom)
    const prevIndex = Math.max(currentIndex - 1, 0)
    setLightboxZoom(ZOOM_LEVELS[prevIndex])
  }

  /** Lightbox 旋转 */
  const handleLightboxRotate = () => {
    setLightboxRotation((r) => (r + 90) % 360)
  }

  /** Lightbox 上一页 */
  const handleLightboxPrev = useCallback(() => {
    if (currentPage > 1) {
      onGoToPage(currentPage - 1)
    }
  }, [currentPage, onGoToPage])

  /** Lightbox 下一页 */
  const handleLightboxNext = useCallback(() => {
    if (currentPage < totalPages) {
      onGoToPage(currentPage + 1)
    }
  }, [currentPage, onGoToPage, totalPages])

  /** 下载当前页 */
  const handleDownload = () => {
    if (!imageUrl) return
    const currentFile = _archiveFiles?.[currentPage - 1]
    const ext = currentFile?.file_path?.split(".").pop()
      ?? currentFile?.file_name?.split(".").pop()
      ?? "png"
    const a = document.createElement("a")
    a.href = imageUrl
    a.download = `page-${currentPage}.${ext}`
    a.target = "_blank"
    a.rel = "noopener noreferrer"
    a.click()
  }

  /** ESC 关闭 Lightbox */
  useEffect(() => {
    if (!lightboxOpen) return
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") closeLightbox()
      if (e.key === "ArrowLeft") handleLightboxPrev()
      if (e.key === "ArrowRight") handleLightboxNext()
    }
    window.addEventListener("keydown", handleKeyDown)
    return () => window.removeEventListener("keydown", handleKeyDown)
  }, [lightboxOpen, closeLightbox, handleLightboxNext, handleLightboxPrev])

  /** 高亮标注时滚动到可视区域 */
  useEffect(() => {
    if (!highlightedAnnotationId || !scrollContainerRef.current) return

    const annotationEl = scrollContainerRef.current.querySelector(
      `[data-annotation-id="${highlightedAnnotationId}"]`,
    ) as HTMLButtonElement | null

    if (annotationEl) {
      annotationEl.scrollIntoView({
        behavior: "smooth",
        block: "center",
        inline: "center",
      })
    }
  }, [highlightedAnnotationId])

  /** 追踪预览区域尺寸，用于自动适配整页显示 */
  useEffect(() => {
    const viewport = previewViewportRef.current
    if (!viewport) return

    const updateViewportSize = () => {
      setViewportSize({
        width: viewport.clientWidth,
        height: viewport.clientHeight,
      })
    }

    updateViewportSize()

    const observer = new ResizeObserver(updateViewportSize)
    observer.observe(viewport)

    return () => observer.disconnect()
  }, [])

  /** 处理图片加载获取实际尺寸 */
  const handleImageLoad = (e: React.SyntheticEvent<HTMLImageElement>) => {
    const img = e.currentTarget
    if (img.naturalWidth && img.naturalHeight) {
      setImageDimensions({
        width: img.naturalWidth,
        height: img.naturalHeight,
      })
    }
  }

  /** 放大 */
  const handleZoomIn = () => {
    const currentIndex = ZOOM_LEVELS.findIndex((z) => z >= zoom)
    const nextIndex = Math.min(currentIndex + 1, ZOOM_LEVELS.length - 1)
    onZoom(ZOOM_LEVELS[nextIndex])
  }

  /** 缩小 */
  const handleZoomOut = () => {
    const currentIndex = ZOOM_LEVELS.findIndex((z) => z >= zoom)
    const prevIndex = Math.max(currentIndex - 1, 0)
    onZoom(ZOOM_LEVELS[prevIndex])
  }

  /** 将相对坐标转换为绝对坐标 */
  const toAbsolute = (bbox: BBox | AbsoluteBBox): AbsoluteBBox =>
    isValidBBox(bbox)
      ? {
          x: bbox.x * imageDimensions.width,
          y: bbox.y * imageDimensions.height,
          width: bbox.width * imageDimensions.width,
          height: bbox.height * imageDimensions.height,
          page: bbox.page,
        }
      : {
          x: bbox.x,
          y: bbox.y,
          width: bbox.width,
          height: bbox.height,
          page: bbox.page,
        }

  /** 计算缩略图列表（最多 MAX_THUMBNAIL_PAGES 页） */
  const thumbnailPages =
    totalPages <= MAX_THUMBNAIL_PAGES
      ? Array.from({ length: totalPages }, (_, i) => i + 1)
      : [
          ...Array.from({ length: 10 }, (_, i) => i + 1),
          -1,
          ...Array.from({ length: 10 }, (_, i) => totalPages - 9 + i),
        ]

  /** 当前文件是否是 PDF */
  const currentFile = _archiveFiles?.[currentPage - 1]
  const isPreviewEndpoint = imageUrl?.includes("/preview") ?? false
  const isPdf =
    !isPreviewEndpoint &&
    ((currentFile?.file_path?.toLowerCase().endsWith(".pdf") ||
      currentFile?.file_name?.toLowerCase().endsWith(".pdf")) ??
      false)
  const rotatedDimensions =
    rotation % 180 === 0
      ? imageDimensions
      : {
          width: imageDimensions.height,
          height: imageDimensions.width,
        }
  const fitScale = useMemo(() => {
    if (!viewportSize.width || !viewportSize.height) return 1

    const horizontalPadding = 32
    const verticalPadding = 32
    const availableWidth = Math.max(viewportSize.width - horizontalPadding, 1)
    const availableHeight = Math.max(viewportSize.height - verticalPadding, 1)

    return Math.min(
      availableWidth / rotatedDimensions.width,
      availableHeight / rotatedDimensions.height,
    )
  }, [
    rotatedDimensions.height,
    rotatedDimensions.width,
    viewportSize.height,
    viewportSize.width,
  ])
  const displayScale = fitScale * zoom

  return (
    <div className="flex h-full min-h-0 flex-col">
      {/* 工具栏 */}
      <div className="flex items-center justify-between p-2 border-b border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 shrink-0">
        <div className="flex items-center gap-1">
          {/* 缩放控制 */}
          <Button variant="ghost" size="icon" className="h-7 w-7" onClick={handleZoomOut} disabled={zoom <= ZOOM_LEVELS[0]}>
            <ZoomOut className="h-4 w-4" />
          </Button>
          <span className="text-xs min-w-[50px] text-center">{Math.round(zoom * 100)}%</span>
          <Button variant="ghost" size="icon" className="h-7 w-7" onClick={handleZoomIn} disabled={zoom >= ZOOM_LEVELS[ZOOM_LEVELS.length - 1]}>
            <ZoomIn className="h-4 w-4" />
          </Button>

          <div className="w-px h-4 bg-slate-200 dark:bg-slate-700 mx-1" />

          {/* 旋转 */}
          <Button variant="ghost" size="icon" className="h-7 w-7" onClick={onRotate}>
            <RotateCw className="h-4 w-4" />
          </Button>

          <div className="w-px h-4 bg-slate-200 dark:bg-slate-700 mx-1" />

          {/* 标注开关 - 仅图片显示 */}
          {!isPdf && (
            <Toggle pressed={showAnnotations} onPressedChange={onToggleAnnotations} className="h-7 text-xs" size="sm">
              {showAnnotations ? <Eye className="h-3.5 w-3.5 mr-1" /> : <EyeOff className="h-3.5 w-3.5 mr-1" />}
              标注
            </Toggle>
          )}

          <div className="w-px h-4 bg-slate-200 dark:bg-slate-700 mx-1" />

          {/* 弹屏预览按钮 */}
          <Button variant="ghost" size="icon" className="h-7 w-7" onClick={openLightbox} disabled={!imageUrl} title="弹屏预览">
            <Maximize2 className="h-4 w-4" />
          </Button>

          {/* 下载按钮 */}
          <Button variant="ghost" size="icon" className="h-7 w-7" onClick={handleDownload} disabled={!imageUrl} title="下载当前页">
            <Download className="h-4 w-4" />
          </Button>
        </div>

        {/* 分页控制 */}
        {totalPages > 1 && (
          <div className="flex items-center gap-1">
            <Button variant="ghost" size="icon" className="h-7 w-7" onClick={() => onGoToPage(1)} disabled={currentPage <= 1} title="首页">
              <ChevronFirst className="h-4 w-4" />
            </Button>
            <Button variant="ghost" size="icon" className="h-7 w-7" onClick={onPrevPage} disabled={currentPage <= 1}>
              <ChevronLeft className="h-4 w-4" />
            </Button>
            <span className="text-xs min-w-[60px] text-center">{currentPage} / {totalPages}</span>
            <Button variant="ghost" size="icon" className="h-7 w-7" onClick={onNextPage} disabled={currentPage >= totalPages}>
              <ChevronRight className="h-4 w-4" />
            </Button>
            <Button variant="ghost" size="icon" className="h-7 w-7" onClick={() => onGoToPage(totalPages)} disabled={currentPage >= totalPages} title="末页">
              <ChevronLast className="h-4 w-4" />
            </Button>
          </div>
        )}
      </div>

      {/* 图片显示区域 */}
      <div
        ref={scrollContainerRef}
        className="relative min-h-0 flex-1 overflow-auto !bg-slate-50 dark:!bg-slate-800"
      >
        <div
          ref={previewViewportRef}
          className="flex h-full min-h-[300px] items-center justify-center p-4"
        >
        {imageUrl ? (
          isPdf ? (
            /* PDF - 填满容器，无缩放变换 */
            <iframe
              src={imageUrl}
              className="w-full h-full border-0 shadow-lg"
              title={`档案第 ${currentPage} 页`}
              loading="lazy"
            />
          ) : (
            /* 图片 - 应用缩放和旋转变换 */
            <div
              className="relative cursor-zoom-in"
              onClick={openLightbox}
              style={{
                width: imageDimensions.width,
                height: imageDimensions.height,
                transform: `rotate(${rotation}deg) scale(${displayScale})`,
                transformOrigin: "center center",
                transition: "transform 0.2s",
              }}
            >
              <img
                src={imageUrl}
                alt={`档案第 ${currentPage} 页`}
                className="h-full w-full object-contain shadow-lg"
                onLoad={handleImageLoad}
                style={{ userSelect: 'none' }}
              />

              {/* 标注层 */}
              {showAnnotations &&
                annotations
                  .filter((a) => !a.bbox.page || a.bbox.page === currentPage)
                  .map((annotation) => {
                    const absBbox = toAbsolute(annotation.bbox)
                    return (
                      <button
                        key={annotation.id}
                        type="button"
                        data-annotation-id={annotation.id}
                        className={cn(
                          "absolute border-2 cursor-pointer transition-all duration-200 ease-out",
                          highlightedAnnotationId === annotation.id
                            ? "border-yellow-400 bg-yellow-400/20 shadow-lg shadow-yellow-400/30 scale-[1.02]"
                            : "border-red-500 bg-transparent hover:bg-red-500/10 hover:scale-[1.01]"
                        )}
                        style={{
                          left: absBbox.x,
                          top: absBbox.y,
                          width: absBbox.width,
                          height: absBbox.height,
                        }}
                        onClick={(e) => {
                          e.stopPropagation()
                          onAnnotationClick?.(annotation.id, annotation.label)
                        }}
                        title={`${annotation.label} (${(annotation.confidence * 100).toFixed(1)}%)`}
                      >
                        <div
                          className={cn(
                            "absolute -top-5 left-0 rounded whitespace-nowrap font-medium px-1.5 py-0.5 shadow-sm transition-opacity duration-150",
                            highlightedAnnotationId === annotation.id ? "bg-yellow-400 text-slate-900" : "bg-red-500 text-white"
                          )}
                          style={{ fontSize: "11px" }}
                        >
                          {annotation.label}{(annotation.confidence * 100).toFixed(0)}%
                        </div>
                      </button>
                    )
                  })}
            </div>
          )
        ) : (
          <div className="flex flex-col items-center justify-center text-slate-400 dark:text-slate-500">
            {isPreparingPreview ? (
              <>
                <Loader2 className="mb-2 h-12 w-12 animate-spin opacity-50" />
                <p className="text-sm">PDF 正在生成预览</p>
                <p className="mt-1 text-xs">转换完成后将自动显示分页图片</p>
              </>
            ) : (
              <>
                <Maximize2 className="h-12 w-12 mb-2 opacity-50" />
                <p className="text-sm">请先选择档案</p>
                <p className="text-xs mt-1">选择档案后将在此显示预览</p>
              </>
            )}
          </div>
        )}
        </div>
      </div>

      {/* 页码缩略图导航 */}
      {totalPages > 1 && (
        <div className="flex items-center gap-1 p-2 border-t border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 overflow-x-auto">
          {thumbnailPages.map((pageNum, _idx) =>
            pageNum === -1 ? (
              <span key="ellipsis" className="text-xs text-slate-400 px-1">...</span>
            ) : (
              <button
                key={pageNum}
                type="button"
                onClick={() => onGoToPage(pageNum)}
                className={`flex-shrink-0 w-8 h-8 text-xs rounded border transition-colors ${
                  pageNum === currentPage
                    ? "border-blue-500 bg-blue-50 text-blue-600 dark:bg-blue-900/30 dark:text-blue-400"
                    : "border-slate-300 dark:border-slate-600 hover:border-blue-400 dark:hover:border-blue-500"
                }`}
                title={`第 ${pageNum} 页`}
              >
                {pageNum}
              </button>
            ),
          )}
          {totalPages > MAX_THUMBNAIL_PAGES && <span className="text-xs text-slate-400 ml-1">共 {totalPages} 页</span>}
        </div>
      )}

      {/* Lightbox 弹窗 */}
      <Dialog open={lightboxOpen} onOpenChange={setLightboxOpen}>
        <DialogContent className="!max-w-none sm:!max-w-[70vw] h-[99vh] !w-[70vw] max-h-[99vh] max-w-[70vw] p-0 overflow-hidden bg-black/90 border-none flex items-center justify-center">
          <DialogTitle className="sr-only">图片预览 - 第 {currentPage} / {totalPages} 页</DialogTitle>
          <DialogDescription className="sr-only">按 ESC 关闭，左右箭头切换页面</DialogDescription>

          {/* Lightbox 工具栏 */}
          <div className="absolute top-2 left-1/2 -translate-x-1/2 z-10 flex items-center gap-2 bg-black/60 rounded-full px-3 py-1.5">
            <Button variant="ghost" size="icon" className="h-6 w-6 text-white hover:bg-white/20" onClick={handleLightboxZoomOut} disabled={lightboxZoom <= ZOOM_LEVELS[0]}>
              <ZoomOut className="h-3.5 w-3.5" />
            </Button>
            <span className="text-xs text-white min-w-[50px] text-center">{Math.round(lightboxZoom * 100)}%</span>
            <Button variant="ghost" size="icon" className="h-6 w-6 text-white hover:bg-white/20" onClick={handleLightboxZoomIn} disabled={lightboxZoom >= ZOOM_LEVELS[ZOOM_LEVELS.length - 1]}>
              <ZoomIn className="h-3.5 w-3.5" />
            </Button>
            <div className="w-px h-4 bg-white/30" />
            <Button variant="ghost" size="icon" className="h-6 w-6 text-white hover:bg-white/20" onClick={handleLightboxRotate}>
              <RotateCw className="h-3.5 w-3.5" />
            </Button>
            <div className="w-px h-4 bg-white/30" />
            <Button variant="ghost" size="icon" className="h-6 w-6 text-white hover:bg-white/20" onClick={handleDownload}>
              <Download className="h-3.5 w-3.5" />
            </Button>
          </div>

          {/* 关闭按钮 */}
          <Button variant="ghost" size="icon" className="absolute top-2 right-2 z-10 h-8 w-8 text-white hover:bg-white/20 bg-black/40" onClick={closeLightbox}>
            <X className="h-5 w-5" />
          </Button>

          {/* 分页导航 */}
          {totalPages > 1 && (
            <>
              <Button variant="ghost" size="icon" className="absolute left-2 top-1/2 -translate-y-1/2 z-10 h-10 w-10 text-white hover:bg-white/20 bg-black/40 rounded-full" onClick={handleLightboxPrev} disabled={currentPage <= 1}>
                <ChevronLeft className="h-6 w-6" />
              </Button>
              <Button variant="ghost" size="icon" className="absolute right-2 top-1/2 -translate-y-1/2 z-10 h-10 w-10 text-white hover:bg-white/20 bg-black/40 rounded-full" onClick={handleLightboxNext} disabled={currentPage >= totalPages}>
                <ChevronRight className="h-6 w-6" />
              </Button>
              <div className="absolute bottom-2 left-1/2 -translate-x-1/2 z-10 bg-black/60 rounded-full px-3 py-1">
                <span className="text-xs text-white">{currentPage} / {totalPages}</span>
              </div>
            </>
          )}

          {/* Lightbox 图片/PDF */}
          <div className="h-full w-full px-1 pb-1 pt-12 flex items-center justify-center overflow-hidden">
            {imageUrl && (() => {
              const isPdfInLightbox = (currentFile?.file_path?.toLowerCase().endsWith(".pdf") || currentFile?.file_name?.toLowerCase().endsWith(".pdf")) ?? false
              return isPdfInLightbox ? (
                <iframe
                  src={imageUrl}
                  className="w-full h-full border-0"
                  title={`档案第 ${currentPage} 页`}
                />
              ) : (
                <img
                  src={imageUrl}
                  alt={`档案第 ${currentPage} 页`}
                  className="max-w-[99vw] max-h-[92vh] object-contain shadow-lg"
                  style={{
                    transform: `rotate(${lightboxRotation}deg) scale(${lightboxZoom})`,
                    transformOrigin: "center center",
                    transition: "transform 0.2s",
                  }}
                />
              )
            })()}
          </div>
        </DialogContent>
      </Dialog>
    </div>
  )
}
