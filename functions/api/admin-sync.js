/**
 * Cloudflare Pages Function: /api/admin-sync
 *
 * Powers the unlisted /admin-sync dashboard so SCRC administrators can:
 *  - See live sync status (when last run finished & whether a sync/publish is running)
 *  - Trigger "Get Latest Updates" with one click
 *  - Preview every proposed publication, grant, and researcher
 *  - Check/uncheck items and click "Approve & Publish Selected Updates" (or Dismiss)
 *  ...all with zero GitHub account required!
 *
 * Required Cloudflare Pages Environment Variables:
 *  - GITHUB_TOKEN   : Fine-grained GitHub PAT for SiFTW/SCRC-website
 *                     (Repository permissions: Actions R/W, Contents R/W, Pull requests R/W)
 *  - ADMIN_PASSCODE : Shared team passcode entered once on /admin-sync
 */

const REPO = 'SiFTW/SCRC-website';
const GH_API = 'https://api.github.com';

function jsonRes(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
    },
  });
}

function timingSafeEqual(a, b) {
  const s1 = String(a || '');
  const s2 = String(b || '');
  if (s1.length !== s2.length) return false;
  let diff = 0;
  for (let i = 0; i < s1.length; i++) {
    diff |= s1.charCodeAt(i) ^ s2.charCodeAt(i);
  }
  return diff === 0;
}

function decodeBase64Utf8(b64) {
  const clean = (b64 || '').replace(/\n/g, '');
  const binary = atob(clean);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i++) {
    bytes[i] = binary.charCodeAt(i);
  }
  return new TextDecoder('utf-8').decode(bytes);
}

async function ghFetch(token, path, options = {}) {
  const res = await fetch(`${GH_API}${path}`, {
    ...options,
    headers: {
      Accept: 'application/vnd.github+json',
      Authorization: `Bearer ${token}`,
      'User-Agent': 'SCRC-Admin-Sync/1.0',
      'X-GitHub-Api-Version': '2022-11-28',
      ...(options.headers || {}),
    },
  });
  return res;
}

function checkAuth(request, env) {
  if (!env.GITHUB_TOKEN || !env.ADMIN_PASSCODE) {
    return { ok: false, configured: false };
  }
  const provided = request.headers.get('X-Admin-Passcode') || '';
  if (!provided || !timingSafeEqual(provided, env.ADMIN_PASSCODE)) {
    return { ok: false, configured: true };
  }
  return { ok: true, configured: true };
}

