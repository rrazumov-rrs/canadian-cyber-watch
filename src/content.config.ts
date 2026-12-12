import { defineCollection } from "astro:content";
import { glob } from "astro/loaders";
import { z } from "astro/zod";

const articles = defineCollection({
  loader: glob({ base: "./src/content/articles", pattern: "**/*.md" }),
  schema: z.object({
    title: z.string().min(8),
    description: z.string().min(20),
    pubDate: z.coerce.date(),
    updatedDate: z.coerce.date().optional(),
    organization: z.string(),
    province: z.string(),
    category: z.enum([
      "government",
      "healthcare",
      "critical-infrastructure",
      "telecommunications",
      "financial-services",
      "vulnerability",
      "privacy-breach",
      "ransomware",
      "service-disruption",
      "other"
    ]),
    confirmationStatus: z.enum([
      "confirmed",
      "officially-reported",
      "media-reported",
      "unverified"
    ]),
    status: z.enum(["draft", "published"]),
    sources: z.array(z.object({
      title: z.string(),
      url: z.string().url(),
      sourceType: z.enum(["official", "vendor", "research", "media", "other"])
    })).min(1),
    history: z.array(z.object({
      date: z.coerce.date(),
      note: z.string()
    })).min(1)
  })
});

export const collections = { articles };
