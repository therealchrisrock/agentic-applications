import { z } from "zod";
import { createTRPCRouter, publicProcedure } from "~/server/api/trpc";

// Zod schemas for template data
const BlockStylesSchema = z.object({
  fontSize: z.string().optional(),
  fontWeight: z.string().optional(),
  color: z.string().optional(),
  backgroundColor: z.string().optional(),
  padding: z.string().optional(),
  margin: z.string().optional(),
  textAlign: z.enum(['left', 'center', 'right']).optional(),
  lineHeight: z.string().optional(),
});

const BlockSchema: z.ZodSchema<any> = z.lazy(() =>
  z.object({
    id: z.string(),
    type: z.enum(['text', 'heading', 'list', 'column', 'separator']),
    content: z.union([z.string(), z.array(z.string()), z.array(BlockSchema)]),
    styles: BlockStylesSchema,
    metadata: z.record(z.any()).optional(),
  })
);

const GlobalStylesSchema = z.object({
  fontFamily: z.string(),
  primaryColor: z.string(),
  secondaryColor: z.string(),
  backgroundColor: z.string(),
  textColor: z.string(),
  headingColor: z.string(),
  pageMargins: z.string(),
  sectionSpacing: z.string(),
});

const TemplateSchema = z.object({
  id: z.string(),
  name: z.string(),
  description: z.string(),
  category: z.enum(['tech', 'creative', 'business', 'academic']),
  blocks: z.array(BlockSchema),
  globalStyles: GlobalStylesSchema,
  isPublic: z.boolean(),
  isActive: z.boolean(),
  previewImageUrl: z.string().nullable(),
  usageCount: z.number(),
  createdAt: z.date(),
  updatedAt: z.date(),
});

export const templateRouter = createTRPCRouter({
  // Get all public templates with optional filtering
  getAll: publicProcedure
    .input(z.object({
      category: z.enum(['tech', 'creative', 'business', 'academic']).optional(),
      search: z.string().optional(),
      limit: z.number().min(1).max(50).default(20),
      offset: z.number().min(0).default(0),
    }))
    .query(async ({ ctx, input }) => {
      const { category, search, limit, offset } = input;

      const where: any = {
        isPublic: true,
        isActive: true,
      };

      if (category) {
        where.category = category;
      }

      if (search) {
        where.OR = [
          { name: { contains: search, mode: 'insensitive' } },
          { description: { contains: search, mode: 'insensitive' } },
        ];
      }

      const templates = await ctx.db.resumeTemplate.findMany({
        where,
        orderBy: [
          { usageCount: 'desc' },
          { createdAt: 'desc' },
        ],
        take: limit,
        skip: offset,
      });

      return templates.map(template => ({
        ...template,
        blocks: JSON.parse(template.blocks),
        globalStyles: JSON.parse(template.globalStyles),
      }));
    }),

  // Get template by ID
  getById: publicProcedure
    .input(z.object({ id: z.string() }))
    .query(async ({ ctx, input }) => {
      const template = await ctx.db.resumeTemplate.findUnique({
        where: { id: input.id, isActive: true },
      });

      if (!template) {
        throw new Error("Template not found");
      }

      return {
        ...template,
        blocks: JSON.parse(template.blocks),
        globalStyles: JSON.parse(template.globalStyles),
      };
    }),

  // Get templates by category
  getByCategory: publicProcedure
    .input(z.object({ 
      category: z.enum(['tech', 'creative', 'business', 'academic']),
      limit: z.number().min(1).max(50).default(20),
    }))
    .query(async ({ ctx, input }) => {
      const templates = await ctx.db.resumeTemplate.findMany({
        where: {
          category: input.category,
          isPublic: true,
          isActive: true,
        },
        orderBy: [
          { usageCount: 'desc' },
          { createdAt: 'desc' },
        ],
        take: input.limit,
      });

      return templates.map(template => ({
        ...template,
        blocks: JSON.parse(template.blocks),
        globalStyles: JSON.parse(template.globalStyles),
      }));
    }),

  // Get popular templates
  getPopular: publicProcedure
    .input(z.object({ limit: z.number().min(1).max(20).default(10) }))
    .query(async ({ ctx, input }) => {
      const templates = await ctx.db.resumeTemplate.findMany({
        where: {
          isPublic: true,
          isActive: true,
        },
        orderBy: [
          { usageCount: 'desc' },
          { createdAt: 'desc' },
        ],
        take: input.limit,
      });

      return templates.map(template => ({
        ...template,
        blocks: JSON.parse(template.blocks),
        globalStyles: JSON.parse(template.globalStyles),
      }));
    }),

  // Get available categories with counts
  getCategories: publicProcedure
    .query(async ({ ctx }) => {
      const categories = await ctx.db.resumeTemplate.groupBy({
        by: ['category'],
        where: {
          isPublic: true,
          isActive: true,
        },
        _count: {
          category: true,
        },
      });

      return categories.map(category => ({
        name: category.category,
        count: category._count.category,
      }));
    }),

  // Increment usage count (called when template is used)
  incrementUsage: publicProcedure
    .input(z.object({ id: z.string() }))
    .mutation(async ({ ctx, input }) => {
      const template = await ctx.db.resumeTemplate.findUnique({
        where: { id: input.id },
      });

      if (!template) {
        throw new Error("Template not found");
      }

      await ctx.db.resumeTemplate.update({
        where: { id: input.id },
        data: {
          usageCount: template.usageCount + 1,
          updatedAt: new Date(),
        },
      });

      return { success: true };
    }),

  // Get template preview data (basic template info for cards)
  getPreview: publicProcedure
    .input(z.object({ id: z.string() }))
    .query(async ({ ctx, input }) => {
      const template = await ctx.db.resumeTemplate.findUnique({
        where: { 
          id: input.id,
          isActive: true,
        },
        select: {
          id: true,
          name: true,
          description: true,
          category: true,
          previewImageUrl: true,
          usageCount: true,
          createdAt: true,
        },
      });

      if (!template) {
        throw new Error("Template not found");
      }

      return template;
    }),

  // Search templates with full-text search
  search: publicProcedure
    .input(z.object({
      query: z.string().min(1),
      category: z.enum(['tech', 'creative', 'business', 'academic']).optional(),
      limit: z.number().min(1).max(50).default(20),
      offset: z.number().min(0).default(0),
    }))
    .query(async ({ ctx, input }) => {
      const { query, category, limit, offset } = input;

      const where: any = {
        isPublic: true,
        isActive: true,
        OR: [
          { name: { contains: query, mode: 'insensitive' } },
          { description: { contains: query, mode: 'insensitive' } },
        ],
      };

      if (category) {
        where.category = category;
      }

      const templates = await ctx.db.resumeTemplate.findMany({
        where,
        orderBy: [
          { usageCount: 'desc' },
          { createdAt: 'desc' },
        ],
        take: limit,
        skip: offset,
      });

      return templates.map(template => ({
        ...template,
        blocks: JSON.parse(template.blocks),
        globalStyles: JSON.parse(template.globalStyles),
      }));
    }),
});