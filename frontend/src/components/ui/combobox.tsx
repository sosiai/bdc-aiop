"use client"

import * as React from "react"
import { CheckIcon, ChevronDownIcon } from "lucide-react"
import { Command, CommandEmpty, CommandGroup, CommandInput, CommandItem, CommandList } from "cmdk"

import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@/components/ui/popover"

interface ComboboxProps {
  value: string
  onValueChange: (value: string) => void
  options: { value: string; label: string }[]
  placeholder?: string
  disabled?: boolean
  className?: string
  emptyMessage?: string
  showCheckmark?: boolean
}

export function Combobox({
  value,
  onValueChange,
  options,
  placeholder = "选择...",
  disabled = false,
  className,
  emptyMessage = "没有找到",
  showCheckmark = true,
}: ComboboxProps) {
  const [open, setOpen] = React.useState(false)
  const [contentWidth, setContentWidth] = React.useState<string | undefined>(undefined)
  const triggerRef = React.useRef<HTMLButtonElement>(null)

  const selectedOption = options.find((opt) => opt.value === value)

  React.useEffect(() => {
    if (open && triggerRef.current) {
      const width = triggerRef.current.offsetWidth
      setContentWidth(`${width}px`)
    }
  }, [open])

  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger asChild>
        <Button
          ref={triggerRef}
          variant="outline"
          role="combobox"
          aria-expanded={open}
          disabled={disabled}
          className={cn(
            "w-full justify-between h-8 text-xs",
            !value && "text-muted-foreground",
            className
          )}
        >
          <span className="truncate flex-1 text-left">
            {selectedOption ? selectedOption.label : placeholder}
          </span>
          <ChevronDownIcon className="ml-2 h-4 w-4 shrink-0 opacity-50 flex-shrink-0" />
        </Button>
      </PopoverTrigger>
      <PopoverContent
        className="p-0 max-h-[300px]"
        align="start"
        style={{ width: contentWidth }}
      >
        <Command className="w-full" style={{ width: contentWidth }}>
          <CommandInput placeholder="搜索..." className="h-8 text-sm" />
          <CommandList>
            <CommandEmpty className="py-2 text-center text-xs text-muted-foreground">
              {emptyMessage}
            </CommandEmpty>
            <CommandGroup>
              {options.map((opt) => (
                <CommandItem
                  key={opt.value}
                  value={opt.value}
                  onSelect={(currentValue) => {
                    onValueChange(currentValue)
                    setOpen(false)
                  }}
                  className="text-sm w-full"
                >
                  {showCheckmark && (
                    <CheckIcon
                      className={cn(
                        "mr-2 h-4 w-4 flex-shrink-0",
                        opt.value === value ? "opacity-100" : "opacity-0"
                      )}
                    />
                  )}
                  <span className="truncate">{opt.label}</span>
                </CommandItem>
              ))}
            </CommandGroup>
          </CommandList>
        </Command>
      </PopoverContent>
    </Popover>
  )
}
