"use client";

import { createContext, useContext, useState } from "react";
import { Button } from "@agentic-applications/ui";

const DropdownContext = createContext<{
  open: boolean;
  setOpen: (open: boolean) => void;
}>({ open: false, setOpen: () => {} });

export function DropdownMenu({ children }: { children: React.ReactNode }) {
  const [open, setOpen] = useState(false);
  
  return (
    <DropdownContext.Provider value={{ open, setOpen }}>
      <div className="relative inline-block text-left">
        {children}
      </div>
    </DropdownContext.Provider>
  );
}

export function DropdownMenuTrigger({ 
  children, 
  asChild = false 
}: { 
  children: React.ReactNode;
  asChild?: boolean;
}) {
  const { setOpen } = useContext(DropdownContext);
  
  if (asChild) {
    return (
      <div onClick={() => setOpen(true)}>
        {children}
      </div>
    );
  }
  
  return (
    <Button onClick={() => setOpen(true)}>
      {children}
    </Button>
  );
}

export function DropdownMenuContent({ 
  children, 
  align = "center",
  className = ""
}: { 
  children: React.ReactNode;
  align?: "start" | "center" | "end";
  className?: string;
}) {
  const { open, setOpen } = useContext(DropdownContext);
  
  if (!open) return null;
  
  const alignClasses = {
    start: "left-0",
    center: "left-1/2 transform -translate-x-1/2",
    end: "right-0"
  };
  
  return (
    <>
      <div 
        className="fixed inset-0 z-40"
        onClick={() => setOpen(false)}
      />
      <div className={`absolute z-50 mt-2 w-56 rounded-md bg-white shadow-lg ring-1 ring-black ring-opacity-5 ${alignClasses[align]} ${className}`}>
        <div className="py-1">
          {children}
        </div>
      </div>
    </>
  );
}

export function DropdownMenuItem({ 
  children, 
  onClick,
  className = ""
}: { 
  children: React.ReactNode;
  onClick?: () => void;
  className?: string;
}) {
  const { setOpen } = useContext(DropdownContext);
  
  return (
    <button
      className={`flex w-full items-center px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 ${className}`}
      onClick={() => {
        onClick?.();
        setOpen(false);
      }}
    >
      {children}
    </button>
  );
}

export function DropdownMenuSeparator() {
  return <div className="my-1 h-px bg-gray-200" />;
}