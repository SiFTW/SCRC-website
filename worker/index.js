/**
 * Cloudflare Worker entry point for the SCRC website (Workers with Static Assets).
 *
 * Static pages in ./dist are served directly from Cloudflare's edge without
 * invoking this Worker. Requests to /api/admin-sync are handled here using
 * the shared logic in functions/api/admin-sync.js (keeping compatibility with
 * both Cloudflare Workers and Cloudflare Pages).
 */

import { onRequestGet, onRequestPost } from '../functions/api/admin-sync.js';

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);

    if (url.pathname === '/api/admin-sync' || url.pathname === '/api/admin-sync/') {
      if (request.method === 'GET') {
        return onRequestGet({ request, env, ctx });
      }
      if (request.method === 'POST') {
        return onRequestPost({ request, env, ctx });
      }
      return new Response(JSON.stringify({ error: 'Method not allowed' }), {
        status: 405,
        headers: {
          'Content-Type': 'application/json; charset=utf-8',
          Allow: 'GET, POST',
        },
      });
    }

    if (env.ASSETS) {
      return env.ASSETS.fetch(request);
    }

    return new Response('Not Found', { status: 404 });
  },
};
