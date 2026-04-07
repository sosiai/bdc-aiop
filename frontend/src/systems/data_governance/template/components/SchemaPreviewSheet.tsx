/**
 * Schema 预览侧边栏
 *
 * @module systems/data_governance/template/components/SchemaPreviewSheet
 */

import { ScrollArea } from "@/components/ui/scroll-area"
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
} from "@/components/ui/sheet"

interface SchemaPreviewSheetProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  schema: Record<string, unknown>
}

export function SchemaPreviewSheet({
  open,
  onOpenChange,
  schema,
}: SchemaPreviewSheetProps) {
  return (
    <Sheet open={open} onOpenChange={onOpenChange}>
      <SheetContent side="right" className="w-full sm:max-w-xl">
        <SheetHeader>
          <SheetTitle>Schema 预览</SheetTitle>
          <SheetDescription>
            当前字段配置会生成如下输出结构，方便在保存前检查字段类型、枚举和值提取链。
          </SheetDescription>
        </SheetHeader>
        <ScrollArea className="h-[calc(100vh-120px)] px-4 pb-6">
          <pre className="rounded-xl border bg-slate-950 p-4 text-xs leading-6 text-slate-100">
            {JSON.stringify(schema, null, 2)}
          </pre>
        </ScrollArea>
      </SheetContent>
    </Sheet>
  )
}
