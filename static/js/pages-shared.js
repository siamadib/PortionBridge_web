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
      <div class="pb-card overflow-hidden grid md:grid-cols-12 min-h-[70vh]">
        <div class="md:col-span-4 border-r border-border flex flex-col">
          <div class="p-4 border-b border-border font-bold text-sm">Conversations (${threads.length})</div>
          <div class="flex-1 overflow-y-auto divide-y divide-border">
            ${threads.map(t => `
              <a href="/messages?donation=${t.donation_id}" data-link class="block p-4 hover:bg-surface-hover/50 ${t.donation_id === activeId ? 'bg-dash-primary-soft' : ''}">
                <div class="flex justify-between items-center"><span class="font-bold text-xs truncate">${PB.escapeHtml(t.title)}</span>${t.unread_count > 0 ? `<span class="bg-rose-500 text-white text-[9px] font-bold px-1.5 py-0.5 rounded-full">${t.unread_count}</span>` : ''}</div>
                <p class="text-[11px] text-text-muted truncate mt-1">${PB.escapeHtml(t.last_message || 'Start chatting...')}</p>
              </a>`).join('') || `<div class="p-8 text-center text-xs text-text-muted">No active donation chats yet. Chats appear once a volunteer accepts a donation.</div>`}
          </div>
        </div>
        <div class="md:col-span-8 flex flex-col">
          ${activeId ? `
            <div class="p-4 border-b border-border flex justify-between items-center">
              <span class="font-bold text-sm">Donation #${activeId} Live Chat</span>
              <span class="text-[10px] font-mono text-emerald-600 flex items-center gap-1"><span class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span> Live</span>
            </div>
            <div id="chat-messages" class="flex-1 overflow-y-auto p-4 space-y-3 max-h-[52vh]"></div>
            <form id="chat-form" class="p-3 border-t border-border flex gap-2">
              <input name="message" required placeholder="Type a message..." autocomplete="off" class="flex-1 px-4 py-2 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary" />
              <button type="submit" class="px-5 py-2 rounded-xl bg-[#6d45bd] text-white text-xs font-bold">Send</button>
            </form>` : `<div class="flex-1 flex items-center justify-center text-sm text-text-muted p-8">Select a conversation to start messaging.</div>`}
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

  async function renderNotifications(app) {
    const res = await PB.api('/notifications').catch(() => ({ data: [] }));
    const rows = res.data || [];
    const html = `
      <div class="max-w-3xl pb-card overflow-hidden">
        <div class="px-5 py-4 border-b border-border flex justify-between items-center">
          <h3 class="font-bold text-sm">Notifications (${rows.length})</h3>
          <button onclick="PBPagesShared.markAllRead()" class="text-xs font-semibold text-dash-primary hover:underline">Mark all as read</button>
        </div>
        <div class="divide-y divide-border">
          ${rows.map(n => `
            <div class="p-4 flex justify-between items-start gap-3 ${n.is_read ? '' : 'bg-dash-primary-soft/40'}">
              <div><div class="font-bold text-sm">${PB.escapeHtml(n.title)}</div><p class="text-xs text-text-secondary mt-0.5">${PB.escapeHtml(n.message)}</p><p class="text-[10px] text-text-muted mt-1">${PB.timeAgo(n.created_at)}</p></div>
              ${!n.is_read ? `<button onclick="PBPagesShared.markRead(${n.id})" class="text-[11px] font-semibold text-dash-primary shrink-0">Read</button>` : ''}
            </div>`).join('') || `<div class="p-10 text-center text-sm text-text-muted">You're all caught up!</div>`}
        </div>
      </div>`;
    app.innerHTML = PBShell.renderDashboard('Notifications', html);
    PB.refreshIcons();
  }

  async function markRead(id) { await PB.api(`/notifications/${id}/read`, { method: 'PATCH' }); PBWS.refreshBadges(); renderNotifications(document.getElementById('app')); }
  async function markAllRead() { await PB.api('/notifications/read-all', { method: 'PATCH' }); PBWS.refreshBadges(); renderNotifications(document.getElementById('app')); }

  async function renderLeaderboard(app) {
    const res = await PB.api('/leaderboard?role=volunteer').catch(() => ({ data: [] }));
    const rows = res.data || [];
    const html = `<div class="max-w-3xl pb-card overflow-hidden">
      <div class="px-5 py-4 border-b border-border font-bold text-sm">🏆 Top Volunteers</div>
      <div class="divide-y divide-border">${rows.map((r, i) => `
        <div class="p-4 flex justify-between items-center">
          <div class="flex items-center gap-3"><span class="w-7 h-7 rounded-full text-xs font-bold flex items-center justify-center ${i < 3 ? 'bg-[#35206f] text-white' : 'bg-surface-hover text-text-secondary'}">#${i + 1}</span>${PB.avatarHtml(r.name, r.profile_photo, 'w-9 h-9 text-xs')}<div><div class="font-bold text-sm">${PB.escapeHtml(r.name)}</div><div class="text-xs text-text-muted">${PB.escapeHtml(r.area || 'Dhaka')}</div></div></div>
          <div class="text-right text-xs"><div class="font-bold text-dash-primary">${r.completed_missions || 0} completed</div><div class="text-amber-500">★ ${Number(r.avg_rating || 0).toFixed(1)}</div></div>
        </div>`).join('') || `<div class="p-10 text-center text-sm text-text-muted">No leaderboard entries yet.</div>`}</div>
    </div>`;
    app.innerHTML = PBShell.renderDashboard('Leaderboard', html);
    PB.refreshIcons();
  }

  async function renderProfile(app) {
    const u = PB.State.user;
    const html = `
      <div class="max-w-2xl space-y-6">
        <div class="pb-card p-6">
          <div class="flex items-center gap-4 mb-5">${PB.avatarHtml(u.name, u.profile_photo, 'w-14 h-14 text-lg')}<div><h2 class="font-serif text-xl font-bold">${PB.escapeHtml(u.name)}</h2><p class="text-xs text-text-muted capitalize">${PB.escapeHtml(u.role)} · ${PB.escapeHtml(u.email)}</p></div></div>
          <form id="profile-form" class="space-y-3">
            <div class="grid sm:grid-cols-2 gap-3">
              <div><label class="text-xs font-bold block mb-1">Full Name</label><input name="name" value="${PB.escapeHtml(u.name)}" class="w-full px-3.5 py-2 rounded-xl bg-page border border-border text-sm" /></div>
              <div><label class="text-xs font-bold block mb-1">Phone</label><input name="phone" value="${PB.escapeHtml(u.phone || '')}" class="w-full px-3.5 py-2 rounded-xl bg-page border border-border text-sm" /></div>
            </div>
            <div><label class="text-xs font-bold block mb-1">Area / Zone</label><input name="area" value="${PB.escapeHtml(u.area || '')}" class="w-full px-3.5 py-2 rounded-xl bg-page border border-border text-sm" /></div>
            <div><label class="text-xs font-bold block mb-1">Bio</label><textarea name="bio" rows="2" class="w-full px-3.5 py-2 rounded-xl bg-page border border-border text-sm">${PB.escapeHtml(u.bio || '')}</textarea></div>
            <button type="submit" class="px-5 py-2.5 rounded-xl bg-[#6d45bd] text-white text-xs font-bold">Save Profile</button>
          </form>
        </div>
        <div class="pb-card p-6">
          <h3 class="font-bold text-sm mb-3">Change Password</h3>
          <form id="pw-form" class="space-y-3">
            <input name="current_password" type="password" required placeholder="Current password" class="w-full px-3.5 py-2 rounded-xl bg-page border border-border text-sm" />
            <input name="new_password" type="password" required minlength="6" placeholder="New password (min 6 chars)" class="w-full px-3.5 py-2 rounded-xl bg-page border border-border text-sm" />
            <button type="submit" class="px-5 py-2.5 rounded-xl border border-border text-xs font-bold hover:bg-surface-hover">Update Password</button>
          </form>
        </div>
      </div>`;
    app.innerHTML = PBShell.renderDashboard('Profile', html);
    PB.refreshIcons();

    document.getElementById('profile-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      try {
        const res = await PB.api('/profile', { method: 'PATCH', body: Object.fromEntries(new FormData(e.target).entries()) });
        PB.State.user = { ...PB.State.user, ...res.data.user };
        PB.toast('Profile updated!', 'success');
      } catch (err) { PB.toast(err.message, 'error'); }
    });
    document.getElementById('pw-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      try { await PB.api('/profile/password', { method: 'POST', body: Object.fromEntries(new FormData(e.target).entries()) }); PB.toast('Password changed!', 'success'); e.target.reset(); }
      catch (err) { PB.toast(err.message, 'error'); }
    });
  }

  async function renderSupport(app) {
    const res = await PB.api('/support/tickets').catch(() => ({ data: [] }));
    const rows = res.data || [];
    const html = `
      <div class="max-w-3xl space-y-6">
        <div class="pb-card p-6">
          <h3 class="font-bold text-sm mb-3">Open a Support Ticket</h3>
          <form id="ticket-form" class="space-y-3">
            <input name="subject" required placeholder="Subject" class="w-full px-3.5 py-2 rounded-xl bg-page border border-border text-sm" />
            <textarea name="message" rows="3" required placeholder="Describe your issue or question..." class="w-full px-3.5 py-2 rounded-xl bg-page border border-border text-sm"></textarea>
            <button type="submit" class="px-5 py-2.5 rounded-xl bg-[#6d45bd] text-white text-xs font-bold">Submit Ticket</button>
          </form>
        </div>
        <div class="pb-card divide-y divide-border">
          ${rows.map(t => `<div class="p-4 flex justify-between items-center"><div><div class="font-bold text-sm">${PB.escapeHtml(t.subject)}</div><div class="text-xs text-text-muted">${PB.formatDate(t.created_at)}</div></div>${PB.statusBadge(t.status)}</div>`).join('') || `<div class="p-8 text-center text-sm text-text-muted">No tickets submitted yet.</div>`}
        </div>
      </div>`;
    app.innerHTML = PBShell.renderDashboard('Support', html);
    PB.refreshIcons();
    document.getElementById('ticket-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      try { await PB.api('/support/tickets', { method: 'POST', body: Object.fromEntries(new FormData(e.target).entries()) }); PB.toast('Ticket submitted!', 'success'); renderSupport(app); }
      catch (err) { PB.toast(err.message, 'error'); }
    });
  }

  async function renderRelief(app) {
    const res = await PB.api('/relief/incidents').catch(() => ({ data: [] }));
    const incidents = res.data || [];
    const body = `
      <div class="space-y-6">
        <div class="pb-card p-6 bg-gradient-to-r from-[#241246] to-[#6d45bd] text-white">
          <h2 class="font-serif text-2xl font-bold">🚨 Disaster Relief &amp; Emergency GIS Map</h2>
          <p class="text-xs text-white/80 mt-1">Monitor active incidents across Bangladesh and coordinate relief supplies.</p>
        </div>
        <div class="pb-card p-2 h-[380px]" id="relief-map"></div>
        <div class="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
          ${incidents.map(inc => `
            <div class="pb-card p-5">
              <div class="flex justify-between items-start gap-2 mb-2"><span class="text-xs font-mono uppercase text-dash-primary">${PB.escapeHtml(inc.incident_type || 'incident')}</span>${PB.statusBadge(inc.severity)}</div>
              <h3 class="font-bold text-sm">${PB.escapeHtml(inc.title)}</h3>
              <p class="text-xs text-text-muted mt-1">${PB.escapeHtml(inc.district)} · ${PB.escapeHtml(inc.status)}</p>
              <p class="text-xs text-text-secondary mt-2">${PB.escapeHtml(inc.description || '')}</p>
            </div>`).join('') || `<div class="pb-card p-10 text-center text-sm text-text-muted md:col-span-3">No active disaster incidents reported. Stay safe!</div>`}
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

  window.PBPagesShared = { renderDonationDetail, transition, cancelDonation, renderMessages, renderNotifications, markRead, markAllRead, renderLeaderboard, renderProfile, renderSupport, renderRelief };
})();
