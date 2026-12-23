/* ========================================
   Admin Panel Pages: Dashboard, Users, Donations, Volunteers & Teams,
   Live Operations, Reports Moderation, Announcements, Support Inbox, Audit Logs, Disaster Alerts
   ======================================== */
(function () {
  function kpi(label, val, icon, cls = 'text-dash-primary bg-dash-primary-soft') {
    return `<div class="pb-card p-5 flex items-center justify-between pb-hover-lift"><div><p class="text-xs font-medium text-text-muted">${label}</p><p class="text-2xl font-extrabold mt-1 tabular-nums">${val ?? 0}</p></div><div class="w-11 h-11 rounded-2xl flex items-center justify-center ${cls}"><i data-lucide="${icon}" class="w-5 h-5"></i></div></div>`;
  }

  function adminBanner(badge, title, subtitle, countLabel = null, countVal = null) {
    return `
      <div class="rounded-2xl p-6 bg-gradient-to-r from-slate-900 via-[#241246] to-[#6d45bd] text-white shadow-lg flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div class="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white/10 border border-white/20 text-[10px] font-mono uppercase tracking-wider mb-2">${badge}</div>
          <h2 class="font-serif text-2xl font-bold">${title}</h2>
          <p class="text-xs sm:text-sm text-white/75 mt-1">${subtitle}</p>
        </div>
        ${countLabel ? `<div class="px-4 py-2.5 rounded-2xl bg-white/10 border border-white/20 text-center shrink-0"><div class="text-xl font-extrabold tabular-nums">${countVal ?? 0}</div><div class="text-[10px] uppercase text-white/70">${countLabel}</div></div>` : ''}
      </div>`;
  }

  async function renderDashboard(app) {
    app.innerHTML = PBShell.renderDashboard('Admin Dashboard', `<div class="py-16 text-center text-sm text-text-muted">Loading...</div>`);
    try {
      const res = await PB.api('/admin/dashboard');
      const { kpis = {}, recentDonations = [] } = res.data || {};
      const html = `
        <div class="max-w-6xl mx-auto px-1 sm:px-2 space-y-6">
          ${adminBanner('Command Center', 'Admin Dashboard', 'Real-time oversight across users, donations, teams, reports, and support.', 'Total Users', kpis.totalUsers)}
          <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
            ${kpi('Total Users', kpis.totalUsers, 'users', 'text-violet-600 bg-violet-50 dark:bg-violet-900/30')}
            ${kpi('Total Donations', kpis.totalDonations, 'package', 'text-dash-primary bg-dash-primary-soft')}
            ${kpi('Pending', kpis.pendingDonations, 'clock', 'text-amber-600 bg-amber-50 dark:bg-amber-900/30')}
            ${kpi('Completed', kpis.completedDonations, 'check-circle-2', 'text-emerald-600 bg-emerald-50 dark:bg-emerald-900/30')}
            ${kpi('Active Pickups', kpis.activeDonations, 'truck', 'text-sky-600 bg-sky-50 dark:bg-sky-900/30')}
            ${kpi('Volunteers', kpis.totalVolunteers, 'hand-heart', 'text-indigo-600 bg-indigo-50 dark:bg-indigo-900/30')}
            ${kpi('Open Reports', kpis.openReports, 'alert-triangle', 'text-rose-600 bg-rose-50 dark:bg-rose-900/30')}
            ${kpi('Open Tickets', kpis.openTickets, 'headset', 'text-orange-600 bg-orange-50 dark:bg-orange-900/30')}
          </div>
          <div class="pb-card overflow-hidden">
            <div class="px-6 py-4 border-b border-border flex justify-between items-center"><h3 class="font-bold text-sm">Recent Donations</h3><a href="/admin/donations" data-link class="text-xs font-bold text-dash-primary hover:underline">View all →</a></div>
            <div class="overflow-x-auto">
              <table class="w-full text-sm">
                <thead class="bg-surface-hover/60 text-[11px] font-bold text-text-muted uppercase tracking-wider"><tr><th class="px-6 py-3 text-left">Title</th><th class="px-6 py-3 text-left">Donor</th><th class="px-6 py-3 text-left">Area</th><th class="px-6 py-3 text-left">Status</th></tr></thead>
                <tbody class="divide-y divide-border">${recentDonations.map(d => `<tr class="hover:bg-surface-hover/40"><td class="px-6 py-3.5 font-semibold"><a href="/donations/${d.id}" data-link class="hover:text-dash-primary">${PB.escapeHtml(d.title)}</a></td><td class="px-6 py-3.5 text-text-secondary">${PB.escapeHtml(d.donor_name)}</td><td class="px-6 py-3.5">${PB.escapeHtml(d.area)}</td><td class="px-6 py-3.5">${PB.statusBadge(d.status)}</td></tr>`).join('')}</tbody>
              </table>
            </div>
          </div>
        </div>`;
      app.innerHTML = PBShell.renderDashboard('Admin Dashboard', html);
      PB.refreshIcons();
    } catch (err) {
      app.innerHTML = PBShell.renderDashboard('Admin Dashboard', `<div class="pb-card p-6 text-rose-600 text-sm">${PB.escapeHtml(err.message)}</div>`);
    }
  }

  async function renderUsers(app) {
    const res = await PB.api('/admin/users').catch(() => ({ data: [] }));
    const users = res.data || [];
    const html = `<div class="max-w-6xl mx-auto px-1 sm:px-2 space-y-6">
      ${adminBanner('Directory', 'User Management', 'Manage donors, volunteers, and account statuses.', 'Total', users.length)}
      <div class="pb-card overflow-hidden"><div class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead class="bg-surface-hover/60 text-[11px] font-bold text-text-muted uppercase"><tr><th class="px-6 py-3 text-left">Name</th><th class="px-6 py-3 text-left">Email</th><th class="px-6 py-3 text-left">Role</th><th class="px-6 py-3 text-left">Status</th><th class="px-6 py-3 text-right">Action</th></tr></thead>
          <tbody class="divide-y divide-border">${users.map(u => `<tr class="hover:bg-surface-hover/40">
            <td class="px-6 py-3.5 font-semibold">${PB.escapeHtml(u.name)}</td>
            <td class="px-6 py-3.5 text-text-secondary">${PB.escapeHtml(u.email)}</td>
            <td class="px-6 py-3.5 capitalize">${PB.escapeHtml(u.role)}</td>
            <td class="px-6 py-3.5">${u.is_active ? '<span class="px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-700 text-[11px] font-bold">Active</span>' : '<span class="px-2 py-0.5 rounded-full bg-rose-100 text-rose-700 text-[11px] font-bold">Disabled</span>'}</td>
            <td class="px-6 py-3.5 text-right">${u.role !== 'admin' ? `<button onclick="PBPagesAdmin.toggleUser(${u.id}, '${u.is_active ? 'disable' : 'enable'}')" class="px-3 py-1 rounded-lg text-xs font-bold ${u.is_active ? 'bg-rose-50 text-rose-600' : 'bg-emerald-50 text-emerald-600'}">${u.is_active ? 'Disable' : 'Enable'}</button>` : '—'}</td>
          </tr>`).join('')}</tbody>
        </table>
      </div></div>
    </div>`;
    app.innerHTML = PBShell.renderDashboard('Users', html);
    PB.refreshIcons();
  }

  async function toggleUser(id, action) {
    try { await PB.api(`/admin/users/${id}/${action}`, { method: 'PATCH' }); PB.toast(`User ${action}d.`, 'success'); renderUsers(document.getElementById('app')); }
    catch (err) { PB.toast(err.message, 'error'); }
  }

  async function renderDonations(app, live = false) {
    const res = await PB.api(live ? '/admin/live-operations' : '/admin/donations').catch(() => ({ data: [] }));
    const rows = res.data || [];
    const title = live ? 'Live Operations' : 'Donations';
    const html = `<div class="max-w-6xl mx-auto px-1 sm:px-2 space-y-6">
      ${adminBanner(live ? 'Real-Time' : 'Oversight', title, live ? 'Active donations currently moving through the network.' : 'Complete list of donations across PortionBridge.', 'Records', rows.length)}
      <div class="pb-card overflow-hidden"><div class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead class="bg-surface-hover/60 text-[11px] font-bold text-text-muted uppercase"><tr><th class="px-6 py-3 text-left">Title</th><th class="px-6 py-3 text-left">Donor</th><th class="px-6 py-3 text-left">Volunteer</th><th class="px-6 py-3 text-left">Area</th><th class="px-6 py-3 text-left">Status</th></tr></thead>
          <tbody class="divide-y divide-border">${rows.map(d => `<tr class="hover:bg-surface-hover/40">
            <td class="px-6 py-3.5 font-semibold"><a href="/donations/${d.id}" data-link class="hover:text-dash-primary">${PB.escapeHtml(d.title)}</a></td>
            <td class="px-6 py-3.5">${PB.escapeHtml(d.donor_name)}</td>
            <td class="px-6 py-3.5">${PB.escapeHtml(d.volunteer_name || '—')}</td>
            <td class="px-6 py-3.5">${PB.escapeHtml(d.area)}</td>
            <td class="px-6 py-3.5">${PB.statusBadge(d.status)}</td>
          </tr>`).join('') || `<tr><td colspan="5" class="p-10 text-center text-text-muted">No records found.</td></tr>`}</tbody>
        </table>
      </div></div>
    </div>`;
    app.innerHTML = PBShell.renderDashboard(title, html);
    PB.refreshIcons();
  }

  async function renderVolunteersTeams(app) {
    const res = await PB.api('/admin/volunteers-teams').catch(() => ({ data: { volunteers: [], teams: [] } }));
    const { volunteers = [], teams = [] } = res.data || {};
    const html = `<div class="max-w-6xl mx-auto px-1 sm:px-2 space-y-6">
      ${adminBanner('Logistics', 'Volunteers & Teams', 'Monitor active volunteer couriers and response squads.', 'Teams', teams.length)}
      <div class="grid lg:grid-cols-2 gap-6">
        <div class="pb-card overflow-hidden"><div class="px-5 py-4 border-b border-border font-bold text-sm">Volunteers (${volunteers.length})</div><div class="divide-y divide-border">${volunteers.map(v => `<div class="p-4 flex justify-between items-center"><div><div class="font-bold text-sm">${PB.escapeHtml(v.name)}</div><div class="text-xs text-text-muted">${PB.escapeHtml(v.area || '')} · ${PB.escapeHtml(v.vehicle_type)}</div></div><span class="px-2.5 py-0.5 rounded-full bg-dash-primary-soft text-dash-primary text-xs font-bold">${v.completed_missions || 0} done</span></div>`).join('')}</div></div>
        <div class="pb-card overflow-hidden"><div class="px-5 py-4 border-b border-border font-bold text-sm">Teams (${teams.length})</div><div class="divide-y divide-border">${teams.map(t => `<div class="p-4 flex justify-between items-center"><div><div class="font-bold text-sm">${PB.escapeHtml(t.name)}</div><div class="text-xs text-text-muted">Leader: ${PB.escapeHtml(t.leader_name || '—')}</div></div><span class="px-2.5 py-0.5 rounded-full bg-sky-50 text-sky-700 text-xs font-bold">${t.member_count || 0} members</span></div>`).join('') || `<div class="p-8 text-center text-sm text-text-muted">No teams yet.</div>`}</div></div>
      </div>
    </div>`;
    app.innerHTML = PBShell.renderDashboard('Volunteers & Teams', html);
    PB.refreshIcons();
  }

  async function renderReports(app) {
    const res = await PB.api('/admin/reports').catch(() => ({ data: [] }));
    const rows = res.data || [];
    const html = `<div class="max-w-5xl mx-auto px-1 sm:px-2 space-y-6">
      ${adminBanner('Moderation', 'Community Reports', 'Review, resolve, or dismiss flagged incidents and users.', 'Reports', rows.length)}
      <div class="pb-card divide-y divide-border">${rows.map(r => `<div class="p-5 flex flex-wrap justify-between items-center gap-3"><div><div class="font-bold text-sm">${PB.escapeHtml(r.reason)}</div><div class="text-xs text-text-muted mt-0.5">${PB.escapeHtml(r.description || '')}</div></div><div class="flex items-center gap-2">${PB.statusBadge(r.status)} ${r.status === 'pending' ? `<button onclick="PBPagesAdmin.reportAction(${r.id},'resolve')" class="px-3 py-1 rounded-lg bg-emerald-50 text-emerald-700 text-xs font-bold">Resolve</button><button onclick="PBPagesAdmin.reportAction(${r.id},'dismiss')" class="px-3 py-1 rounded-lg bg-slate-100 text-slate-600 text-xs font-bold">Dismiss</button>` : ''}</div></div>`).join('') || `<div class="p-12 text-center text-sm text-text-muted">No reports submitted.</div>`}</div>
    </div>`;
    app.innerHTML = PBShell.renderDashboard('Reports', html);
    PB.refreshIcons();
  }

  async function reportAction(id, action) {
    await PB.api(`/admin/reports/${id}/${action}`, { method: 'PATCH', body: {} });
    PB.toast(`Report ${action}d.`, 'success');
    renderReports(document.getElementById('app'));
  }

  async function renderAnnouncements(app) {
    const html = `<div class="max-w-3xl mx-auto px-1 sm:px-2 space-y-6">
      ${adminBanner('Broadcast', 'Live Announcements', 'Push real-time WebSocket notifications instantly to all users or specific roles.')}
      <div class="pb-card p-6 border-t-4 border-t-[#6d45bd]">
        <form id="announce-form" class="space-y-4">
          <div><label class="text-[11px] font-bold uppercase text-text-secondary block mb-1">Title</label><input name="title" required placeholder="Announcement title" class="w-full px-4 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary" /></div>
          <div><label class="text-[11px] font-bold uppercase text-text-secondary block mb-1">Target Audience</label><select name="target_role" class="w-full px-4 py-2.5 rounded-xl bg-page border border-border text-sm"><option value="all">All Users</option><option value="donor">Donors Only</option><option value="volunteer">Volunteers Only</option></select></div>
          <div><label class="text-[11px] font-bold uppercase text-text-secondary block mb-1">Message</label><textarea name="message" rows="4" required placeholder="Message sent instantaneously via WebSocket..." class="w-full px-4 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary"></textarea></div>
          <button type="submit" class="px-6 py-2.5 rounded-xl text-white text-xs font-bold shadow-md" style="background:linear-gradient(90deg,#35206f,#6d45bd)">Send Live Broadcast</button>
        </form>
      </div>
    </div>`;
    app.innerHTML = PBShell.renderDashboard('Announcements', html);
    PB.refreshIcons();
    document.getElementById('announce-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      try { const r = await PB.api('/admin/announcements', { method: 'POST', body: Object.fromEntries(new FormData(e.target).entries()) }); PB.toast(r.message, 'success'); e.target.reset(); }
      catch (err) { PB.toast(err.message, 'error'); }
    });
  }

  async function renderSupportInbox(app) {
    const res = await PB.api('/admin/support').catch(() => ({ data: [] }));
    const rows = res.data || [];
    const html = `<div class="max-w-5xl mx-auto px-1 sm:px-2 space-y-6">
      ${adminBanner('Support Desk', 'Support Inbox', 'View and track user inquiries and dispute tickets.', 'Tickets', rows.length)}
      <div class="pb-card divide-y divide-border">${rows.map(t => `<div class="p-5 flex justify-between items-center hover:bg-surface-hover/40"><div><div class="font-bold text-sm">${PB.escapeHtml(t.subject)}</div><div class="text-xs text-text-muted mt-0.5">${PB.escapeHtml(t.user_name)} (${PB.escapeHtml(t.user_role)}) · ${PB.formatDate(t.created_at)}</div></div>${PB.statusBadge(t.status)}</div>`).join('') || `<div class="p-12 text-center text-sm text-text-muted">No support tickets.</div>`}</div>
    </div>`;
    app.innerHTML = PBShell.renderDashboard('Support Inbox', html);
    PB.refreshIcons();
  }

  async function renderAuditLogs(app) {
    const res = await PB.api('/admin/audit-logs').catch(() => ({ data: [] }));
    const rows = res.data || [];
    const html = `<div class="max-w-6xl mx-auto px-1 sm:px-2 space-y-6">
      ${adminBanner('Security', 'Audit Logs', 'Chronological trail of logins, registrations, and moderation events.', 'Events', rows.length)}
      <div class="pb-card overflow-hidden"><div class="overflow-x-auto"><table class="w-full text-xs">
        <thead class="bg-surface-hover/60 uppercase text-text-muted font-bold"><tr><th class="px-5 py-3 text-left">Time</th><th class="px-5 py-3 text-left">User</th><th class="px-5 py-3 text-left">Action</th><th class="px-5 py-3 text-left">IP</th></tr></thead>
        <tbody class="divide-y divide-border">${rows.map(l => `<tr class="hover:bg-surface-hover/40"><td class="px-5 py-3 text-text-muted">${PB.timeAgo(l.created_at)}</td><td class="px-5 py-3 font-medium">${PB.escapeHtml(l.user_name || 'System')}</td><td class="px-5 py-3 font-mono text-dash-primary">${PB.escapeHtml(l.action)}</td><td class="px-5 py-3 text-text-muted">${PB.escapeHtml(l.ip_address || '—')}</td></tr>`).join('') || `<tr><td colspan="4" class="p-10 text-center text-text-muted">No audit logs yet.</td></tr>`}</tbody>
      </table></div></div>
    </div>`;
    app.innerHTML = PBShell.renderDashboard('Audit Logs', html);
    PB.refreshIcons();
  }

  async function renderAlerts(app) {
    const res = await PB.api('/alerts').catch(() => ({ data: [] }));
    const rows = res.data || [];
    const html = `<div class="max-w-5xl mx-auto px-1 sm:px-2 space-y-6">
      ${adminBanner('Emergency', 'Disaster Alerts', 'Active nationwide weather and disaster alerts.', 'Active', rows.length)}
      <div class="pb-card p-6 space-y-3">${rows.map(a => `<div class="p-4 rounded-xl bg-page border border-border flex justify-between items-center gap-3"><span><strong class="text-sm">${PB.escapeHtml(a.title)}</strong><span class="block text-xs text-text-muted mt-0.5">${PB.escapeHtml(a.message)}</span></span>${PB.statusBadge(a.severity)}</div>`).join('') || `<p class="text-sm text-text-muted text-center py-8">No active disaster alerts.</p>`}</div>
    </div>`;
    app.innerHTML = PBShell.renderDashboard('Disaster Alerts', html);
    PB.refreshIcons();
  }

  window.PBPagesAdmin = { renderDashboard, renderUsers, toggleUser, renderDonations, renderVolunteersTeams, renderReports, reportAction, renderAnnouncements, renderSupportInbox, renderAuditLogs, renderAlerts };
})();
