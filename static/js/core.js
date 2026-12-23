/* ========================================
   PortionBridge Core JS Utilities
   Auth state, API fetch wrapper (with auto JWT refresh),
   Toasts, Dark Mode, Formatting, Logo & Icon helpers
   ======================================== */
(function () {
  const API_BASE = '/api/v1';

  const State = {
    user: null,
    token: localStorage.getItem('pb_access_token') || null,
    unreadNotifications: 0,
    unreadMessages: 0,
    darkMode: (() => {
      try { return JSON.parse(localStorage.getItem('darkMode') || 'false'); } catch { return false; }
    })(),
    sidebarCollapsed: false,
    sidebarOpen: false,
  };

  function applyDarkMode() {
    document.documentElement.classList.toggle('dark', !!State.darkMode);
    localStorage.setItem('darkMode', JSON.stringify(!!State.darkMode));
  }
  applyDarkMode();

  function setToken(token) {
    State.token = token || null;
    if (token) localStorage.setItem('pb_access_token', token);
    else localStorage.removeItem('pb_access_token');
  }

  function escapeHtml(str) {
    if (str === null || str === undefined) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function toast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) return;
    const styles = {
      success: 'bg-emerald-50 border-emerald-200 text-emerald-900 dark:bg-emerald-950/90 dark:border-emerald-800 dark:text-emerald-100',
      error: 'bg-rose-50 border-rose-200 text-rose-900 dark:bg-rose-950/90 dark:border-rose-800 dark:text-rose-100',
      warning: 'bg-amber-50 border-amber-200 text-amber-900 dark:bg-amber-950/90 dark:border-amber-800 dark:text-amber-100',
      info: 'bg-white border-slate-200 text-slate-900 dark:bg-slate-900 dark:border-slate-700 dark:text-slate-100',
    };
    const dot = {
      success: 'bg-emerald-500', error: 'bg-rose-500', warning: 'bg-amber-500', info: 'bg-[#6d45bd]',
    };
    const el = document.createElement('div');
    el.className = `pointer-events-auto flex items-center gap-2.5 px-4 py-3 rounded-xl border shadow-lg text-sm font-medium animate-modal-in ${styles[type] || styles.info}`;
    el.innerHTML = `<span class="w-2 h-2 rounded-full shrink-0 ${dot[type] || dot.info}"></span><span class="flex-1">${escapeHtml(message)}</span>`;
    container.appendChild(el);
    setTimeout(() => {
      el.style.opacity = '0';
      el.style.transition = 'opacity 0.25s ease';
      setTimeout(() => el.remove(), 260);
    }, 3800);
  }

  async function api(path, options = {}, retried = false) {
    const headers = Object.assign({}, options.headers || {});
    const isFormData = options.body instanceof FormData;
    if (!isFormData && options.body && !headers['Content-Type']) {
      headers['Content-Type'] = 'application/json';
    }
    if (State.token) {
      headers['Authorization'] = `Bearer ${State.token}`;
    }
    const fetchOpts = Object.assign({ credentials: 'include' }, options, { headers });
    if (fetchOpts.body && !isFormData && typeof fetchOpts.body === 'object') {
      fetchOpts.body = JSON.stringify(fetchOpts.body);
    }

    const res = await fetch(`${API_BASE}${path}`, fetchOpts);
    if (res.status === 401 && !retried && !path.startsWith('/auth/login') && !path.startsWith('/auth/refresh-token')) {
      const refreshed = await tryRefresh();
      if (refreshed) return api(path, options, true);
    }

    let json = {};
    try { json = await res.json(); } catch { json = { success: false, message: 'Unexpected server response' }; }
    if (!res.ok) {
      const err = new Error(json.message || `Request failed (${res.status})`);
      err.status = res.status;
      err.code = json.code;
      throw err;
    }
    return json;
  }

  async function tryRefresh() {
    try {
      const res = await fetch(`${API_BASE}/auth/refresh-token`, { method: 'POST', credentials: 'include' });
      if (!res.ok) { setToken(null); State.user = null; return false; }
      const json = await res.json();
      if (json.data && json.data.accessToken) {
        setToken(json.data.accessToken);
        State.user = json.data.user;
        return true;
      }
    } catch {}
    return false;
  }

  async function loadCurrentUser() {
    if (!State.token) return null;
    try {
      const json = await api('/auth/me');
      State.user = json.data?.user || null;
      return State.user;
    } catch {
      State.user = null;
      setToken(null);
      return null;
    }
  }

  function logoSvg(cls = 'w-7 h-7') {
    return `<svg viewBox="0 0 100 100" class="${cls}" aria-hidden="true">
      <rect width="100" height="100" rx="20" fill="oklch(60.6% 0.25 292.717)" />
      <path d="M22 42 C22 24 34 14 50 14 C66 14 78 24 78 42" stroke="white" stroke-width="7" fill="none" stroke-linecap="round" />
      <line x1="38" y1="34" x2="38" y2="82" stroke="white" stroke-width="7" stroke-linecap="round" />
      <line x1="50" y1="34" x2="50" y2="82" stroke="white" stroke-width="7" stroke-linecap="round" />
      <line x1="62" y1="34" x2="62" y2="82" stroke="white" stroke-width="7" stroke-linecap="round" />
    </svg>`;
  }

  function avatarHtml(name, photo, cls = 'w-8 h-8 text-xs') {
    const safeName = escapeHtml(name || 'User');
    if (photo) {
      return `<img src="${escapeHtml(photo)}" alt="${safeName}" class="${cls} rounded-full object-cover shrink-0 border border-border" />`;
    }
    const initials = (name || 'U').split(' ').map(s => s[0]).join('').slice(0, 2).toUpperCase();
    return `<div class="${cls} rounded-full bg-gradient-to-br from-[#35206f] to-[#6d45bd] text-white font-bold flex items-center justify-center shrink-0">${escapeHtml(initials)}</div>`;
  }

  function statusBadge(status) {
    const map = {
      pending: 'bg-amber-100 text-amber-800 dark:bg-amber-900/40 dark:text-amber-200',
      accepted: 'bg-sky-100 text-sky-800 dark:bg-sky-900/40 dark:text-sky-200',
      scheduled: 'bg-indigo-100 text-indigo-800 dark:bg-indigo-900/40 dark:text-indigo-200',
      on_the_way: 'bg-purple-100 text-purple-800 dark:bg-purple-900/40 dark:text-purple-200',
      picked_up: 'bg-violet-100 text-violet-800 dark:bg-violet-900/40 dark:text-violet-200',
      completed: 'bg-emerald-100 text-emerald-800 dark:bg-emerald-900/40 dark:text-emerald-200',
      cancelled: 'bg-rose-100 text-rose-800 dark:bg-rose-900/40 dark:text-rose-200',
      open: 'bg-amber-100 text-amber-800 dark:bg-amber-900/40 dark:text-amber-200',
      in_progress: 'bg-sky-100 text-sky-800 dark:bg-sky-900/40 dark:text-sky-200',
      closed: 'bg-slate-200 text-slate-700 dark:bg-slate-800 dark:text-slate-300',
      resolved: 'bg-emerald-100 text-emerald-800 dark:bg-emerald-900/40 dark:text-emerald-200',
      dismissed: 'bg-slate-200 text-slate-700 dark:bg-slate-800 dark:text-slate-300',
      critical: 'bg-rose-100 text-rose-800 dark:bg-rose-900/40 dark:text-rose-200',
      high: 'bg-orange-100 text-orange-800 dark:bg-orange-900/40 dark:text-orange-200',
      medium: 'bg-amber-100 text-amber-800 dark:bg-amber-900/40 dark:text-amber-200',
      low: 'bg-emerald-100 text-emerald-800 dark:bg-emerald-900/40 dark:text-emerald-200',
    };
    const label = String(status || '').replace(/_/g, ' ');
    return `<span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-[11px] font-semibold capitalize ${map[status] || 'bg-slate-100 text-slate-700'}">${escapeHtml(label)}</span>`;
  }

  function formatDate(iso) {
    if (!iso) return '—';
    try { return new Date(iso).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' }); }
    catch { return iso; }
  }

  function timeAgo(iso) {
    if (!iso) return '';
    const diff = (Date.now() - new Date(iso).getTime()) / 1000;
    if (diff < 60) return 'just now';
    if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
    if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
    return `${Math.floor(diff / 86400)}d ago`;
  }

  function getDashboardPath(role) {
    if (role === 'admin') return '/admin/dashboard';
    if (role === 'volunteer') return '/volunteer/dashboard';
    return '/donor/dashboard';
  }

  function refreshIcons() {
    if (window.lucide && typeof window.lucide.createIcons === 'function') {
      window.lucide.createIcons();
    }
  }

  function toggleDarkMode() {
    State.darkMode = !State.darkMode;
    applyDarkMode();
    window.dispatchEvent(new CustomEvent('pb:darkmode', { detail: State.darkMode }));
  }

  window.PB = {
    State,
    api,
    setToken,
    loadCurrentUser,
    escapeHtml,
    toast,
    logoSvg,
    avatarHtml,
    statusBadge,
    formatDate,
    timeAgo,
    getDashboardPath,
    refreshIcons,
    toggleDarkMode,
    applyDarkMode,
  };
})();
