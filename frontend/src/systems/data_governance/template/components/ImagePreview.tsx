/**
 * 图片预览组件
 * 显示档案原图，支持缩放、旋转、标注
 *
 * @module systems/data_governance/template/components/ImagePreview
 */

import {
  ChevronLeft,
  ChevronRight,
  Eye,
  EyeOff,
  Maximize,
  RotateCw,
  ZoomIn,
  ZoomOut,
} from "lucide-react"
import { useState } from "react"

import { Button } from "@/components/ui/button"
import { Toggle } from "@/components/ui/toggle"
import type { AbsoluteBBox, BBox } from "../utils/bbox"

export interface ImagePreviewProps {
  /** 图片 URL */
  imageUrl?: string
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
    bbox: BBox
  }>
  /** 图片宽度（像素，默认为 auto） */
  imageWidth?: number
  /** 图片高度（像素，默认为 auto） */
  imageHeight?: number
  /** 上一页回调 */
  onPrevPage: () => void
  /** 下一页回调 */
  onNextPage: () => void
  /** 缩放回调 */
  onZoom: (zoom: number) => void
  /** 旋转回调 */
  onRotate: () => void
  /** 切换标注显示回调 */
  onToggleAnnotations: () => void
  /** 点击标注框回调 */
  onAnnotationClick?: (id: string) => void
}

/** 缩放选项 */
const ZOOM_LEVELS = [0.25, 0.5, 0.75, 1, 1.25, 1.5, 2]

/**
 * 图片预览组件
 */
export function ImagePreview({
  imageUrl,
  currentPage,
  totalPages,
  zoom,
  rotation,
  showAnnotations,
  annotations = [],
  imageWidth: propImageWidth,
  imageHeight: propImageHeight,
  onPrevPage,
  onNextPage,
  onZoom,
  onRotate,
  onToggleAnnotations,
  onAnnotationClick,
}: ImagePreviewProps) {
  /** 图片实际尺寸 */
  const [imageDimensions, setImageDimensions] = useState<{ width: number; height: number }>({
    width: propImageWidth ?? 800,
    height: propImageHeight ?? 600,
  })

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

  const imageWidth = propImageWidth ?? imageDimensions.width
  const imageHeight = propImageHeight ?? imageDimensions.height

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
  const toAbsolute = (bbox: BBox): AbsoluteBBox => ({
    x: bbox.x * imageWidth,
    y: bbox.y * imageHeight,
    width: bbox.width * imageWidth,
    height: bbox.height * imageHeight,
    page: bbox.page,
  })

  return (
    <div className="flex flex-col h-full">
      {/* 工具栏 */}
      <div className="flex items-center justify-between p-2 border-b border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800">
        <div className="flex items-center gap-1">
          {/* 缩放控制 */}
          <Button
            variant="ghost"
            size="icon"
            className="h-7 w-7"
            onClick={handleZoomOut}
            disabled={zoom <= ZOOM_LEVELS[0]}
          >
            <ZoomOut className="h-4 w-4" />
          </Button>
          <span className="text-xs min-w-[50px] text-center">
            {Math.round(zoom * 100)}%
          </span>
          <Button
            variant="ghost"
            size="icon"
            className="h-7 w-7"
            onClick={handleZoomIn}
            disabled={zoom >= ZOOM_LEVELS[ZOOM_LEVELS.length - 1]}
          >
            <ZoomIn className="h-4 w-4" />
          </Button>

          <div className="w-px h-4 bg-slate-200 dark:bg-slate-700 mx-1" />

          {/* 旋转 */}
          <Button
            variant="ghost"
            size="icon"
            className="h-7 w-7"
            onClick={onRotate}
          >
            <RotateCw className="h-4 w-4" />
          </Button>

          <div className="w-px h-4 bg-slate-200 dark:bg-slate-700 mx-1" />

          {/* 标注开关 */}
          <Toggle
            pressed={showAnnotations}
            onPressedChange={onToggleAnnotations}
            className="h-7 text-xs"
            size="sm"
          >
            {showAnnotations ? (
              <Eye className="h-3.5 w-3.5 mr-1" />
            ) : (
              <EyeOff className="h-3.5 w-3.5 mr-1" />
            )}
            标注
          </Toggle>
        </div>

        {/* 分页控制 */}
        {totalPages > 1 && (
          <div className="flex items-center gap-1">
            <Button
              variant="ghost"
              size="icon"
              className="h-7 w-7"
              onClick={onPrevPage}
              disabled={currentPage <= 1}
            >
              <ChevronLeft className="h-4 w-4" />
            </Button>
            <span className="text-xs min-w-[60px] text-center">
              {currentPage} / {totalPages}
            </span>
            <Button
              variant="ghost"
              size="icon"
              className="h-7 w-7"
              onClick={onNextPage}
              disabled={currentPage >= totalPages}
            >
              <ChevronRight className="h-4 w-4" />
            </Button>
          </div>
        )}
      </div>

      {/* 图片显示区域 */}
      <div className="flex-1 relative overflow-auto bg-slate-100 dark:bg-slate-900 flex items-center justify-center p-4">
        <div
          className="relative transition-transform duration-200"
          style={{
            transform: `scale(${zoom}) rotate(${rotation}deg)`,
            transformOrigin: "center center",
          }}
        >
          {imageUrl ? (
            <>
              {/* 图片 */}
              <img
                src={imageUrl}
                alt={`档案第 ${currentPage} 页`}
                className="max-w-full max-h-full object-contain shadow-lg"
                style={{ width: imageWidth, height: imageHeight }}
                onLoad={handleImageLoad}
              />

              {/* 标注层 */}
              {showAnnotations &&
                annotations
                  .filter((a) => !a.bbox.page || a.bbox.page === currentPage)
                  .map((annotation) => {
                    const absBbox = toAbsolute(annotation.bbox)
                    return (
                      <div
                        key={annotation.id}
                        className="absolute border-2 border-red-500 cursor-pointer hover:bg-red-500/10 transition-colors"
                        style={{
                          left: absBbox.x,
                          top: absBbox.y,
                          width: absBbox.width,
                          height: absBbox.height,
                        }}
                        onClick={() => onAnnotationClick?.(annotation.id)}
                        title={`${annotation.label} (${(annotation.confidence * 100).toFixed(1)}%)`}
                      >
                        {/* 标注标签 */}
                        <div className="absolute -top-5 left-0 bg-red-500 text-white text-[10px] px-1 py-0.5 rounded whitespace-nowrap">
                          {annotation.label}{" "}
                          {(annotation.confidence * 100).toFixed(0)}%
                        </div>
                      </div>
                    )
                  })}
            </>
          ) : (
            <div className="flex flex-col items-center justify-center text-slate-400 dark:text-slate-500">
              <Maximize className="h-12 w-12 mb-2 opacity-50" />
              <p className="text-sm">请先选择档案</p>
              <p className="text-xs mt-1">选择档案后将在此显示预览</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
