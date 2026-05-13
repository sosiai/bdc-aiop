/**
 * 模板验证工作流步骤条
 * 显示 5 步流程进度指示器
 *
 * @module systems/data_governance/template/components/ValidationStepBar
 */

import { Check } from "lucide-react"

export interface ValidationStepBarProps {
  /** 当前步骤索引（1-5） */
  currentStep: number
}

const STEPS = [
  { index: 1, label: "选档案" },
  { index: 2, label: "配字段" },
  { index: 3, label: "设模型" },
  { index: 4, label: "执行识别" },
  { index: 5, label: "核对保存" },
]

export function ValidationStepBar({ currentStep }: ValidationStepBarProps) {
  return (
    <div className="flex items-center justify-center px-4 py-1.5 bg-slate-50/80 dark:bg-slate-800/50 border-b border-slate-100 dark:border-slate-700">
      <div className="flex items-center gap-0">
        {STEPS.map((step, idx) => {
          const isCompleted = step.index < currentStep
          const isCurrent = step.index === currentStep
          const isLast = idx === STEPS.length - 1

          return (
            <div key={step.index} className="flex items-center">
              {/* 步骤圆 */}
              <div className="flex items-center gap-1">
                <div
                  className={`
                    flex items-center justify-center w-6 h-6 rounded-full text-[10px] font-semibold
                    transition-all duration-200
                    ${
                      isCompleted
                        ? "bg-primary text-primary-foreground"
                        : isCurrent
                          ? "bg-primary text-primary-foreground ring-4 ring-primary/20"
                          : "bg-slate-200 text-slate-400 dark:bg-slate-600 dark:text-slate-300"
                    }
                  `}
                >
                  {isCompleted ? <Check className="h-3.5 w-3.5" /> : step.index}
                </div>
                <span
                  className={`
                    text-[11px] whitespace-nowrap
                    ${
                      isCurrent
                        ? "font-semibold text-primary"
                        : isCompleted
                          ? "text-slate-600 dark:text-slate-300"
                          : "text-slate-400 dark:text-slate-500"
                    }
                  `}
                >
                  {step.label}
                </span>
              </div>

              {/* 连接线 */}
              {!isLast && (
                <div
                  className={`
                    h-px w-7 mx-1
                    ${
                      isCompleted
                        ? "bg-primary"
                        : "bg-slate-200 dark:bg-slate-600"
                    }
                  `}
                />
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}
