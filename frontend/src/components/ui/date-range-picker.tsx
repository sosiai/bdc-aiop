"use client"

import * as React from "react"
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover"
import { Button } from "@/components/ui/button"
import { cn } from "@/lib/utils"
import { CalendarIcon, ChevronLeft, ChevronRight } from "lucide-react"

interface DateRangePickerProps {
  startDate: string
  endDate: string
  onStartDateChange: (date: string) => void
  onEndDateChange: (date: string) => void
  className?: string
}

const quickRanges = [
  { label: "今天", days: 0 },
  { label: "近7天", days: 7 },
  { label: "近30天", days: 30 },
]

function formatDate(date: Date): string {
  return date.toISOString().split("T")[0]
}

export function DateRangePicker({
  startDate,
  endDate,
  onStartDateChange,
  onEndDateChange,
  className,
}: DateRangePickerProps) {
  const [open, setOpen] = React.useState(false)
  const [viewMonth, setViewMonth] = React.useState(() => new Date())

  const today = new Date()
  today.setHours(0, 0, 0, 0)

  const getDaysInMonth = (year: number, month: number) => {
    return new Date(year, month + 1, 0).getDate()
  }

  const getFirstDayOfMonth = (year: number, month: number) => {
    return new Date(year, month, 1).getDay()
  }

  const renderCalendar = () => {
    const year = viewMonth.getFullYear()
    const month = viewMonth.getMonth()
    const daysInMonth = getDaysInMonth(year, month)
    const firstDay = getFirstDayOfMonth(year, month)
    const days: (number | null)[] = []

    // 填充空白
    for (let i = 0; i < firstDay; i++) {
      days.push(null)
    }
    // 填充日期
    for (let i = 1; i <= daysInMonth; i++) {
      days.push(i)
    }

    const monthName = viewMonth.toLocaleDateString("zh-CN", { month: "long", year: "numeric" })

    const handleDayClick = (day: number | null) => {
      if (!day) return
      const dateStr = `${year}-${String(month + 1).padStart(2, "0")}-${String(day).padStart(2, "0")}`

      // 如果还没有开始日期，或者已经选择了范围，则重新开始
      if (!startDate || (startDate && endDate)) {
        onStartDateChange(dateStr)
        onEndDateChange("")
      } else {
        // 如果已有开始日期，检查是否结束日期在开始日期之后
        if (dateStr >= startDate) {
          onEndDateChange(dateStr)
        } else {
          // 如果选的反了，交换一下
          onEndDateChange(startDate)
          onStartDateChange(dateStr)
        }
      }
    }

    const isInRange = (day: number | null) => {
      if (!day || !startDate || !endDate) return false
      const dateStr = `${year}-${String(month + 1).padStart(2, "0")}-${String(day).padStart(2, "0")}`
      return dateStr >= startDate && dateStr <= endDate
    }

    const isStart = (day: number | null) => {
      if (!day || !startDate) return false
      const dateStr = `${year}-${String(month + 1).padStart(2, "0")}-${String(day).padStart(2, "0")}`
      return dateStr === startDate
    }

    const isEnd = (day: number | null) => {
      if (!day || !endDate) return false
      const dateStr = `${year}-${String(month + 1).padStart(2, "0")}-${String(day).padStart(2, "0")}`
      return dateStr === endDate
    }

    return (
      <div className="p-2">
        {/* 月份导航 */}
        <div className="flex items-center justify-between mb-2">
          <Button
            variant="ghost"
            size="icon"
            className="h-6 w-6"
            onClick={() => setViewMonth(new Date(year, month - 1, 1))}
          >
            <ChevronLeft className="h-3 w-3" />
          </Button>
          <span className="text-xs font-medium">{monthName}</span>
          <Button
            variant="ghost"
            size="icon"
            className="h-6 w-6"
            onClick={() => setViewMonth(new Date(year, month + 1, 1))}
          >
            <ChevronRight className="h-3 w-3" />
          </Button>
        </div>

        {/* 星期标题 */}
        <div className="grid grid-cols-7 gap-0.5 mb-1">
          {["日", "一", "二", "三", "四", "五", "六"].map((d) => (
            <div key={d} className="text-center text-[10px] text-muted-foreground py-1">
              {d}
            </div>
          ))}
        </div>

        {/* 日期 */}
        <div className="grid grid-cols-7 gap-0.5">
          {days.map((day, idx) => {
            if (!day) {
              return <div key={`empty-${idx}`} className="h-6 w-6" />
            }
            const inRange = isInRange(day)
            const isStartDay = isStart(day)
            const isEndDay = isEnd(day)
            const isRangeDay = inRange && !isStartDay && !isEndDay

            return (
              <button
                key={day}
                onClick={() => handleDayClick(day)}
                className={cn(
                  "h-6 w-6 text-xs rounded flex items-center justify-center transition-colors",
                  isStartDay || isEndDay
                    ? "bg-primary text-primary-foreground hover:bg-primary/90"
                    : isRangeDay
                    ? "bg-primary/20 text-foreground"
                    : "hover:bg-muted",
                  inRange && !isStartDay && !isEndDay && "rounded-none",
                  isStartDay && !isEndDay && "rounded-r-none",
                  !isStartDay && isEndDay && "rounded-l-none"
                )}
              >
                {day}
              </button>
            )
          })}
        </div>
      </div>
    )
  }

  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger asChild>
        <Button
          variant="outline"
          size="sm"
          className={cn("h-8 text-xs gap-1", className)}
        >
          <CalendarIcon className="h-3 w-3" />
          {startDate || endDate ? (
            <>
              {startDate || "开始"} ~ {endDate || "结束"}
            </>
          ) : (
            "选择日期范围"
          )}
        </Button>
      </PopoverTrigger>
      <PopoverContent className="w-auto p-0" align="end">
        <div className="flex flex-col">
          {/* 快捷选项 */}
          <div className="flex gap-1 p-2 border-b">
            {quickRanges.map((range) => {
              const end = new Date()
              const start = new Date()
              start.setDate(start.getDate() - range.days)
              return (
                <Button
                  key={range.label}
                  variant="outline"
                  size="sm"
                  className="h-7 text-xs"
                  onClick={() => {
                    onStartDateChange(formatDate(start))
                    onEndDateChange(formatDate(end))
                    setOpen(false)
                  }}
                >
                  {range.label}
                </Button>
              )
            })}
          </div>

          {/* 日历 */}
          {renderCalendar()}

          {/* 底部操作 */}
          <div className="flex items-center justify-between p-2 border-t bg-muted/30">
            <div className="text-xs text-muted-foreground">
              {startDate && endDate
                ? `${startDate} 至 ${endDate}`
                : startDate
                ? `从 ${startDate} 开始`
                : "请选择结束日期"}
            </div>
            <div className="flex gap-1">
              <Button
                variant="ghost"
                size="sm"
                className="h-7 text-xs"
                onClick={() => {
                  onStartDateChange("")
                  onEndDateChange("")
                }}
              >
                清空
              </Button>
              <Button
                variant="secondary"
                size="sm"
                className="h-7 text-xs"
                onClick={() => setOpen(false)}
              >
                关闭
              </Button>
            </div>
          </div>
        </div>
      </PopoverContent>
    </Popover>
  )
}