export async function onRequestGet({ request, env }) {
  const auth = checkAuth(request, env);
  if (!auth.configured) {
    return jsonRes({ configured: false, error: 'Admin sync environment variables not configured yet.' }, 200);
  }
  if (!auth.ok) {
    return jsonRes({ configured: true, authenticated: false, error: 'Invalid passcode.' }, 401);
  }

  const token = env.GITHUB_TOKEN;

  try {
    // Query latest workflow runs, open sync PR, and live pending-sync.json in parallel
    const [syncRunsRes, approveRunsRes, prRes, pendingFileRes] = await Promise.all([
      ghFetch(token, `/repos/${REPO}/actions/workflows/sync-publications.yml/runs?per_page=5`),
      ghFetch(token, `/repos/${REPO}/actions/workflows/approve-sync-pr.yml/runs?per_page=5`),
      ghFetch(token, `/repos/${REPO}/pulls?head=SiFTW:auto/sync-publications&state=open`),
      ghFetch(token, `/repos/${REPO}/contents/src/data/pending-sync.json?ref=main`),
    ]);

    const syncRuns = syncRunsRes.ok ? ((await syncRunsRes.json()).workflow_runs || []) : [];
    const approveRuns = approveRunsRes.ok ? ((await approveRunsRes.json()).workflow_runs || []) : [];
    const openPrs = prRes.ok ? (await prRes.json()) : [];

    let pending = null;
    if (pendingFileRes.ok) {
      const fileJson = await pendingFileRes.json();
      if (fileJson && fileJson.content) {
        pending = JSON.parse(decodeBase64Utf8(fileJson.content));
      }
    }

    const activeSync = syncRuns.find((r) => ['queued', 'in_progress', 'waiting', 'pending'].includes(r.status));
    const latestCompletedSync = syncRuns.find((r) => r.status === 'completed');
    const activeApprove = approveRuns.find((r) => ['queued', 'in_progress', 'waiting', 'pending'].includes(r.status));
    const latestApprove = approveRuns[0] || null;
    const openPr = Array.isArray(openPrs) && openPrs.length > 0 ? openPrs[0] : null;

    // Check if Cloudflare Pages posted a branch preview deployment URL on the PR
    let liveBranchPreviewUrl = pending?.previewUrl || '';
    if (openPr && !liveBranchPreviewUrl) {
      const depRes = await ghFetch(token, `/repos/${REPO}/deployments?ref=auto/sync-publications&per_page=3`);
      if (depRes.ok) {
        const deps = await depRes.json();
        if (Array.isArray(deps) && deps.length > 0) {
          const stRes = await ghFetch(token, `/repos/${REPO}/deployments/${deps[0].id}/statuses?per_page=3`);
          if (stRes.ok) {
            const statuses = await stRes.json();
            const withUrl = (statuses || []).find((s) => s.environment_url || s.target_url);
            if (withUrl) {
              liveBranchPreviewUrl = withUrl.environment_url || withUrl.target_url || '';
            }
          }
        }
      }
    }

    return jsonRes({
      configured: true,
      authenticated: true,
      isSyncing: Boolean(activeSync),
      activeSync: activeSync
        ? {
            id: activeSync.id,
            status: activeSync.status,
            startedAt: activeSync.run_started_at || activeSync.created_at,
            htmlUrl: activeSync.html_url,
          }
        : null,
      isPublishing: Boolean(activeApprove),
      activeApprove: activeApprove
        ? {
            id: activeApprove.id,
            status: activeApprove.status,
            startedAt: activeApprove.run_started_at || activeApprove.created_at,
            htmlUrl: activeApprove.html_url,
          }
        : null,
      lastCompletedSync: latestCompletedSync
        ? {
            completedAt: latestCompletedSync.updated_at,
            conclusion: latestCompletedSync.conclusion,
            htmlUrl: latestCompletedSync.html_url,
          }
        : null,
      latestApproveConclusion: latestApprove?.status === 'completed' ? latestApprove.conclusion : null,
      hasOpenPr: Boolean(openPr),
      openPr: openPr
        ? {
            number: openPr.number,
            title: openPr.title,
            url: openPr.html_url,
            updatedAt: openPr.updated_at,
            previewUrl: liveBranchPreviewUrl,
          }
        : null,
      pending,
    });
  } catch (err) {
    return jsonRes({ configured: true, authenticated: true, error: String(err) }, 500);
  }
}

export async function onRequestPost({ request, env }) {
  const auth = checkAuth(request, env);
  if (!auth.configured) {
    return jsonRes({ configured: false, error: 'Admin sync environment variables not configured yet.' }, 503);
  }
  if (!auth.ok) {
    return jsonRes({ configured: true, authenticated: false, error: 'Invalid passcode.' }, 401);
  }

  let body;
  try {
    body = await request.json();
  } catch {
    return jsonRes({ error: 'Invalid JSON request body.' }, 400);
  }

  const token = env.GITHUB_TOKEN;
  const action = String(body.action || '').trim();

  try {
    if (action === 'trigger_sync') {
      const days = String(Number(body.days) > 0 ? Number(body.days) : 45);
      const res = await ghFetch(
        token,
        `/repos/${REPO}/actions/workflows/sync-publications.yml/dispatches`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            ref: 'main',
            inputs: {
              days,
              add_members: 'true',
            },
          }),
        }
      );
      if (!res.ok) {
        const txt = await res.text();
        return jsonRes({ error: `Failed to start sync (${res.status}): ${txt}` }, 502);
      }
      return jsonRes({ ok: true, started: 'sync' });
    }

    if (action === 'approve' || action === 'dismiss') {
      const excludedDois = Array.isArray(body.excludedDois) ? body.excludedDois : [];
      const excludedGrants = Array.isArray(body.excludedGrants) ? body.excludedGrants : [];
      const excludedResearchers = Array.isArray(body.excludedResearchers) ? body.excludedResearchers : [];

      const res = await ghFetch(
        token,
        `/repos/${REPO}/actions/workflows/approve-sync-pr.yml/dispatches`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            ref: 'main',
            inputs: {
              mode: action,
              excluded_dois: JSON.stringify(excludedDois),
              excluded_grants: JSON.stringify(excludedGrants),
              excluded_researchers: JSON.stringify(excludedResearchers),
              actor: String(body.actor || 'SCRC Administrator').slice(0, 80),
            },
          }),
        }
      );
      if (!res.ok) {
        const txt = await res.text();
        return jsonRes({ error: `Failed to start ${action} (${res.status}): ${txt}` }, 502);
      }
      return jsonRes({ ok: true, started: action });
    }

    return jsonRes({ error: `Unknown action: ${action}` }, 400);
  } catch (err) {
    return jsonRes({ error: String(err) }, 500);
  }
}
