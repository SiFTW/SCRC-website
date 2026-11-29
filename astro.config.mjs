import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

export default defineConfig({
  site: 'https://sussexcancer.org',
  output: 'static',
  integrations: [
    sitemap({
      filter: (page) =>
        !page.includes('/newsletter-digest') &&
        !page.includes('/admin-guide') &&
        !page.includes('/admin-sync'),
    }),
  ],
  build: {
    format: 'directory',
  },
});
