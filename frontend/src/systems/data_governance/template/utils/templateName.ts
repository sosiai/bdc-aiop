const AUTO_TEMPLATE_NAME_PATTERN = /OCR 模板 v1\.0(?:-\d{3})?$/

export function shouldAutoGenerateTemplateName(
  currentName: string,
  currentTemplateId: string | null | undefined,
): boolean {
  if (currentTemplateId) return false
  const trimmedName = currentName.trim()
  return !trimmedName || AUTO_TEMPLATE_NAME_PATTERN.test(trimmedName)
}

export function buildNextTemplateName(
  archiveTypeLabel: string,
  existingNames: string[],
): string {
  const prefix = `${archiveTypeLabel} OCR 模板 v1.0-`
  const usedNumbers = existingNames
    .map((name) => name.trim())
    .filter((name) => name.startsWith(prefix))
    .map((name) => {
      const suffix = name.slice(prefix.length)
      return /^\d{3}$/.test(suffix) ? Number(suffix) : 0
    })
    .filter((num) => num > 0)

  const next = (usedNumbers.length > 0 ? Math.max(...usedNumbers) : 0) + 1
  return `${prefix}${String(next).padStart(3, "0")}`
}
