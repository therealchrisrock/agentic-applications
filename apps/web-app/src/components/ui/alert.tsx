import { cn } from "~/lib/utils";

export function Alert({ 
  children, 
  className = "",
  variant = "default"
}: { 
  children: React.ReactNode;
  className?: string;
  variant?: "default" | "destructive";
}) {
  const baseStyles = "rounded-lg border p-4";
  const variantStyles = {
    default: "bg-blue-50 border-blue-200 text-blue-900",
    destructive: "bg-red-50 border-red-200 text-red-900"
  };
  
  return (
    <div className={cn(baseStyles, variantStyles[variant], className)}>
      {children}
    </div>
  );
}

export function AlertDescription({ 
  children,
  className = ""
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <div className={cn("text-sm", className)}>
      {children}
    </div>
  );
}