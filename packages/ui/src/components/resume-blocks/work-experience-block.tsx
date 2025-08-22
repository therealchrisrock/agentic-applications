"use client"

import { Card, CardContent, CardHeader, CardTitle } from "../card"
import { Button } from "../button"
import { Input } from "../input"
import { Textarea } from "../textarea"
import { Separator } from "../separator"

interface WorkExperienceBlockProps {
  data?: {
    positions?: Array<{
      title: string
      company: string
      startDate: string
      endDate: string
      description: string
    }>
  }
  onUpdate?: (data: any) => void
  onDelete?: () => void
}

export function WorkExperienceBlock({ data = { positions: [] }, onUpdate, onDelete }: WorkExperienceBlockProps) {
  const addPosition = () => {
    const newPosition = {
      title: "",
      company: "",
      startDate: "",
      endDate: "",
      description: "",
    }
    onUpdate?.({
      ...data,
      positions: [...(data.positions || []), newPosition],
    })
  }

  return (
    <Card className="bg-card border-border hover:border-primary/50 transition-colors group">
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <CardTitle className="text-sm text-foreground flex items-center gap-2">
            <span>💼</span>
            Work Experience
          </CardTitle>
          <div className="opacity-0 group-hover:opacity-100 transition-opacity flex gap-1">
            <Button size="sm" variant="ghost" className="h-6 w-6 p-0 text-primary" onClick={addPosition}>
              +
            </Button>
            <Button size="sm" variant="ghost" className="h-6 w-6 p-0">
              ⋮
            </Button>
            <Button size="sm" variant="ghost" className="h-6 w-6 p-0 text-destructive" onClick={onDelete}>
              ×
            </Button>
          </div>
        </div>
      </CardHeader>
      <CardContent className="space-y-6">
        {data.positions?.map((position, index) => (
          <div key={index} className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-xs text-muted-foreground">Job Title</label>
                <Input defaultValue={position.title} className="mt-1 bg-input border-border" />
              </div>
              <div>
                <label className="text-xs text-muted-foreground">Company</label>
                <Input defaultValue={position.company} className="mt-1 bg-input border-border" />
              </div>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-xs text-muted-foreground">Start Date</label>
                <Input defaultValue={position.startDate} className="mt-1 bg-input border-border" />
              </div>
              <div>
                <label className="text-xs text-muted-foreground">End Date</label>
                <Input defaultValue={position.endDate} className="mt-1 bg-input border-border" />
              </div>
            </div>
            <div>
              <label className="text-xs text-muted-foreground">Description</label>
              <Textarea rows={3} defaultValue={position.description} className="mt-1 bg-input border-border" />
              <div className="mt-2 flex gap-2">
                <Button size="sm" variant="outline" className="border-primary text-primary bg-primary/5">
                  AI Improve
                </Button>
                <Button size="sm" variant="outline" className="border-border text-foreground bg-transparent">
                  Add Bullet
                </Button>
              </div>
            </div>
            {index < (data.positions?.length || 0) - 1 && <Separator />}
          </div>
        ))}
        <Button
          variant="outline"
          size="sm"
          className="w-full border-dashed border-border text-muted-foreground bg-transparent"
          onClick={addPosition}
        >
          + Add Another Position
        </Button>
      </CardContent>
    </Card>
  )
}
