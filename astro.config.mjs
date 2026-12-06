import { defineConfig } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';

// https://astro.build/config
export default defineConfig({
  site: 'https://djmarket.netlify.app', // Tu futuro dominio en Netlify
  vite: {
    plugins: [tailwindcss()],
  },
});