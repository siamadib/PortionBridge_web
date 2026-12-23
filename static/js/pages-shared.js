/* ========================================
   Shared Pages: Donation Details, Live Chat (Messages),
   Notifications, Leaderboard, Profile & Settings, Support, Disaster Relief (Leaflet GIS)
   ======================================== */
(function () {
  const STEPS = ['pending', 'accepted', 'scheduled', 'on_the_way', 'picked_up', 'completed'];

  async function renderDonationDetail(app, id) {
    app.innerHTML = PBShell.renderDashboard('Donation Details', `<div class="py-12 text-center text-sm text-text-muted">Loading...</div>`);
    try {
      const [detRes, histRes] = await Promise.all([
        PB.api(`/donations/${id}`),
        PB.api(`/donations/${id}/history`),
      ]);
      const d = detRes.data;
      const history = histRes.data || [];
      const user = PB.State.user;
      const isVol = user.role === 'volunteer' && (d.volunteer_id === user.id || d.status === 'pending');
      const isDonor = user.role === 'donor' && d.donor_id === user.id;
      const idx = STEPS.indexOf(d.status);

      const actionButtons = [];
      if (isVol && d.status === 'pending') actionButtons.push(`<button onclick="PBPagesVolunteer.accept(${d.id})" class="px-4 py-2 rounded-xl bg-[#6d45bd] text-white text-xs font-bold">Accept Pickup</button>`);
      if (isVol && d.status === 'accepted') actionButtons.push(`<button onclick="PBPagesShared.transition(${d.id},'on-the-way')" class="px-4 py-2 rounded-xl bg-purple-600 text-white text-xs font-bold">Mark On The Way</button>`);
      if (isVol && ['accepted','scheduled','on_the_way'].includes(d.status)) actionButtons.push(`<button onclick="PBPagesShared.transition(${d.id},'picked-up')" class="px-4 py-2 rounded-xl bg-violet-600 text-white text-xs font-bold">Mark Picked Up</button>`);
      if (isVol && ['on_the_way','picked_up'].includes(d.status)) actionButtons.push(`<button onclick="PBPagesShared.transition(${d.id},'completed')" class="px-4 py-2 rounded-xl bg-emerald-600 text-white text-xs font-bold">Complete Delivery</button>`);
      if (isDonor && d.status === 'pending') actionButtons.push(`<button onclick="PBPagesShared.cancelDonation(${d.id})" class="px-4 py-2 rounded-xl bg-rose-50 text-rose-600 text-xs font-bold">Cancel Donation</button>`);
      if (d.volunteer_id && (isDonor || d.volunteer_id === user.id)) actionButtons.push(`<a href="/messages?donation=${d.id}" data-link class="px-4 py-2 rounded-xl border border-dash-primary text-dash-primary text-xs font-bold">Open Live Chat</a>`);

      const html = `
        <div class="max-w-4xl mx-auto space-y-6">
          <div class="pb-card p-6">
            <div class="flex flex-wrap justify-between items-start gap-4">
              <div>
                <div class="flex items-center gap-2 mb-2">${PB.statusBadge(d.status)}<span class="text-xs font-mono uppercase text-text-muted">${PB.escapeHtml(d.category)}</span></div>
                <h2 class="font-serif text-2xl font-bold">${PB.escapeHtml(d.title)}</h2>
                <p class="text-sm text-text-muted mt-1">${d.quantity} ${PB.escapeHtml(d.unit || '')} · ${PB.escapeHtml(d.area)}</p>
              </div>
              <div class="flex flex-wrap gap-2">${actionButtons.join('')}</div>
            </div>
            ${d.image_url ? `<img src="${PB.escapeHtml(d.image_url)}" alt="${PB.escapeHtml(d.title)}" class="mt-4 w-full max-h-72 object-cover rounded-xl border border-border" />` : ''}
            <p class="mt-4 text-sm text-text-secondary">${PB.escapeHtml(d.description || 'No additional description.')}</p>
            <div class="mt-6 grid sm:grid-cols-2 gap-4 pt-4 border-t border-border text-xs">
              <div><span class="text-text-muted block">Donor</span><span class="font-bold text-sm">${PB.escapeHtml(d.donor_name)}</span></div>
              <div><span class="text-text-muted block">Assigned Volunteer</span><span class="font-bold text-sm">${PB.escapeHtml(d.volunteer_name || 'Unassigned')}</span></div>
              <div><span class="text-text-muted block">Pickup Address</span><span class="font-medium">${PB.escapeHtml(d.pickup_address || d.area)}</span></div>
              <div><span class="text-text-muted block">Posted</span><span class="font-medium">${PB.formatDate(d.created_at)}</span></div>
            </div>
          </div>

          ${idx >= 0 ? `<div class="pb-card p-6">
            <h3 class="font-bold text-sm mb-4">Delivery Progress</h3>
            <div class="flex items-center justify-between gap-2 overflow-x-auto pb-2">
              ${STEPS.map((st, i) => `
                <div class="flex-1 min-w-[90px] text-center">
                  <div class="w-7 h-7 mx-auto rounded-full flex items-center justify-center text-xs font-bold ${i <= idx ? 'bg-[#6d45bd] text-white' : 'bg-surface-hover text-text-muted'}">${i < idx ? '✓' : i + 1}</div>
                  <div class="text-[10px] mt-1.5 capitalize ${i <= idx ? 'font-bold text-dash-primary' : 'text-text-muted'}">${st.replace(/_/g, ' ')}</div>
                </div>`).join('')}
            </div>
          </div>` : ''}

          <div class="pb-card p-6">
            <h3 class="font-bold text-sm mb-3">Activity Trail</h3>
            <div class="space-y-2.5">
              ${history.map(h => `<div class="flex justify-between text-xs border-b border-border/60 pb-2 last:border-0"><span><strong>${PB.escapeHtml((h.new_status || '').replace(/_/g, ' '))}</strong> ${h.actor_name ? `by ${PB.escapeHtml(h.actor_name)}` : ''} ${h.note ? `— ${PB.escapeHtml(h.note)}` : ''}</span><span class="text-text-muted">${PB.timeAgo(h.created_at)}</span></div>`).join('') || `<p class="text-xs text-text-muted">No status updates recorded yet.</p>`}
            </div>
          </div>
        </div>`;
      app.innerHTML = PBShell.renderDashboard('Donation Details', html);
      PB.refreshIcons();
    } catch (err) {
      app.innerHTML = PBShell.renderDashboard('Donation Details', `<div class="pb-card p-6 text-rose-600 text-sm">${PB.escapeHtml(err.message)}</div>`);
    }
  }

  async function transition(id, action) {
    try {
      await PB.api(`/donations/${id}/${action}`, { method: 'PATCH', body: {} });
      PB.toast('Status updated!', 'success');
      renderDonationDetail(document.getElementById('app'), id);
    } catch (err) { PB.toast(err.message, 'error'); }
  }

  async function cancelDonation(id) {
    try {
      await PB.api(`/donations/${id}`, { method: 'DELETE' });
      PB.toast('Donation cancelled.', 'info');
      renderDonationDetail(document.getElementById('app'), id);
    } catch (err) { PB.toast(err.message, 'error'); }
  }

  async function renderMessages(app) {
    const selected = Number(new URLSearchParams(location.search).get('donation') || 0);
    const threadsRes = await PB.api('/chat/threads').catch(() => ({ data: [] }));
    const threads = threadsRes.data || [];
    const activeId = selected || (threads[0] ? threads[0].donation_id : 0);

    const html = `
      <div class="max-w-5xl mx-auto px-1 sm:px-2 space-y-6">
        <div class="rounded-2xl p-6 bg-gradient-to-r from-[#241246] via-[#35206f] to-[#6d45bd] text-white shadow-lg flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div class="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white/15 border border-white/20 text-[10px] font-mono uppercase tracking-wider mb-2"><i data-lucide="message-square" class="w-3 h-3"></i> Live WebSocket Chat</div>
            <h2 class="font-serif text-2xl font-bold">Messages</h2>
            <p class="text-xs sm:text-sm text-white/80 mt-1">Real-time private chat between donors and assigned volunteers.</p>
          </div>
          <span class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-emerald-500/20 border border-emerald-400/30 text-xs font-bold text-emerald-200 shrink-0"><span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span> Live Connected</span>
        </div>
        <div class="pb-card overflow-hidden grid md:grid-cols-12 min-h-[62vh]">
          <div class="md:col-span-4 border-r border-border flex flex-col">
            <div class="p-4 border-b border-border font-bold text-sm flex items-center justify-between"><span>Conversations</span><span class="px-2 py-0.5 rounded-full bg-dash-primary-soft text-dash-primary text-[10px]">${threads.length}</span></div>
            <div class="flex-1 overflow-y-auto divide-y divide-border">
              ${threads.map(t => `
                <a href="/messages?donation=${t.donation_id}" data-link class="block p-4 hover:bg-surface-hover/50 transition-colors ${t.donation_id === activeId ? 'bg-dash-primary-soft border-l-4 border-l-[#6d45bd]' : ''}">
                  <div class="flex justify-between items-center gap-2"><span class="font-bold text-xs truncate">${PB.escapeHtml(t.title)}</span>${t.unread_count > 0 ? `<span class="bg-rose-500 text-white text-[9px] font-bold px-1.5 py-0.5 rounded-full">${t.unread_count}</span>` : ''}</div>
                  <p class="text-[11px] text-text-muted truncate mt-1">${PB.escapeHtml(t.last_message || 'Start chatting...')}</p>
                </a>`).join('') || `<div class="p-10 text-center text-xs text-text-muted">No active donation chats yet. Chats appear once a volunteer accepts a donation.</div>`}
            </div>
          </div>
          <div class="md:col-span-8 flex flex-col">
            ${activeId ? `
              <div class="p-4 border-b border-border flex justify-between items-center bg-surface-hover/30">
                <span class="font-bold text-sm">Donation #${activeId} Live Chat</span>
                <a href="/donations/${activeId}" data-link class="text-xs font-bold text-dash-primary hover:underline">View Donation →</a>
              </div>
              <div id="chat-messages" class="flex-1 overflow-y-auto p-5 space-y-3 max-h-[48vh]"></div>
              <form id="chat-form" class="p-3.5 border-t border-border flex gap-2 bg-surface-hover/20">
                <input name="message" required placeholder="Type a message..." autocomplete="off" class="flex-1 px-4 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary" />
                <button type="submit" class="px-5 py-2.5 rounded-xl text-white text-xs font-bold shadow-sm" style="background:linear-gradient(90deg,#35206f,#6d45bd)">Send</button>
              </form>` : `<div class="flex-1 flex flex-col items-center justify-center text-sm text-text-muted p-12"><div class="w-14 h-14 rounded-2xl bg-dash-primary-soft text-dash-primary flex items-center justify-center mb-3"><i data-lucide="messages-square" class="w-6 h-6"></i></div><p class="font-bold text-text-primary">Select a conversation</p><p class="text-xs mt-1">Choose a donation thread from the left to chat in real time.</p></div>`}
          </div>
        </div>
      </div>`;
    app.innerHTML = PBShell.renderDashboard('Messages', html);
    PB.refreshIcons();

    if (!activeId) return;
    PBWS.send('join_donation', { donationId: activeId });

    function appendMsg(m) {
      const box = document.getElementById('chat-messages');
      if (!box) return;
      const mine = m.sender_id === PB.State.user.id;
      const el = document.createElement('div');
      el.className = `flex ${mine ? 'justify-end' : 'justify-start'}`;
      el.innerHTML = `<div class="max-w-[75%] px-4 py-2.5 rounded-2xl text-xs ${mine ? 'bg-[#6d45bd] text-white rounded-br-sm' : 'bg-surface-hover text-text-primary rounded-bl-sm'}">
        <div class="font-bold text-[10px] opacity-80 mb-0.5">${PB.escapeHtml(m.sender_name || '')}</div>
        <div>${PB.escapeHtml(m.message)}</div>
        <div class="text-[9px] opacity-70 mt-1 text-right">${PB.timeAgo(m.created_at)}</div>
      </div>`;
      box.appendChild(el);
      box.scrollTop = box.scrollHeight;
    }

    const msgRes = await PB.api(`/chat/${activeId}/messages`).catch(() => ({ data: [] }));
    (msgRes.data || []).forEach(appendMsg);
    PBWS.refreshBadges();

    PBWS.off('new_message', window._pbChatHandler);
    window._pbChatHandler = (m) => { if (Number(m.donation_id) === activeId) appendMsg(m); };
    PBWS.on('new_message', window._pbChatHandler);

    document.getElementById('chat-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const input = e.target.message;
      const text = input.value.trim();
      if (!text) return;
      input.value = '';
      if (!PBWS.send('send_message', { donationId: activeId, message: text })) {
        try { const r = await PB.api(`/chat/${activeId}/messages`, { method: 'POST', body: { message: text } }); appendMsg(r.data); }
        catch (err) { PB.toast(err.message, 'error'); }
      }
    });
  }

  let _notifFilter = 'all';
  async function renderNotifications(app) {
    const res = await PB.api('/notifications').catch(() => ({ data: [] }));
    const allRows = res.data || [];
    const unreadCount = allRows.filter(n => !n.is_read).length;
    const rows = _notifFilter === 'unread' ? allRows.filter(n => !n.is_read) : allRows;

    const notifIcon = (t) => {
      if (String(t).includes('accepted') || String(t).includes('completed')) return ['check-circle-2', 'bg-emerald-100 text-emerald-600 dark:bg-emerald-900/40 dark:text-emerald-300'];
      if (String(t).includes('message')) return ['message-square', 'bg-sky-100 text-sky-600 dark:bg-sky-900/40 dark:text-sky-300'];
      if (String(t).includes('announcement')) return ['megaphone', 'bg-violet-100 text-violet-600 dark:bg-violet-900/40 dark:text-violet-300'];
      if (String(t).includes('on_the_way') || String(t).includes('scheduled')) return ['truck', 'bg-amber-100 text-amber-600 dark:bg-amber-900/40 dark:text-amber-300'];
      return ['bell', 'bg-dash-primary-soft text-dash-primary'];
    };

    const html = `
      <div class="max-w-4xl mx-auto px-1 sm:px-2 space-y-6">
        <div class="rounded-2xl p-6 bg-gradient-to-r from-[#241246] via-[#35206f] to-[#6d45bd] text-white shadow-lg flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div class="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white/15 border border-white/20 text-[10px] font-mono uppercase tracking-wider mb-2"><i data-lucide="bell-ring" class="w-3 h-3"></i> Live Activity</div>
            <h2 class="font-serif text-2xl font-bold">Notifications</h2>
            <p class="text-xs sm:text-sm text-white/80 mt-1">Real-time updates for your donations, pickups, messages, and announcements.</p>
          </div>
          <div class="flex items-center gap-3 shrink-0">
            <div class="px-4 py-2.5 rounded-2xl bg-white/10 border border-white/20 text-center">
              <div class="text-xl font-extrabold tabular-nums">${unreadCount}</div>
              <div class="text-[10px] uppercase tracking-wider text-white/70">Unread</div>
            </div>
            ${unreadCount > 0 ? `<button onclick="PBPagesShared.markAllRead()" class="px-4 py-2.5 rounded-xl bg-white text-[#35206f] text-xs font-bold hover:scale-105 transition-transform shadow-sm">Mark all read</button>` : ''}
          </div>
        </div>

        <div class="flex items-center gap-2">
          <button onclick="PBPagesShared.setNotifFilter('all')" class="px-4 py-1.5 rounded-full text-xs font-bold transition-all ${_notifFilter === 'all' ? 'bg-[#35206f] text-white shadow-sm' : 'bg-surface border border-border text-text-secondary hover:bg-surface-hover'}">All (${allRows.length})</button>
          <button onclick="PBPagesShared.setNotifFilter('unread')" class="px-4 py-1.5 rounded-full text-xs font-bold transition-all ${_notifFilter === 'unread' ? 'bg-[#35206f] text-white shadow-sm' : 'bg-surface border border-border text-text-secondary hover:bg-surface-hover'}">Unread (${unreadCount})</button>
        </div>

        <div class="pb-card overflow-hidden divide-y divide-border">
          ${rows.map(n => {
            const [ic, cls] = notifIcon(n.type);
            return `
              <div class="p-4 sm:p-5 flex items-start gap-4 transition-colors ${n.is_read ? 'hover:bg-surface-hover/40' : 'bg-dash-primary-soft/35 border-l-4 border-l-[#6d45bd]'}">
                <div class="w-10 h-10 rounded-xl shrink-0 flex items-center justify-center ${cls}"><i data-lucide="${ic}" class="w-5 h-5"></i></div>
                <div class="flex-1 min-w-0">
                  <div class="flex flex-wrap items-center justify-between gap-2">
                    <span class="font-bold text-sm text-text-primary">${PB.escapeHtml(n.title)}</span>
                    <span class="text-[10px] font-mono text-text-muted">${PB.timeAgo(n.created_at)}</span>
                  </div>
                  <p class="text-xs text-text-secondary mt-1 leading-relaxed">${PB.escapeHtml(n.message)}</p>
                  ${!n.is_read ? `<button onclick="PBPagesShared.markRead(${n.id})" class="mt-2 inline-flex items-center gap-1 text-[11px] font-bold text-dash-primary hover:underline"><i data-lucide="check" class="w-3 h-3"></i> Mark as read</button>` : ''}
                </div>
              </div>`;
          }).join('') || `
            <div class="p-14 text-center">
              <div class="w-14 h-14 mx-auto rounded-2xl bg-dash-primary-soft text-dash-primary flex items-center justify-center mb-3"><i data-lucide="check-check" class="w-6 h-6"></i></div>
              <h4 class="font-bold text-sm">You're all caught up!</h4>
              <p class="text-xs text-text-muted mt-1">New notifications will appear here instantly in real time.</p>
            </div>`}
        </div>
      </div>`;
    app.innerHTML = PBShell.renderDashboard('Notifications', html);
    PB.refreshIcons();
  }

  function setNotifFilter(f) { _notifFilter = f; renderNotifications(document.getElementById('app')); }
  async function markRead(id) { await PB.api(`/notifications/${id}/read`, { method: 'PATCH' }); PBWS.refreshBadges(); renderNotifications(document.getElementById('app')); }
  async function markAllRead() { await PB.api('/notifications/read-all', { method: 'PATCH' }); PBWS.refreshBadges(); renderNotifications(document.getElementById('app')); }

  let _lbRole = 'volunteer';
  async function renderLeaderboard(app) {
    const res = await PB.api(`/leaderboard?role=${_lbRole}`).catch(() => ({ data: [] }));
    const rows = res.data || [];
    const top3 = rows.slice(0, 3);
    const medalStyle = [
      'from-amber-400 to-yellow-500 text-amber-950 ring-amber-300',
      'from-slate-300 to-slate-400 text-slate-900 ring-slate-200',
      'from-orange-400 to-amber-600 text-white ring-orange-300',
    ];

    const html = `
      <div class="max-w-5xl mx-auto px-1 sm:px-2 space-y-6">
        <div class="rounded-2xl p-6 md:p-7 bg-gradient-to-r from-[#241246] via-[#35206f] to-[#6d45bd] text-white shadow-lg flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div class="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white/15 border border-white/20 text-[10px] font-mono uppercase tracking-wider mb-2"><i data-lucide="trophy" class="w-3 h-3"></i> Community Champions</div>
            <h2 class="font-serif text-2xl font-bold">Impact Leaderboard</h2>
            <p class="text-xs sm:text-sm text-white/80 mt-1">Celebrating the top donors and volunteers bridging meals and hope every day.</p>
          </div>
          <div class="flex bg-white/10 p-1 rounded-xl border border-white/20 shrink-0">
            <button onclick="PBPagesShared.setLbRole('volunteer')" class="px-4 py-1.5 rounded-lg text-xs font-bold transition-all ${_lbRole === 'volunteer' ? 'bg-white text-[#35206f] shadow-sm' : 'text-white/80 hover:text-white'}">Volunteers</button>
            <button onclick="PBPagesShared.setLbRole('donor')" class="px-4 py-1.5 rounded-lg text-xs font-bold transition-all ${_lbRole === 'donor' ? 'bg-white text-[#35206f] shadow-sm' : 'text-white/80 hover:text-white'}">Donors</button>
          </div>
        </div>

        ${top3.length ? `
          <div class="grid sm:grid-cols-3 gap-4">
            ${top3.map((r, i) => `
              <div class="pb-card p-6 text-center pb-hover-lift relative overflow-hidden ${i === 0 ? 'ring-2 ring-amber-400/50' : ''}">
                <div class="inline-flex items-center justify-center w-8 h-8 rounded-full bg-gradient-to-br ${medalStyle[i]} font-extrabold text-xs shadow-md ring-2 mb-3">#${i + 1}</div>
                <div class="flex justify-center mb-3">${PB.avatarHtml(r.name, r.profile_photo, 'w-16 h-16 text-lg ring-4 ring-dash-primary-soft')}</div>
                <h3 class="font-bold text-sm text-text-primary truncate">${PB.escapeHtml(r.name)}</h3>
                <p class="text-xs text-text-muted truncate">${PB.escapeHtml(r.area || 'Dhaka')}</p>
                <div class="mt-4 pt-3 border-t border-border flex items-center justify-center gap-3 text-xs">
                  ${_lbRole === 'volunteer'
                    ? `<span class="font-bold text-dash-primary">${r.completed_missions || 0} deliveries</span><span class="text-amber-500 font-semibold">★ ${Number(r.avg_rating || 0).toFixed(1)}</span>`
                    : `<span class="font-bold text-dash-primary">${r.total_units || 0} units</span><span class="text-text-muted">${r.total_donations || 0} posts</span>`}
                </div>
              </div>`).join('')}
          </div>` : ''}

        <div class="pb-card overflow-hidden">
          <div class="px-5 py-4 border-b border-border flex items-center justify-between">
            <h3 class="font-bold text-sm">Full Rankings (${rows.length})</h3>
            <span class="text-[11px] font-mono text-text-muted uppercase">${_lbRole}s</span>
          </div>
          <div class="divide-y divide-border">
            ${rows.map((r, i) => `
              <div class="px-5 py-3.5 flex items-center justify-between hover:bg-surface-hover/50 transition-colors">
                <div class="flex items-center gap-3.5 min-w-0">
                  <span class="w-8 h-8 rounded-full text-xs font-bold flex items-center justify-center shrink-0 ${i < 3 ? 'bg-[#35206f] text-white' : 'bg-surface-hover text-text-secondary'}">#${i + 1}</span>
                  ${PB.avatarHtml(r.name, r.profile_photo, 'w-10 h-10 text-xs')}
                  <div class="min-w-0">
                    <div class="font-bold text-sm truncate">${PB.escapeHtml(r.name)}</div>
                    <div class="text-xs text-text-muted truncate">${PB.escapeHtml(r.area || 'Dhaka')}</div>
                  </div>
                </div>
                <div class="text-right text-xs shrink-0">
                  ${_lbRole === 'volunteer'
                    ? `<div class="font-bold text-dash-primary">${r.completed_missions || 0} completed</div><div class="text-amber-500 font-semibold">★ ${Number(r.avg_rating || 0).toFixed(1)}</div>`
                    : `<div class="font-bold text-dash-primary">${r.total_units || 0} units donated</div><div class="text-text-muted">${r.total_donations || 0} donations</div>`}
                </div>
              </div>`).join('') || `<div class="p-12 text-center text-sm text-text-muted">No leaderboard entries yet.</div>`}
          </div>
        </div>
      </div>`;
    app.innerHTML = PBShell.renderDashboard('Leaderboard', html);
    PB.refreshIcons();
  }

  function setLbRole(role) { _lbRole = role; renderLeaderboard(document.getElementById('app')); }

  async function renderProfile(app) {
    const u = PB.State.user;
    const html = `
      <div class="max-w-4xl mx-auto px-1 sm:px-2 space-y-6">
        <!-- Cover + Avatar Card -->
        <div class="pb-card overflow-hidden">
          <div class="h-28 sm:h-32 bg-gradient-to-r from-[#241246] via-[#4d2899] to-[#6d45bd] relative">
            <div class="absolute inset-0 opacity-20" style="background-image:radial-gradient(white 1px,transparent 1px); background-size:20px 20px;"></div>
          </div>
          <div class="px-6 pb-6 -mt-12 flex flex-col sm:flex-row sm:items-end justify-between gap-4 relative z-10">
            <div class="flex flex-col sm:flex-row sm:items-end gap-4">
              <div class="relative w-24 h-24 rounded-full ring-4 ring-surface shadow-xl overflow-hidden bg-surface shrink-0" id="profile-avatar-box">
                ${PB.avatarHtml(u.name, u.profile_photo, 'w-24 h-24 text-2xl')}
              </div>
              <div class="pb-1">
                <h2 class="font-serif text-2xl font-bold text-text-primary">${PB.escapeHtml(u.name)}</h2>
                <p class="text-xs text-text-muted flex items-center gap-2 mt-0.5">
                  <span class="px-2 py-0.5 rounded-full bg-dash-primary-soft text-dash-primary font-bold capitalize">${PB.escapeHtml(u.role)}</span>
                  <span>${PB.escapeHtml(u.email)}</span>
                </p>
              </div>
            </div>
            <div class="flex flex-wrap items-center gap-2">
              <label for="profile-photo-input" class="cursor-pointer inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-[#6d45bd] hover:bg-[#5b33a8] text-white text-xs font-bold shadow-sm transition-colors">
                <i data-lucide="camera" class="w-3.5 h-3.5"></i> ${u.profile_photo ? 'Change Photo' : 'Add Photo'}
              </label>
              <input id="profile-photo-input" type="file" accept="image/jpeg,image/png,image/webp,image/gif" class="hidden" />
              ${u.profile_photo ? `<button type="button" onclick="PBPagesShared.removeProfilePhoto()" class="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-rose-200 dark:border-rose-800 text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/40 text-xs font-bold transition-colors"><i data-lucide="trash-2" class="w-3.5 h-3.5"></i> Remove</button>` : ''}
            </div>
          </div>
        </div>

        <div class="grid lg:grid-cols-12 gap-6 items-start">
          <!-- Edit Profile -->
          <div class="lg:col-span-7 pb-card p-6">
            <div class="flex items-center gap-2.5 mb-5">
              <div class="w-9 h-9 rounded-xl bg-dash-primary-soft text-dash-primary flex items-center justify-center"><i data-lucide="user-cog" class="w-4 h-4"></i></div>
              <div>
                <h3 class="font-bold text-sm">Personal Information</h3>
                <p class="text-[11px] text-text-muted">Update your contact details and zone</p>
              </div>
            </div>
            <form id="profile-form" class="space-y-4">
              <div class="grid sm:grid-cols-2 gap-4">
                <div><label class="text-[11px] font-bold uppercase tracking-wider text-text-secondary block mb-1">Full Name</label><input name="name" value="${PB.escapeHtml(u.name)}" class="w-full px-3.5 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary focus:ring-2 focus:ring-dash-primary/15" /></div>
                <div><label class="text-[11px] font-bold uppercase tracking-wider text-text-secondary block mb-1">Phone</label><input name="phone" value="${PB.escapeHtml(u.phone || '')}" placeholder="01XXXXXXXXX" class="w-full px-3.5 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary focus:ring-2 focus:ring-dash-primary/15" /></div>
              </div>
              <div><label class="text-[11px] font-bold uppercase tracking-wider text-text-secondary block mb-1">Area / Address</label><input name="area" value="${PB.escapeHtml(u.area || u.address || '')}" placeholder="e.g. Dhanmondi, Dhaka" class="w-full px-3.5 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary focus:ring-2 focus:ring-dash-primary/15" /></div>
              ${u.role === 'volunteer' ? `<div><label class="text-[11px] font-bold uppercase tracking-wider text-text-secondary block mb-1">Bio</label><textarea name="bio" rows="3" class="w-full px-3.5 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary">${PB.escapeHtml(u.bio || '')}</textarea></div>` : ''}
              <button type="submit" class="px-6 py-2.5 rounded-xl text-white text-xs font-bold shadow-md hover:opacity-95 inline-flex items-center gap-2" style="background:linear-gradient(90deg,#35206f,#6d45bd)"><i data-lucide="save" class="w-4 h-4"></i> Save Changes</button>
            </form>
          </div>

          <!-- Security / Password -->
          <div class="lg:col-span-5 pb-card p-6">
            <div class="flex items-center gap-2.5 mb-5">
              <div class="w-9 h-9 rounded-xl bg-amber-100 text-amber-600 dark:bg-amber-900/40 dark:text-amber-300 flex items-center justify-center"><i data-lucide="lock-keyhole" class="w-4 h-4"></i></div>
              <div>
                <h3 class="font-bold text-sm">Security</h3>
                <p class="text-[11px] text-text-muted">Update your account password</p>
              </div>
            </div>
            <form id="pw-form" class="space-y-3.5">
              <div><label class="text-[11px] font-bold uppercase tracking-wider text-text-secondary block mb-1">Current Password</label><input name="current_password" type="password" required placeholder="••••••••" class="w-full px-3.5 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary" /></div>
              <div><label class="text-[11px] font-bold uppercase tracking-wider text-text-secondary block mb-1">New Password</label><input name="new_password" type="password" required minlength="6" placeholder="Min 6 characters" class="w-full px-3.5 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary" /></div>
              <button type="submit" class="w-full py-2.5 rounded-xl border-2 border-border hover:border-dash-primary text-xs font-bold hover:text-dash-primary transition-colors">Update Password</button>
            </form>
          </div>
        </div>
      </div>`;
    app.innerHTML = PBShell.renderDashboard('Profile', html);
    PB.refreshIcons();

    const photoInput = document.getElementById('profile-photo-input');
    if (photoInput) {
      photoInput.addEventListener('change', async () => {
        const file = photoInput.files[0];
        if (!file) return;
        try {
          const fd = new FormData();
          fd.append('image', file);
          const upRes = await PB.api('/uploads/profile', { method: 'POST', body: fd });
          const url = upRes.data?.url;
          if (!url) throw new Error('Upload failed');
          const res = await PB.api('/profile', { method: 'PATCH', body: { profile_photo: url } });
          PB.State.user = { ...PB.State.user, ...res.data.user };
          PB.toast('Profile picture updated!', 'success');
          renderProfile(app);
        } catch (err) { PB.toast(err.message, 'error'); }
      });
    }

    document.getElementById('profile-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      try {
        const res = await PB.api('/profile', { method: 'PATCH', body: Object.fromEntries(new FormData(e.target).entries()) });
        PB.State.user = { ...PB.State.user, ...res.data.user };
        PB.toast('Profile updated!', 'success');
        renderProfile(app);
      } catch (err) { PB.toast(err.message, 'error'); }
    });
    document.getElementById('pw-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      try { await PB.api('/profile/password', { method: 'POST', body: Object.fromEntries(new FormData(e.target).entries()) }); PB.toast('Password changed!', 'success'); e.target.reset(); }
      catch (err) { PB.toast(err.message, 'error'); }
    });
  }

  async function removeProfilePhoto() {
    try {
      const res = await PB.api('/profile', { method: 'PATCH', body: { profile_photo: null } });
      PB.State.user = { ...PB.State.user, ...res.data.user, profile_photo: null };
      PB.toast('Profile picture removed.', 'info');
      renderProfile(document.getElementById('app'));
    } catch (err) { PB.toast(err.message, 'error'); }
  }

  async function renderSupport(app) {
    const res = await PB.api('/support/tickets').catch(() => ({ data: [] }));
    const rows = res.data || [];
    const html = `
      <div class="max-w-5xl mx-auto px-1 sm:px-2 space-y-6">
        <div class="rounded-2xl p-6 md:p-7 bg-gradient-to-r from-[#241246] via-[#35206f] to-[#6d45bd] text-white shadow-lg flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div class="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white/15 border border-white/20 text-[10px] font-mono uppercase tracking-wider mb-2"><i data-lucide="headset" class="w-3 h-3"></i> Help Center</div>
            <h2 class="font-serif text-2xl font-bold">Support Desk</h2>
            <p class="text-xs sm:text-sm text-white/80 mt-1">Need help with a donation, pickup, or your account? Send us a ticket anytime.</p>
          </div>
          <div class="px-4 py-3 rounded-2xl bg-white/10 border border-white/20 text-center shrink-0">
            <div class="text-2xl font-extrabold tabular-nums">${rows.length}</div>
            <div class="text-[10px] uppercase tracking-wider text-white/70">My Tickets</div>
          </div>
        </div>

        <div class="grid lg:grid-cols-12 gap-6 items-start">
          <div class="lg:col-span-5 pb-card p-6 border-t-4 border-t-[#6d45bd]">
            <div class="flex items-center gap-2.5 mb-4">
              <div class="w-9 h-9 rounded-xl bg-dash-primary-soft text-dash-primary flex items-center justify-center"><i data-lucide="send" class="w-4 h-4"></i></div>
              <div>
                <h3 class="font-bold text-sm">Open a Support Ticket</h3>
                <p class="text-[11px] text-text-muted">Our admin team usually responds quickly</p>
              </div>
            </div>
            <form id="ticket-form" class="space-y-3.5">
              <div>
                <label class="block text-[11px] font-bold uppercase tracking-wider text-text-secondary mb-1">Category</label>
                <select name="category" class="w-full px-3.5 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary">
                  <option value="donation">Donation Issue</option>
                  <option value="pickup">Pickup &amp; Volunteer</option>
                  <option value="account">Account Help</option>
                  <option value="technical">Technical Bug</option>
                  <option value="safety">Safety Concern</option>
                  <option value="feedback">Feedback</option>
                  <option value="other">Other</option>
                </select>
              </div>
              <div>
                <label class="block text-[11px] font-bold uppercase tracking-wider text-text-secondary mb-1">Subject</label>
                <input name="subject" required placeholder="Brief summary of your issue" class="w-full px-3.5 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary focus:ring-2 focus:ring-dash-primary/15" />
              </div>
              <div>
                <label class="block text-[11px] font-bold uppercase tracking-wider text-text-secondary mb-1">Message</label>
                <textarea name="message" rows="4" required placeholder="Describe your issue or question in detail..." class="w-full px-3.5 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary focus:ring-2 focus:ring-dash-primary/15"></textarea>
              </div>
              <button type="submit" class="w-full py-2.5 rounded-xl text-white text-xs font-bold shadow-md hover:opacity-95 inline-flex items-center justify-center gap-2" style="background:linear-gradient(90deg,#35206f,#6d45bd)"><i data-lucide="life-buoy" class="w-4 h-4"></i> Submit Ticket</button>
            </form>
          </div>

          <div class="lg:col-span-7 pb-card overflow-hidden">
            <div class="px-5 py-4 border-b border-border flex items-center justify-between">
              <h3 class="font-bold text-sm">Ticket History</h3>
              <span class="text-[11px] text-text-muted">${rows.length} total</span>
            </div>
            <div class="divide-y divide-border">
              ${rows.map(t => `
                <div class="p-4 sm:p-5 flex items-center justify-between gap-4 hover:bg-surface-hover/40 transition-colors">
                  <div class="flex items-start gap-3 min-w-0">
                    <div class="w-9 h-9 rounded-xl bg-dash-primary-soft text-dash-primary flex items-center justify-center shrink-0"><i data-lucide="ticket" class="w-4 h-4"></i></div>
                    <div class="min-w-0">
                      <div class="font-bold text-sm truncate">${PB.escapeHtml(t.subject)}</div>
                      <div class="text-xs text-text-muted mt-0.5 capitalize">${PB.escapeHtml(t.category || 'general')} · ${PB.formatDate(t.created_at)}</div>
                    </div>
                  </div>
                  ${PB.statusBadge(t.status)}
                </div>`).join('') || `
                <div class="p-14 text-center">
                  <div class="w-14 h-14 mx-auto rounded-2xl bg-dash-primary-soft text-dash-primary flex items-center justify-center mb-3"><i data-lucide="inbox" class="w-6 h-6"></i></div>
                  <h4 class="font-bold text-sm">No tickets submitted yet</h4>
                  <p class="text-xs text-text-muted mt-1">Everything looks smooth! Use the form if you ever need assistance.</p>
                </div>`}
            </div>
          </div>
        </div>
      </div>`;
    app.innerHTML = PBShell.renderDashboard('Support', html);
    PB.refreshIcons();
    document.getElementById('ticket-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      try { await PB.api('/support/tickets', { method: 'POST', body: Object.fromEntries(new FormData(e.target).entries()) }); PB.toast('Support ticket submitted!', 'success'); renderSupport(app); }
      catch (err) { PB.toast(err.message, 'error'); }
    });
  }

  async function renderRelief(app) {
    const res = await PB.api('/relief/incidents').catch(() => ({ data: [] }));
    const incidents = res.data || [];
    const body = `
      <div class="max-w-6xl mx-auto px-1 sm:px-2 space-y-6">
        <div class="rounded-2xl p-6 md:p-7 bg-gradient-to-r from-[#241246] via-[#35206f] to-[#6d45bd] text-white shadow-lg flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div class="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white/15 border border-white/20 text-[10px] font-mono uppercase tracking-wider mb-2"><i data-lucide="siren" class="w-3 h-3"></i> Live GIS Map</div>
            <h2 class="font-serif text-2xl font-bold">Disaster Relief &amp; Emergency Aid</h2>
            <p class="text-xs sm:text-sm text-white/80 mt-1">Monitor active incidents across Bangladesh and coordinate relief supplies.</p>
          </div>
          <div class="px-4 py-2.5 rounded-2xl bg-white/10 border border-white/20 text-center shrink-0">
            <div class="text-xl font-extrabold tabular-nums">${incidents.length}</div>
            <div class="text-[10px] uppercase text-white/70">Incidents</div>
          </div>
        </div>
        <div class="pb-card p-2.5 h-[400px] shadow-md" id="relief-map"></div>
        <div class="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
          ${incidents.map(inc => `
            <div class="pb-card p-5 pb-hover-lift">
              <div class="flex justify-between items-start gap-2 mb-2.5"><span class="px-2 py-0.5 rounded-md bg-dash-primary-soft text-dash-primary text-[10px] font-bold uppercase">${PB.escapeHtml(inc.incident_type || 'incident')}</span>${PB.statusBadge(inc.severity)}</div>
              <h3 class="font-bold text-sm">${PB.escapeHtml(inc.title)}</h3>
              <p class="text-xs text-text-muted mt-1 flex items-center gap-1"><i data-lucide="map-pin" class="w-3.5 h-3.5"></i> ${PB.escapeHtml(inc.district)} · ${PB.escapeHtml(inc.status)}</p>
              <p class="text-xs text-text-secondary mt-2 leading-relaxed">${PB.escapeHtml(inc.description || '')}</p>
            </div>`).join('') || `<div class="pb-card p-14 text-center md:col-span-3"><div class="w-14 h-14 mx-auto rounded-2xl bg-emerald-50 text-emerald-600 flex items-center justify-center mb-3"><i data-lucide="shield-check" class="w-6 h-6"></i></div><h4 class="font-bold text-sm">No active disaster incidents</h4><p class="text-xs text-text-muted mt-1">All monitored districts are currently clear. Stay safe!</p></div>`}
        </div>
      </div>`;

    app.innerHTML = PB.State.user
      ? PBShell.renderDashboard('Disaster Relief', body)
      : `<div class="min-h-screen bg-page">${PBShell.publicNavbar()}<main class="pt-24 pb-16 px-6 max-w-6xl mx-auto">${body}</main>${PBShell.publicFooter()}</div>`;
    PB.refreshIcons();

    if (window.L && document.getElementById('relief-map')) {
      const map = L.map('relief-map').setView([23.685, 90.3563], 7);
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '© OpenStreetMap' }).addTo(map);
      incidents.forEach(inc => {
        if (inc.latitude && inc.longitude) {
          L.circleMarker([Number(inc.latitude), Number(inc.longitude)], {
            radius: inc.severity === 'critical' ? 12 : 8,
            color: inc.severity === 'critical' ? '#ef4444' : '#6d45bd',
            fillOpacity: 0.75,
          }).addTo(map).bindPopup(`<strong>${PB.escapeHtml(inc.title)}</strong><br/>${PB.escapeHtml(inc.district)} (${PB.escapeHtml(inc.severity)})`);
        }
      });
    }
  }

  window.PBPagesShared = { renderDonationDetail, transition, cancelDonation, renderMessages, renderNotifications, setNotifFilter, markRead, markAllRead, renderLeaderboard, setLbRole, renderProfile, removeProfilePhoto, renderSupport, renderRelief };
})();
