/* ========================================
   Volunteer Pages: Dashboard, Opportunities, Active Missions,
   Mission History, My Team
   ======================================== */
(function () {
  async function renderDashboard(app) {
    app.innerHTML = PBShell.renderDashboard('Dashboard', `<div class="py-12 text-center text-sm text-text-muted">Loading...</div>`);
    try {
      const res = await PB.api('/volunteer/dashboard');
      const { stats = {}, activeMissions = [], nearbyOpportunities = [] } = res.data || {};
      const html = `
        <div class="space-y-6">
          <div class="pb-volunteer-hero rounded-2xl p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <p class="text-xs font-mono uppercase tracking-wider text-dash-primary font-semibold">Volunteer Dispatch</p>
              <h2 class="font-serif text-2xl font-bold mt-1">Ready for your next mission, ${PB.escapeHtml(PB.State.user.name)}?</h2>
              <p class="text-sm text-text-secondary mt-1">${stats.pending_opportunities || 0} pending pickups waiting for volunteers right now.</p>
            </div>
            <a href="/volunteer/opportunities" data-link class="px-5 py-2.5 rounded-xl bg-[#6d45bd] text-white text-xs font-bold shadow-md hover:opacity-95 shrink-0">Find Opportunities →</a>
          </div>
          <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <div class="pb-card p-5"><p class="text-xs text-text-muted">Active Missions</p><p class="text-2xl font-bold mt-1">${stats.active_missions || 0}</p></div>
            <div class="pb-card p-5"><p class="text-xs text-text-muted">Completed</p><p class="text-2xl font-bold mt-1">${stats.completed_missions || 0}</p></div>
            <div class="pb-card p-5"><p class="text-xs text-text-muted">Meals Delivered</p><p class="text-2xl font-bold mt-1">${stats.meals_delivered || 0}</p></div>
            <div class="pb-card p-5"><p class="text-xs text-text-muted">Rating</p><p class="text-2xl font-bold mt-1 text-amber-500">★ ${stats.avg_rating || '0.0'}</p></div>
          </div>
          <div class="grid lg:grid-cols-2 gap-6">
            <div class="pb-card overflow-hidden">
              <div class="px-5 py-4 border-b border-border flex justify-between"><h3 class="font-bold text-sm">Active Missions</h3><a href="/volunteer/active-missions" data-link class="text-xs font-semibold text-dash-primary">View all</a></div>
              <div class="divide-y divide-border">${activeMissions.map(m => `<a href="/donations/${m.id}" data-link class="block p-4 hover:bg-surface-hover/50"><div class="flex justify-between"><span class="font-bold text-sm">${PB.escapeHtml(m.title)}</span>${PB.statusBadge(m.status)}</div><p class="text-xs text-text-muted mt-1">${PB.escapeHtml(m.area)} · Donor: ${PB.escapeHtml(m.donor_name)}</p></a>`).join('') || `<div class="p-8 text-center text-sm text-text-muted">No active missions right now.</div>`}</div>
            </div>
            <div class="pb-card overflow-hidden">
              <div class="px-5 py-4 border-b border-border flex justify-between"><h3 class="font-bold text-sm">Nearby Opportunities</h3><a href="/volunteer/opportunities" data-link class="text-xs font-semibold text-dash-primary">Browse all</a></div>
              <div class="divide-y divide-border">${nearbyOpportunities.map(o => `<div class="p-4 flex justify-between items-center gap-3"><div><div class="font-bold text-sm">${PB.escapeHtml(o.title)}</div><div class="text-xs text-text-muted">${PB.escapeHtml(o.area)} · ${o.quantity} ${PB.escapeHtml(o.unit || '')}</div></div><button onclick="PBPagesVolunteer.accept(${o.id})" class="px-3 py-1.5 rounded-lg bg-[#6d45bd] text-white text-xs font-bold hover:opacity-90 shrink-0">Accept</button></div>`).join('') || `<div class="p-8 text-center text-sm text-text-muted">No pending pickups right now.</div>`}</div>
            </div>
          </div>
        </div>`;
      app.innerHTML = PBShell.renderDashboard('Dashboard', html);
      PB.refreshIcons();
    } catch (err) {
      app.innerHTML = PBShell.renderDashboard('Dashboard', `<div class="pb-card p-6 text-rose-600 text-sm">${PB.escapeHtml(err.message)}</div>`);
    }
  }

  async function accept(id) {
    try {
      await PB.api(`/donations/${id}/accept`, { method: 'PATCH' });
      PB.toast('Mission accepted! You can now chat with the donor.', 'success');
      PBApp.navigate(`/donations/${id}`);
    } catch (err) { PB.toast(err.message, 'error'); }
  }

  async function renderOpportunities(app) {
    const res = await PB.api('/donations?status=pending&limit=50').catch(() => ({ data: [] }));
    const items = res.data || [];
    const html = `
      <div class="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
        ${items.map(d => `
          <div class="pb-card p-5 flex flex-col justify-between pb-hover-lift">
            <div>
              <div class="flex justify-between gap-2 mb-2"><span class="text-[11px] font-bold uppercase text-dash-primary">${PB.escapeHtml(d.category)}</span>${PB.statusBadge(d.status)}</div>
              <h3 class="font-bold text-sm mb-1">${PB.escapeHtml(d.title)}</h3>
              <p class="text-xs text-text-muted mb-2">${PB.escapeHtml(d.area)} · ${d.quantity} ${PB.escapeHtml(d.unit || '')}</p>
              <p class="text-xs text-text-secondary line-clamp-2">${PB.escapeHtml(d.description || '')}</p>
            </div>
            <div class="mt-4 pt-3 border-t border-border flex justify-between items-center">
              <a href="/donations/${d.id}" data-link class="text-xs font-semibold text-text-secondary hover:underline">Details</a>
              <button onclick="PBPagesVolunteer.accept(${d.id})" class="px-4 py-1.5 rounded-lg bg-[#6d45bd] text-white text-xs font-bold hover:opacity-90">Accept Pickup</button>
            </div>
          </div>`).join('') || `<div class="pb-card p-12 text-center text-sm text-text-muted md:col-span-3">All pickups are currently claimed! Check back soon.</div>`}
      </div>`;
    app.innerHTML = PBShell.renderDashboard('Find Opportunities', html);
    PB.refreshIcons();
  }

  async function renderMissions(app, mode = 'active') {
    const res = await PB.api(`/volunteer/assignments${mode === 'active' ? '?status=active' : ''}`).catch(() => ({ data: [] }));
    const rows = res.data || [];
    const title = mode === 'active' ? 'Active Missions' : 'Mission History';
    const html = `<div class="pb-card overflow-hidden">
      <div class="px-5 py-4 border-b border-border"><h3 class="font-bold text-sm">${title} (${rows.length})</h3></div>
      ${rows.length ? `<div class="divide-y divide-border">
        ${rows.map(m => `
          <div class="p-4 flex flex-wrap justify-between items-center gap-3 hover:bg-surface-hover/40">
            <div><div class="font-bold text-sm">${PB.escapeHtml(m.title)}</div><div class="text-xs text-text-muted">${PB.escapeHtml(m.area)} · Donor: ${PB.escapeHtml(m.donor_name)} · ${m.quantity} ${PB.escapeHtml(m.unit || '')}</div></div>
            <div class="flex items-center gap-2">${PB.statusBadge(m.status)}<a href="/donations/${m.id}" data-link class="px-3 py-1.5 rounded-lg border border-border text-xs font-semibold hover:bg-surface-hover">Open</a></div>
          </div>`).join('')}
      </div>` : `<div class="p-10 text-center text-sm text-text-muted">No missions found.</div>`}
    </div>`;
    app.innerHTML = PBShell.renderDashboard(title, html);
    PB.refreshIcons();
  }

  async function renderTeam(app) {
    const [myRes, allRes] = await Promise.all([
      PB.api('/teams/my').catch(() => ({ data: null })),
      PB.api('/teams').catch(() => ({ data: [] })),
    ]);
    const my = myRes.data;
    const teams = allRes.data || [];
    const html = my ? `
      <div class="space-y-6">
        <div class="pb-card p-6 flex justify-between items-center">
          <div><h2 class="font-serif text-2xl font-bold">${PB.escapeHtml(my.name)}</h2><p class="text-xs text-text-muted mt-1">${PB.escapeHtml(my.area || 'Dhaka')} · ${PB.escapeHtml(my.description || '')}</p></div>
          <button onclick="PBPagesVolunteer.leaveTeam()" class="px-4 py-2 rounded-xl bg-rose-50 text-rose-600 text-xs font-bold">Leave Team</button>
        </div>
        <div class="pb-card overflow-hidden">
          <div class="px-5 py-4 border-b border-border font-bold text-sm">Members (${(my.members || []).length})</div>
          <div class="divide-y divide-border">${(my.members || []).map(m => `<div class="p-4 flex justify-between items-center"><div class="flex items-center gap-3">${PB.avatarHtml(m.name, m.profile_photo, 'w-8 h-8 text-xs')}<div><div class="font-semibold text-sm">${PB.escapeHtml(m.name)}</div><div class="text-xs text-text-muted">${PB.escapeHtml(m.area || '')}</div></div></div><span class="text-xs font-bold uppercase text-dash-primary">${PB.escapeHtml(m.role)}</span></div>`).join('')}</div>
        </div>
      </div>` : `
      <div class="grid lg:grid-cols-2 gap-6">
        <div class="pb-card p-6">
          <h3 class="font-bold text-sm mb-3">Create a Volunteer Team</h3>
          <form id="create-team-form" class="space-y-3">
            <input name="name" required placeholder="Team Name" class="w-full px-3.5 py-2 rounded-xl bg-page border border-border text-sm" />
            <input name="area" placeholder="Base Area" class="w-full px-3.5 py-2 rounded-xl bg-page border border-border text-sm" />
            <textarea name="description" rows="2" placeholder="Team mission..." class="w-full px-3.5 py-2 rounded-xl bg-page border border-border text-sm"></textarea>
            <button type="submit" class="w-full py-2.5 rounded-xl bg-[#6d45bd] text-white text-xs font-bold">Create Team</button>
          </form>
        </div>
        <div class="pb-card overflow-hidden">
          <div class="px-5 py-4 border-b border-border font-bold text-sm">Browse Existing Teams</div>
          <div class="divide-y divide-border">${teams.map(t => `<div class="p-4 flex justify-between items-center"><div><div class="font-bold text-sm">${PB.escapeHtml(t.name)}</div><div class="text-xs text-text-muted">${PB.escapeHtml(t.area || '')} · ${t.member_count || 0} members</div></div><button onclick="PBPagesVolunteer.joinTeam(${t.id})" class="px-3 py-1.5 rounded-lg border border-dash-primary text-dash-primary text-xs font-bold">Request Join</button></div>`).join('') || `<div class="p-8 text-center text-sm text-text-muted">No teams yet. Create the first one!</div>`}</div>
        </div>
      </div>`;
    app.innerHTML = PBShell.renderDashboard('My Team', html);
    PB.refreshIcons();
    const f = document.getElementById('create-team-form');
    if (f) f.addEventListener('submit', async (e) => {
      e.preventDefault();
      try { await PB.api('/teams', { method: 'POST', body: Object.fromEntries(new FormData(e.target).entries()) }); PB.toast('Team created!', 'success'); renderTeam(app); }
      catch (err) { PB.toast(err.message, 'error'); }
    });
  }

  async function joinTeam(id) {
    try { await PB.api(`/teams/${id}/join`, { method: 'POST' }); PB.toast('Join request sent!', 'success'); }
    catch (err) { PB.toast(err.message, 'error'); }
  }
  async function leaveTeam() {
    try { await PB.api('/teams/my/leave', { method: 'DELETE' }); PB.toast('Left team.', 'info'); renderTeam(document.getElementById('app')); }
    catch (err) { PB.toast(err.message, 'error'); }
  }

  window.PBPagesVolunteer = { renderDashboard, accept, renderOpportunities, renderMissions, renderTeam, joinTeam, leaveTeam };
})();
