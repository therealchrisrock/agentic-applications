"use client"

import { Card, CardContent, CardHeader, CardTitle } from "../card"
import { Button } from "../button"
import { Input } from "../input"

interface PersonalInfoBlockProps {
  data?: {
    firstName?: string
    lastName?: string
    title?: string
    email?: string
    phone?: string
    location?: string
    website?: string
  }
  onUpdate?: (data: any) => void
  onDelete?: () => void
}

export function PersonalInfoBlock({ data = {}, onUpdate, onDelete }: PersonalInfoBlockProps) {
  return (
    <Card className="bg-card border-border hover:border-primary/50 transition-colors group">
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <CardTitle className="text-sm text-foreground flex items-center gap-2">
            <span>📝</span>
            Personal Information
          </CardTitle>
          <div className="opacity-0 group-hover:opacity-100 transition-opacity flex gap-1">
            <Button size="sm" variant="ghost" className="h-6 w-6 p-0">
              ⋮
            </Button>
            <Button size="sm" variant="ghost" className="h-6 w-6 p-0 text-destructive" onClick={onDelete}>
              ×
            </Button>
          </div>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="text-xs text-muted-foreground">First Name</label>
            <Input
              defaultValue={data.firstName || ""}
              className="mt-1 bg-input border-border"
              onChange={(e) => onUpdate?.({ ...data, firstName: e.target.value })}
            />
          </div>
          <div>
            <label className="text-xs text-muted-foreground">Last Name</label>
            <Input
              defaultValue={data.lastName || ""}
              className="mt-1 bg-input border-border"
              onChange={(e) => onUpdate?.({ ...data, lastName: e.target.value })}
            />
          </div>
        </div>
        <div>
          <label className="text-xs text-muted-foreground">Professional Title</label>
          <Input
            defaultValue={data.title || ""}
            className="mt-1 bg-input border-border"
            onChange={(e) => onUpdate?.({ ...data, title: e.target.value })}
          />
        </div>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="text-xs text-muted-foreground">Email</label>
            <Input
              defaultValue={data.email || ""}
              className="mt-1 bg-input border-border"
              onChange={(e) => onUpdate?.({ ...data, email: e.target.value })}
            />
          </div>
          <div>
            <label className="text-xs text-muted-foreground">Phone</label>
            <Input
              defaultValue={data.phone || ""}
              className="mt-1 bg-input border-border"
              onChange={(e) => onUpdate?.({ ...data, phone: e.target.value })}
            />
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
