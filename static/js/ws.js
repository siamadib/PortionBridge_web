/* ========================================
   PortionBridge Real-Time WebSocket Client
   Connects to Django Channels (/ws/app & /ws/public)
   with auto-reconnect and automatic badge polling fallback
   ======================================== */
(function () {
  let appSocket = null;
  let publicSocket = null;
  let pollTimer = null;
  const listeners = new Map();

  function emit(event, data) {
    const fns = listeners.get(event) || [];
    fns.forEach(fn => { try { fn(data); } catch (e) { console.error(e); } });
  }

  function on(event, fn) {
    if (!listeners.has(event)) listeners.set(event, []);
    listeners.get(event).push(fn);
    return () => off(event, fn);
  }

  function off(event, fn) {
    if (!listeners.has(event)) return;
    listeners.set(event, listeners.get(event).filter(f => f !== fn));
  }

  function wsBase() {
    const proto = location.protocol === 'https:' ? 'wss:' : 'ws:';
    return `${proto}//${location.host}`;
  }

  function connectPublic() {
    if (publicSocket && publicSocket.readyState <= 1) return;
    try {
      publicSocket = new WebSocket(`${wsBase()}/ws/public`);
      publicSocket.onmessage = (e) => {
        try {
          const msg = JSON.parse(e.data);
          emit(msg.event, msg.data);
        } catch {}
      };
      publicSocket.onclose = () => {
        publicSocket = null;
        setTimeout(connectPublic, 8000);
      };
    } catch {}
  }

  function connectApp() {
    if (!PB.State.token) return;
    if (appSocket && appSocket.readyState <= 1) return;
    try {
      appSocket = new WebSocket(`${wsBase()}/ws/app?token=${encodeURIComponent(PB.State.token)}`);
      appSocket.onmessage = (e) => {
        try {
          const msg = JSON.parse(e.data);
          if (msg.event === 'notification') {
            PB.State.unreadNotifications += 1;
            PB.toast(msg.data?.title ? `${msg.data.title}: ${msg.data.message || ''}` : 'New notification', 'info');
            emit('badge_update', {});
          }
          if (msg.event === 'new_message') {
            emit('badge_update', {});
          }
          emit(msg.event, msg.data);
        } catch {}
      };
      appSocket.onclose = () => {
        appSocket = null;
        if (PB.State.token) setTimeout(connectApp, 5000);
      };
    } catch {}

    startBadgePolling();
  }

  function send(event, data = {}) {
    if (appSocket && appSocket.readyState === WebSocket.OPEN) {
      appSocket.send(JSON.stringify({ event, data }));
      return true;
    }
    return false;
  }

  function disconnectApp() {
    if (appSocket) {
      try { appSocket.close(); } catch {}
      appSocket = null;
    }
    if (pollTimer) { clearInterval(pollTimer); pollTimer = null; }
  }

  async function refreshBadges() {
    if (!PB.State.token) return;
    try {
      const [n, c] = await Promise.all([
        PB.api('/notifications/unread-count'),
        PB.api('/chat/unread-count'),
      ]);
      PB.State.unreadNotifications = n.data?.count || 0;
      PB.State.unreadMessages = c.data?.count || 0;
      emit('badge_update', {});
    } catch {}
  }

  function startBadgePolling() {
    if (pollTimer) clearInterval(pollTimer);
    refreshBadges();
    pollTimer = setInterval(refreshBadges, 20000);
  }

  window.PBWS = { on, off, send, connectPublic, connectApp, disconnectApp, refreshBadges };
})();
