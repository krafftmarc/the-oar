import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

// Read the Markdown the Python pipeline writes, straight from ../digests and
// ../stories (Astro 5 content layer -- files live outside the site project).
const digests = defineCollection({
  loader: glob({ pattern: 'digest_*.md', base: '../digests' }), // excludes latest.md
  schema: z.object({
    title: z.string(),
    date: z.string(),
    items: z.number().optional(),
    flagged: z.number().optional(),
  }),
});

const stories = defineCollection({
  loader: glob({ pattern: '*.md', base: '../stories' }),
  schema: z.object({
    title: z.string(),
    date: z.string(),
    source: z.string().optional(),
    url: z.string().optional(),
  }),
});

// Your own authored posts (written with author.py; you write, Claude assists).
const posts = defineCollection({
  loader: glob({ pattern: '*.md', base: '../posts' }),
  schema: z.object({
    title: z.string(),
    date: z.string(),
    draft: z.boolean().default(false),
  }),
});

export const collections = { digests, stories, posts };
