import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

// 1. Esquema para la colección de OFERTAS
const ofertas = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/ofertas' }),
  schema: z.object({
    titulo: z.string(),
    slug: z.string().optional(), // Si no se pone, Astro usa el nombre del archivo
    fecha: z.coerce.date(),      // Convierte texto "2026-12-05" a fecha válida
    tienda: z.string(),          // Ej: "Mercado Libre", "Audio Import", "Amazon"
    precioActual: z.number(),    // Número sin puntos ni signos: 510000
    precioAnterior: z.number().optional(), // Opcional, para tacharlo si hay rebaja
    moneda: z.string().default('ARS'),     // ARS, USD, etc.
    cuotas: z.string().optional(),         // Ej: "6 cuotas sin interés"
    categoria: z.enum(['dj', 'hifi', 'vinilos-cds', 'accesorios']),
    perfilUsuario: z.enum(['principiante', 'intermedio', 'audiogear', 'todos']).default('todos'),
    enlaceAfiliado: z.string().url(),      // Valida que sea un link web válido
    imagen: z.string(),                    // Ruta de la imagen (ej: "/images/ofertas/at-lp120x.jpg")
    destacado: z.boolean().default(false), // true si va arriba de todo
    activa: z.boolean().default(true),     // false para ocultarla si expiró
  }),
});

// 2. Esquema para la colección de GUÍAS (artículos SEO evergreen)
const guias = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/guias' }),
  schema: z.object({
    titulo: z.string(),
    descripcion: z.string(),
    fecha: z.coerce.date(),
    categoria: z.string(),
    imagen: z.string().optional(),
    autor: z.string().default('djmarket'),
  }),
});

// Exportamos las dos colecciones para que Astro las reconozca
export const collections = { ofertas, guias };