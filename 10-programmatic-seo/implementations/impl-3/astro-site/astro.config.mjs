import { defineConfig } from 'astro/config';
import tailwind from '@astrojs/tailwind';

// https://astro.build/config
export default defineConfig({
  // Static output — zero JS to client (Yandex + Google optimal)
  output: 'static',

  integrations: [tailwind()],

  site: process.env.SITE_URL || 'https://benchmarks.yourdomain.com',

  build: {
    // Generate clean URLs: /saas/marketing-roi/ (not .html)
    format: 'directory',
  },

  // Compress output HTML
  compressHTML: true,

  // DATABASE_URL is consumed server-side in getStaticPaths() — no vite define needed.
  // Astro exposes process.env vars to server-side Astro files automatically.
});
