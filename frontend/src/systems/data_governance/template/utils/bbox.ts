/**
 * BBox 坐标工具
 * 处理标注框的坐标转换
 *
 * @module systems/data_governance/template/utils/bbox
 */

/** BBox 相对坐标（0-1） */
export interface BBox {
  x: number // 左上角 x（相对坐标 0-1）
  y: number // 左上角 y（相对坐标 0-1）
  width: number // 宽度（相对坐标 0-1）
  height: number // 高度（相对坐标 0-1）
  page?: number // PDF 页码
}

/** 绝对像素坐标 */
export interface AbsoluteBBox {
  x: number // 左上角 x（像素）
  y: number // 左上角 y（像素）
  width: number // 宽度（像素）
  height: number // 高度（像素）
  page?: number // PDF 页码
}

/**
 * 将相对坐标转换为绝对像素坐标
 *
 * @param bbox - 相对坐标 BBox
 * @param imageWidth - 图片宽度（像素）
 * @param imageHeight - 图片高度（像素）
 * @returns 绝对像素坐标
 *
 * @example
 * ```ts
 * const relative = { x: 0.15, y: 0.25, width: 0.3, height: 0.1 }
 * toAbsoluteBBox(relative, 1000, 800)
 * // { x: 150, y: 200, width: 300, height: 80 }
 * ```
 */
export function toAbsoluteBBox(
  bbox: BBox,
  imageWidth: number,
  imageHeight: number,
): AbsoluteBBox {
  return {
    x: bbox.x * imageWidth,
    y: bbox.y * imageHeight,
    width: bbox.width * imageWidth,
    height: bbox.height * imageHeight,
    page: bbox.page,
  }
}

/**
 * 将绝对像素坐标转换为相对坐标
 *
 * @param bbox - 绝对像素坐标
 * @param imageWidth - 图片宽度（像素）
 * @param imageHeight - 图片高度（像素）
 * @returns 相对坐标 BBox
 */
export function toRelativeBBox(
  bbox: AbsoluteBBox,
  imageWidth: number,
  imageHeight: number,
): BBox {
  return {
    x: bbox.x / imageWidth,
    y: bbox.y / imageHeight,
    width: bbox.width / imageWidth,
    height: bbox.height / imageHeight,
    page: bbox.page,
  }
}

/**
 * 验证 BBox 坐标是否合法
 *
 * @param bbox - BBox 对象
 * @returns 是否合法
 */
export function isValidBBox(bbox: Partial<BBox>): boolean {
  if (
    bbox.x === undefined ||
    bbox.y === undefined ||
    bbox.width === undefined ||
    bbox.height === undefined
  ) {
    return false
  }

  // 零面积或负值视为无效（与"无标注"等价）
  if (bbox.width <= 0 || bbox.height <= 0) {
    return false
  }

  return (
    bbox.x >= 0 &&
    bbox.x <= 1 &&
    bbox.y >= 0 &&
    bbox.y <= 1 &&
    bbox.width > 0 &&
    bbox.width <= 1 &&
    bbox.height > 0 &&
    bbox.height <= 1
  )
}

/**
 * 计算缩放后的 BBox
 *
 * @param bbox - 原始 BBox
 * @param scale - 缩放比例
 * @returns 缩放后的 BBox（绝对坐标）
 */
export function scaleBBox(bbox: AbsoluteBBox, scale: number): AbsoluteBBox {
  return {
    x: bbox.x * scale,
    y: bbox.y * scale,
    width: bbox.width * scale,
    height: bbox.height * scale,
    page: bbox.page,
  }
}

/**
 * 计算 BBox 中心点
 *
 * @param bbox - BBox 对象
 * @returns 中心点坐标
 */
export function getBBoxCenter(bbox: AbsoluteBBox): { x: number; y: number } {
  return {
    x: bbox.x + bbox.width / 2,
    y: bbox.y + bbox.height / 2,
  }
}

/**
 * 检查两个 BBox 是否重叠
 *
 * @param bbox1 - 第一个 BBox
 * @param bbox2 - 第二个 BBox
 * @returns 是否重叠
 */
export function doBBoxesOverlap(
  bbox1: AbsoluteBBox,
  bbox2: AbsoluteBBox,
): boolean {
  return !(
    bbox1.x + bbox1.width < bbox2.x ||
    bbox2.x + bbox2.width < bbox1.x ||
    bbox1.y + bbox1.height < bbox2.y ||
    bbox2.y + bbox2.height < bbox1.y
  )
}
