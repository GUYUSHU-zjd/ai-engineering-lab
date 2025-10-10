import { defineCollection, z } from 'astro:content';

const blogCollection = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    description: z.string(),
    date: z.coerce.date().optional(),
    pubDate: z.coerce.date().optional(),
    tags: z.array(z.string()).default([]),
    author: z.string().default('朱捷登'),
  }),
});

const projectsCollection = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    description: z.string(),
    date: z.coerce.date().optional(),
    pubDate: z.coerce.date().optional(),
    tools: z.array(z.string()).default([]),
    category: z.string().optional(),
    github_url: z.string().url().or(z.literal('')).optional(),
    githubUrl: z.string().url().or(z.literal('')).optional(),
    demo_url: z.string().url().or(z.literal('')).optional(),
    demoUrl: z.string().url().or(z.literal('')).optional(),
    image: z.string().optional(),
    featured: z.boolean().optional().default(false),
    author: z.string().optional(),
    // 新增字段：链接到仓库中的具体路径
    repo_path: z.string().optional().default(''),
    notes_path: z.string().optional().default(''),
    // 新增：项目在仓库中的类型（项目/笔记/等）
    repo_type: z.enum(['project', 'notes', 'blog']).default('project'),
  }),
});

// 新增笔记集合
const notesCollection = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    description: z.string().optional(),
    date: z.coerce.date().optional(),
    category: z.string(),
    file_path: z.string(),
    related_projects: z.array(z.string()).default([]),
    tags: z.array(z.string()).default([]),
    author: z.string().default('朱捷登'),
  }),
});

export const collections = {
  'blog': blogCollection,
  'projects': projectsCollection,
  'notes': notesCollection,
};