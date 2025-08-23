import * as React from "react"
import Image from "next/image"
import { cn } from "@/lib/utils"

interface LogoProps extends React.HTMLAttributes<HTMLDivElement> {
  size?: "xs" | "sm" | "md" | "lg" | "xl"
  variant?: "full" | "icon-only" | "text-only"
  showText?: boolean
}

const sizeConfig = {
  xs: { width: 24, height: 24, textSize: "text-xs" },
  sm: { width: 32, height: 32, textSize: "text-sm" },
  md: { width: 48, height: 48, textSize: "text-lg" },
  lg: { width: 64, height: 64, textSize: "text-xl" },
  xl: { width: 96, height: 96, textSize: "text-2xl" }
}

export function Logo({ 
  size = "md", 
  variant = "full",
  showText = true,
  className,
  ...props 
}: LogoProps) {
  const config = sizeConfig[size]
  
  if (variant === "text-only") {
    return (
      <div className={cn("flex items-center", className)} {...props}>
        <span className={cn(
          "font-bold text-foreground",
          config.textSize
        )}>
          <span className="text-foreground">Agent </span>
          <span className="text-accent">CV</span>
        </span>
      </div>
    )
  }

  return (
    <div className={cn("flex items-center gap-2", className)} {...props}>
      <div className="relative flex-shrink-0">
        <Image
          src="/logos/agent-cv-logo.png"
          alt="Agent CV Logo"
          width={config.width}
          height={config.height}
          className="object-contain"
          priority={size === "lg" || size === "xl"}
        />
      </div>
      {showText && variant !== "icon-only" && (
        <span className={cn(
          "font-bold text-foreground whitespace-nowrap",
          config.textSize
        )}>
          <span className="text-foreground">Agent </span>
          <span className="text-accent">CV</span>
        </span>
      )}
    </div>
  )
}

export { Logo as AgentCVLogo }