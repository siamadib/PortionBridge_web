/* ========================================
   Admin Panel Pages: Dashboard, Users, Donations, Volunteers & Teams,
   Live Operations, Reports Moderation, Announcements, Support Inbox, Audit Logs, Disaster Alerts
   ======================================== */
(function () {
  function kpi(label, val, cls = 'text-text-primary') {
    return `<div class="pb-card p-5"><p class="text-xs text-text-muted">${label}</p><p class="text-2xl font-bold mt-1 tabular-nums ${cls}">${val ?? 0}</p></div>`;
  }

  async function renderDashboard(app) {
    app.innerHTML = PBShell.renderDashboard('Admin Dashboard', `<div class="py-12 text-center text-sm text-text-muted">Loading...</div>`);
    try {
      const res = await PB.api('/admin/dashboard');
      const { kpis = {}, recentDonations = [] } = res.data || {};
      const html = `
        <div class="space-y-6">
          <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
            ${kpi('Total Users', kpis.totalUsers)}
            ${kpi('Total Donations', kpis.totalDonations, 'text-dash-primary')}
            ${kpi('Pending Donations', kpis.pendingDonations, 'text-amber-500')}
            ${kpi('Completed', kpis.completedDonations, 'text-emerald-600')}
            ${kpi('Active Pickups', kpis.activeDonations, 'text-sky-600')}
            ${kpi('Volunteers', kpis.totalVolunteers)}
            ${kpi('Open Reports', kpis.openReports, 'text-rose-600')}
            ${kpi('Open Tickets', kpis.openTickets, 'text-orange-500')}
          </div>
          <div class="pb-card overflow-hidden">
            <div class="px-5 py-4 border-b border-border flex justify-between"><h3 class="font-bold text-sm">Recent Donations</h3><a href="/admin/donations" data-link class="text-xs font-semibold text-dash-primary">View all →</a></div>
            <div class="overflow-x-auto">
              <table class="w-full text-sm">
                <thead class="bg-surface-hover/60 text-xs text-text-muted uppercase"><tr><th class="px-5 py-3 text-left">Title</th><th class="px-5 py-3 text-left">Donor</th><th class="px-5 py-3 text-left">Area</th><th class="px-5 py-3 text-left">Status</th></tr></thead>
                <tbody class="divide-y divide-border">${recentDonations.map(d => `<tr><td class="px-5 py-3 font-semibold"><a href="/donations/${d.id}" data-link class="hover:text-dash-primary">${PB.escapeHtml(d.title)}</a></td><td class="px-5 py-3 text-text-secondary">${PB.escapeHtml(d.donor_name)}</td><td class="px-5 py-3">${PB.escapeHtml(d.area)}</td><td class="px-5 py-3">${PB.statusBadge(d.status)}</td></tr>`).join('')}</tbody>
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
    const html = `<div class="pb-card overflow-hidden"><div class="overflow-x-auto">
      <table class="w-full text-sm">
        <thead class="bg-surface-hover/60 text-xs text-text-muted uppercase"><tr><th class="px-5 py-3 text-left">Name</th><th class="px-5 py-3 text-left">Email</th><th class="px-5 py-3 text-left">Role</th><th class="px-5 py-3 text-left">Status</th><th class="px-5 py-3 text-right">Action</th></tr></thead>
        <tbody class="divide-y divide-border">${users.map(u => `<tr>
          <td class="px-5 py-3 font-semibold">${PB.escapeHtml(u.name)}</td>
          <td class="px-5 py-3 text-text-secondary">${PB.escapeHtml(u.email)}</td>
          <td class="px-5 py-3 capitalize">${PB.escapeHtml(u.role)}</td>
          <td class="px-5 py-3">${u.is_active ? '<span class="text-xs font-bold text-emerald-600">Active</span>' : '<span class="text-xs font-bold text-rose-600">Disabled</span>'}</td>
          <td class="px-5 py-3 text-right">${u.role !== 'admin' ? `<button onclick="PBPagesAdmin.toggleUser(${u.id}, '${u.is_active ? 'disable' : 'enable'}')" class="text-xs font-bold ${u.is_active ? 'text-rose-600' : 'text-emerald-600'} hover:underline">${u.is_active ? 'Disable' : 'Enable'}</button>` : '—'}</td>
        </tr>`).join('')}</tbody>
      </table>
    </div></div>`;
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
    const html = `<div class="pb-card overflow-hidden"><div class="overflow-x-auto">
      <table class="w-full text-sm">
        <thead class="bg-surface-hover/60 text-xs text-text-muted uppercase"><tr><th class="px-5 py-3 text-left">Title</th><th class="px-5 py-3 text-left">Donor</th><th class="px-5 py-3 text-left">Volunteer</th><th class="px-5 py-3 text-left">Area</th><th class="px-5 py-3 text-left">Status</th></tr></thead>
        <tbody class="divide-y divide-border">${rows.map(d => `<tr>
          <td class="px-5 py-3 font-semibold"><a href="/donations/${d.id}" data-link class="hover:text-dash-primary">${PB.escapeHtml(d.title)}</a></td>
          <td class="px-5 py-3">${PB.escapeHtml(d.donor_name)}</td>
          <td class="px-5 py-3">${PB.escapeHtml(d.volunteer_name || '—')}</td>
          <td class="px-5 py-3">${PB.escapeHtml(d.area)}</td>
          <td class="px-5 py-3">${PB.statusBadge(d.status)}</td>
        </tr>`).join('') || `<tr><td colspan="5" class="p-8 text-center text-text-muted">No records found.</td></tr>`}</tbody>
      </table>
    </div></div>`;
    app.innerHTML = PBShell.renderDashboard(title, html);
    PB.refreshIcons();
  }

  async function renderVolunteersTeams(app) {
    const res = await PB.api('/admin/volunteers-teams').catch(() => ({ data: { volunteers: [], teams: [] } }));
    const { volunteers = [], teams = [] } = res.data || {};
    const html = `<div class="grid lg:grid-cols-2 gap-6">
      <div class="pb-card overflow-hidden"><div class="px-5 py-4 border-b border-border font-bold text-sm">Volunteers (${volunteers.length})</div><div class="divide-y divide-border">${volunteers.map(v => `<div class="p-4 flex justify-between"><div><div class="font-bold text-sm">${PB.escapeHtml(v.name)}</div><div class="text-xs text-text-muted">${PB.escapeHtml(v.area || '')} · ${PB.escapeHtml(v.vehicle_type)}</div></div><span class="text-xs font-bold">${v.completed_missions || 0} done</span></div>`).join('')}</div></div>
      <div class="pb-card overflow-hidden"><div class="px-5 py-4 border-b border-border font-bold text-sm">Teams (${teams.length})</div><div class="divide-y divide-border">${teams.map(t => `<div class="p-4 flex justify-between"><div><div class="font-bold text-sm">${PB.escapeHtml(t.name)}</div><div class="text-xs text-text-muted">Leader: ${PB.escapeHtml(t.leader_name || '—')}</div></div><span class="text-xs font-bold">${t.member_count || 0} members</span></div>`).join('') || `<div class="p-8 text-center text-sm text-text-muted">No teams yet.</div>`}</div></div>
    </div>`;
    app.innerHTML = PBShell.renderDashboard('Volunteers & Teams', html);
    PB.refreshIcons();
  }

  async function renderReports(app) {
    const res = await PB.api('/admin/reports').catch(() => ({ data: [] }));
    const rows = res.data || [];
    const html = `<div class="pb-card divide-y divide-border">${rows.map(r => `<div class="p-4 flex flex-wrap justify-between items-center gap-3"><div><div class="font-bold text-sm">${PB.escapeHtml(r.reason)}</div><div class="text-xs text-text-muted">${PB.escapeHtml(r.description || '')}</div></div><div class="flex items-center gap-2">${PB.statusBadge(r.status)} ${r.status === 'pending' ? `<button onclick="PBPagesAdmin.reportAction(${r.id},'resolve')" class="text-xs font-bold text-emerald-600">Resolve</button><button onclick="PBPagesAdmin.reportAction(${r.id},'dismiss')" class="text-xs font-bold text-slate-500">Dismiss</button>` : ''}</div></div>`).join('') || `<div class="p-10 text-center text-sm text-text-muted">No reports submitted.</div>`}</div>`;
    app.innerHTML = PBShell.renderDashboard('Reports', html);
    PB.refreshIcons();
  }

  async function reportAction(id, action) {
    await PB.api(`/admin/reports/${id}/${action}`, { method: 'PATCH', body: {} });
    PB.toast(`Report ${action}d.`, 'success');
    renderReports(document.getElementById('app'));
  }

  async function renderAnnouncements(app) {
    const html = `<div class="max-w-2xl pb-card p-6">
      <h3 class="font-bold text-sm mb-3">Broadcast Live Notification / Announcement</h3>
      <form id="announce-form" class="space-y-3">
        <input name="title" required placeholder="Announcement title" class="w-full px-3.5 py-2 rounded-xl bg-page border border-border text-sm" />
        <select name="target_role" class="w-full px-3.5 py-2 rounded-xl bg-page border border-border text-sm"><option value="all">All Users</option><option value="donor">Donors Only</option><option value="volunteer">Volunteers Only</option></select>
        <textarea name="message" rows="3" required placeholder="Message sent instantaneously via WebSocket..." class="w-full px-3.5 py-2 rounded-xl bg-page border border-border text-sm"></textarea>
        <button type="submit" class="px-5 py-2.5 rounded-xl bg-[#6d45bd] text-white text-xs font-bold">Send Broadcast</button>
      </form>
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
    const html = `<div class="pb-card divide-y divide-border">${rows.map(t => `<div class="p-4 flex justify-between items-center"><div><div class="font-bold text-sm">${PB.escapeHtml(t.subject)}</div><div class="text-xs text-text-muted">${PB.escapeHtml(t.user_name)} (${PB.escapeHtml(t.user_role)}) · ${PB.formatDate(t.created_at)}</div></div>${PB.statusBadge(t.status)}</div>`).join('') || `<div class="p-10 text-center text-sm text-text-muted">No support tickets.</div>`}</div>`;
    app.innerHTML = PBShell.renderDashboard('Support Inbox', html);
    PB.refreshIcons();
  }

  async function renderAuditLogs(app) {
    const res = await PB.api('/admin/audit-logs').catch(() => ({ data: [] }));
    const rows = res.data || [];
    const html = `<div class="pb-card overflow-hidden"><div class="overflow-x-auto"><table class="w-full text-xs">
      <thead class="bg-surface-hover/60 uppercase text-text-muted"><tr><th class="px-4 py-3 text-left">Time</th><th class="px-4 py-3 text-left">User</th><th class="px-4 py-3 text-left">Action</th><th class="px-4 py-3 text-left">Entity</th></tr></thead>
      <tbody class="divide-y divide-border">${rows.map(l => `<tr><td class="px-4 py-2.5 text-text-muted">${PB.timeAgo(l.created_at)}</td><td class="px-4 py-2.5">${PB.escapeHtml(l.user_name || 'System')}</td><td class="px-4 py-2.5 font-mono">${PB.escapeHtml(l.action)}</td><td class="px-4 py-2.5">${PB.escapeHtml(l.entity_type || '')} #${PB.escapeHtml(l.entity_id || '')}</td></tr>`).join('') || `<tr><td colspan="4" class="p-8 text-center text-text-muted">No audit logs yet.</td></tr>`}</tbody>
    </table></div></div>`;
    app.innerHTML = PBShell.renderDashboard('Audit Logs', html);
    PB.refreshIcons();
  }

  async function renderAlerts(app) {
    const res = await PB.api('/alerts').catch(() => ({ data: [] }));
    const rows = res.data || [];
    const html = `<div class="pb-card p-6"><h3 class="font-bold text-sm mb-3">Disaster Alerts</h3>${rows.map(a => `<div class="p-3 border-b border-border flex justify-between"><span><strong>${PB.escapeHtml(a.title)}</strong> — ${PB.escapeHtml(a.message)}</span>${PB.statusBadge(a.severity)}</div>`).join('') || `<p class="text-sm text-text-muted">No active disaster alerts.</p>`}</div>`;
    app.innerHTML = PBShell.renderDashboard('Disaster Alerts', html);
    PB.refreshIcons();
  }

  window.PBPagesAdmin = { renderDashboard, renderUsers, toggleUser, renderDonations, renderVolunteersTeams, renderReports, reportAction, renderAnnouncements, renderSupportInbox, renderAuditLogs, renderAlerts };
})();
