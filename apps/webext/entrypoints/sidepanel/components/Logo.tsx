import React from "react"

interface LogoProps {
  size?: "xs" | "sm" | "md" | "lg"
  variant?: "full" | "icon-only" | "text-only"
  showText?: boolean
  className?: string
}

const sizeConfig = {
  xs: { width: 20, height: 20, textSize: "text-xs" },
  sm: { width: 24, height: 24, textSize: "text-sm" },
  md: { width: 32, height: 32, textSize: "text-base" },
  lg: { width: 40, height: 40, textSize: "text-lg" }
}

export function Logo({ 
  size = "sm", 
  variant = "full",
  showText = true,
  className = ""
}: LogoProps) {
  const config = sizeConfig[size]
  
  if (variant === "text-only") {
    return (
      <div className={`flex items-center ${className}`}>
        <span className={`font-bold text-slate-700 ${config.textSize}`}>
          <span>Agent </span>
          <span className="text-blue-500">CV</span>
        </span>
      </div>
    )
  }

  return (
    <div className={`flex items-center gap-2 ${className}`}>
      <div 
        className="relative flex-shrink-0 bg-contain bg-center bg-no-repeat"
        style={{
          width: config.width,
          height: config.height,
          backgroundImage: `url('data:image/svg+xml;utf8,<svg width="512" height="512" viewBox="0 0 512 512" fill="none" xmlns="http://www.w3.org/2000/svg"><rect width="512" height="512" rx="64" fill="%23A8CBDE"/><g transform="translate(128 96)"><rect x="48" y="32" width="160" height="80" rx="16" fill="%23FD7F28"/><rect x="56" y="40" width="144" height="64" rx="8" fill="%23FF9500"/><rect x="64" y="48" width="128" height="8" rx="4" fill="%23007ACC"/><rect x="64" y="64" width="96" height="8" rx="4" fill="%23007ACC"/><circle cx="192" cy="56" r="8" fill="%23333"/><circle cx="144" cy="56" r="8" fill="%23333"/><rect x="88" y="120" width="80" height="96" rx="12" fill="%23A8CBDE"/><rect x="96" y="128" width="64" height="16" rx="8" fill="%23007ACC"/><rect x="96" y="152" width="64" height="8" rx="4" fill="%23007ACC"/><circle cx="48" cy="64" r="16" fill="%23FD7F28"/><circle cx="208" cy="64" r="16" fill="%23FD7F28"/><rect x="72" y="224" width="32" height="48" rx="16" fill="%23A8CBDE"/><rect x="152" y="224" width="32" height="48" rx="16" fill="%23A8CBDE"/><circle cx="88" cy="280" r="12" fill="%23FD7F28"/><circle cx="168" cy="280" r="12" fill="%23FD7F28"/><rect x="16" y="176" width="24" height="64" rx="12" fill="%23A8CBDE" transform="rotate(-15 28 208)"/><rect x="32" y="184" width="16" height="8" rx="4" fill="%23F4D03F"/></g></svg>')`
        }}
      />
      {showText && variant !== "icon-only" && (
        <span className={`font-bold text-slate-700 whitespace-nowrap ${config.textSize}`}>
          <span>Agent </span>
          <span className="text-blue-500">CV</span>
        </span>
      )}
    </div>
  )
}