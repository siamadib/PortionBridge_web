/* ========================================
   Volunteer Pages: Dashboard, Opportunities, Active Missions,
   Mission History, My Team
   ======================================== */
(function () {
  function vStat(label, val, icon, cls) {
    return `<div class="pb-card p-5 flex items-center justify-between pb-hover-lift"><div><p class="text-xs font-medium text-text-muted">${label}</p><p class="text-2xl font-extrabold mt-1 tabular-nums">${val}</p></div><div class="w-11 h-11 rounded-2xl flex items-center justify-center ${cls}"><i data-lucide="${icon}" class="w-5 h-5"></i></div></div>`;
  }

  async function renderDashboard(app) {
    app.innerHTML = PBShell.renderDashboard('Dashboard', `<div class="py-16 text-center text-sm text-text-muted">Loading...</div>`);
    try {
      const res = await PB.api('/volunteer/dashboard');
      const { stats = {}, activeMissions = [], nearbyOpportunities = [] } = res.data || {};
      const html = `
        <div class="max-w-6xl mx-auto px-1 sm:px-2 space-y-6">
          <div class="rounded-2xl p-6 md:p-7 bg-gradient-to-r from-[#1e3a8a] via-[#35206f] to-[#6d45bd] text-white shadow-lg flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <div class="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white/15 border border-white/20 text-[10px] font-mono uppercase tracking-wider mb-2"><i data-lucide="navigation" class="w-3 h-3"></i> Volunteer Dispatch</div>
              <h2 class="font-serif text-2xl sm:text-3xl font-bold">Ready for your next mission, ${PB.escapeHtml(PB.State.user.name)}?</h2>
              <p class="text-xs sm:text-sm text-white/80 mt-1">${stats.pending_opportunities || 0} pending pickups waiting for volunteers right now.</p>
            </div>
            <a href="/volunteer/opportunities" data-link class="px-5 py-2.5 rounded-xl bg-white text-[#35206f] text-xs font-bold shadow-md hover:scale-105 transition-transform shrink-0">Find Opportunities →</a>
          </div>
          <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
            ${vStat('Active Missions', stats.active_missions || 0, 'truck', 'bg-sky-50 text-sky-600 dark:bg-sky-900/30')}
            ${vStat('Completed', stats.completed_missions || 0, 'check-circle-2', 'bg-emerald-50 text-emerald-600 dark:bg-emerald-900/30')}
            ${vStat('Meals Delivered', stats.meals_delivered || 0, 'utensils', 'bg-dash-primary-soft text-dash-primary')}
            ${vStat('Rating', `★ ${stats.avg_rating || '0.0'}`, 'star', 'bg-amber-50 text-amber-500 dark:bg-amber-900/30')}
          </div>
          <div class="grid lg:grid-cols-2 gap-6">
            <div class="pb-card overflow-hidden">
              <div class="px-5 py-4 border-b border-border flex justify-between items-center"><h3 class="font-bold text-sm flex items-center gap-2"><i data-lucide="list-checks" class="w-4 h-4 text-dash-primary"></i> Active Missions</h3><a href="/volunteer/active-missions" data-link class="text-xs font-bold text-dash-primary hover:underline">View all</a></div>
              <div class="divide-y divide-border">${activeMissions.map(m => `<a href="/donations/${m.id}" data-link class="block p-4 hover:bg-surface-hover/50 transition-colors"><div class="flex justify-between gap-2"><span class="font-bold text-sm">${PB.escapeHtml(m.title)}</span>${PB.statusBadge(m.status)}</div><p class="text-xs text-text-muted mt-1">${PB.escapeHtml(m.area)} · Donor: ${PB.escapeHtml(m.donor_name)}</p></a>`).join('') || `<div class="p-10 text-center text-sm text-text-muted">No active missions right now.</div>`}</div>
            </div>
            <div class="pb-card overflow-hidden">
              <div class="px-5 py-4 border-b border-border flex justify-between items-center"><h3 class="font-bold text-sm flex items-center gap-2"><i data-lucide="compass" class="w-4 h-4 text-dash-primary"></i> Nearby Opportunities</h3><a href="/volunteer/opportunities" data-link class="text-xs font-bold text-dash-primary hover:underline">Browse all</a></div>
              <div class="divide-y divide-border">${nearbyOpportunities.map(o => `<div class="p-4 flex justify-between items-center gap-3 hover:bg-surface-hover/40"><div><div class="font-bold text-sm">${PB.escapeHtml(o.title)}</div><div class="text-xs text-text-muted mt-0.5">${PB.escapeHtml(o.area)} · ${o.quantity} ${PB.escapeHtml(o.unit || '')}</div></div><button onclick="PBPagesVolunteer.accept(${o.id})" class="px-3.5 py-1.5 rounded-lg bg-[#6d45bd] text-white text-xs font-bold hover:opacity-90 shrink-0">Accept</button></div>`).join('') || `<div class="p-10 text-center text-sm text-text-muted">No pending pickups right now.</div>`}</div>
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
      <div class="max-w-6xl mx-auto px-1 sm:px-2 space-y-6">
        <div class="rounded-2xl p-6 bg-gradient-to-r from-[#1e3a8a] via-[#35206f] to-[#6d45bd] text-white shadow-lg flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div class="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white/15 border border-white/20 text-[10px] font-mono uppercase tracking-wider mb-2"><i data-lucide="compass" class="w-3 h-3"></i> Open Pickups</div>
            <h2 class="font-serif text-2xl font-bold">Find Opportunities</h2>
            <p class="text-xs sm:text-sm text-white/80 mt-1">Claim available donations atomically — race-safe and instant.</p>
          </div>
          <div class="px-4 py-2.5 rounded-2xl bg-white/10 border border-white/20 text-center shrink-0"><div class="text-xl font-extrabold tabular-nums">${items.length}</div><div class="text-[10px] uppercase text-white/70">Available</div></div>
        </div>
        <div class="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
          ${items.map(d => `
            <div class="pb-card p-5 flex flex-col justify-between pb-hover-lift">
              <div>
                <div class="flex justify-between gap-2 mb-2.5"><span class="px-2 py-0.5 rounded-md bg-dash-primary-soft text-dash-primary text-[10px] font-bold uppercase">${PB.escapeHtml(d.category)}</span>${PB.statusBadge(d.status)}</div>
                <h3 class="font-bold text-sm mb-1">${PB.escapeHtml(d.title)}</h3>
                <p class="text-xs text-text-muted mb-2 flex items-center gap-1"><i data-lucide="map-pin" class="w-3.5 h-3.5"></i> ${PB.escapeHtml(d.area)} · ${d.quantity} ${PB.escapeHtml(d.unit || '')}</p>
                <p class="text-xs text-text-secondary line-clamp-2">${PB.escapeHtml(d.description || '')}</p>
              </div>
              <div class="mt-4 pt-3 border-t border-border flex justify-between items-center">
                <a href="/donations/${d.id}" data-link class="text-xs font-semibold text-text-secondary hover:underline">Details</a>
                <button onclick="PBPagesVolunteer.accept(${d.id})" class="px-4 py-1.5 rounded-lg bg-[#6d45bd] text-white text-xs font-bold hover:opacity-90">Accept Pickup</button>
              </div>
            </div>`).join('') || `<div class="pb-card p-14 text-center text-sm text-text-muted md:col-span-3">All pickups are currently claimed! Check back soon.</div>`}
        </div>
      </div>`;
    app.innerHTML = PBShell.renderDashboard('Find Opportunities', html);
    PB.refreshIcons();
  }

  async function renderMissions(app, mode = 'active') {
    const res = await PB.api(`/volunteer/assignments${mode === 'active' ? '?status=active' : ''}`).catch(() => ({ data: [] }));
    const rows = res.data || [];
    const title = mode === 'active' ? 'Active Missions' : 'Mission History';
    const html = `
      <div class="max-w-5xl mx-auto px-1 sm:px-2 space-y-6">
        <div class="rounded-2xl p-6 bg-gradient-to-r from-[#1e3a8a] via-[#35206f] to-[#6d45bd] text-white shadow-lg flex items-center justify-between gap-4">
          <div>
            <h2 class="font-serif text-2xl font-bold">${title}</h2>
            <p class="text-xs sm:text-sm text-white/80 mt-1">${mode === 'active' ? 'Deliveries currently assigned to you.' : 'Complete record of all your missions.'}</p>
          </div>
          <div class="px-4 py-2.5 rounded-2xl bg-white/10 border border-white/20 text-center shrink-0"><div class="text-xl font-extrabold tabular-nums">${rows.length}</div><div class="text-[10px] uppercase text-white/70">Total</div></div>
        </div>
        <div class="pb-card overflow-hidden">
          ${rows.length ? `<div class="divide-y divide-border">
            ${rows.map(m => `
              <div class="p-4 sm:p-5 flex flex-wrap justify-between items-center gap-3 hover:bg-surface-hover/40">
                <div><div class="font-bold text-sm">${PB.escapeHtml(m.title)}</div><div class="text-xs text-text-muted mt-0.5">${PB.escapeHtml(m.area)} · Donor: ${PB.escapeHtml(m.donor_name)} · ${m.quantity} ${PB.escapeHtml(m.unit || '')}</div></div>
                <div class="flex items-center gap-2.5">${PB.statusBadge(m.status)}<a href="/donations/${m.id}" data-link class="px-3.5 py-1.5 rounded-lg bg-dash-primary-soft text-dash-primary text-xs font-bold hover:opacity-80">Open →</a></div>
              </div>`).join('')}
          </div>` : `<div class="p-14 text-center text-sm text-text-muted">No missions found.</div>`}
        </div>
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
    const html = `
      <div class="max-w-5xl mx-auto px-1 sm:px-2 space-y-6">
        <div class="rounded-2xl p-6 bg-gradient-to-r from-[#1e3a8a] via-[#35206f] to-[#6d45bd] text-white shadow-lg">
          <div class="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white/15 border border-white/20 text-[10px] font-mono uppercase tracking-wider mb-2"><i data-lucide="users" class="w-3 h-3"></i> Team Dispatch</div>
          <h2 class="font-serif text-2xl font-bold">${my ? PB.escapeHtml(my.name) : 'Volunteer Teams'}</h2>
          <p class="text-xs sm:text-sm text-white/80 mt-1">${my ? PB.escapeHtml(my.description || my.area || 'Coordinate pickups together.') : 'Create your own team or join an existing volunteer squad.'}</p>
        </div>
        ${my ? `
          <div class="pb-card overflow-hidden">
            <div class="px-6 py-4 border-b border-border flex justify-between items-center">
              <span class="font-bold text-sm">Members (${(my.members || []).length})</span>
              <button onclick="PBPagesVolunteer.leaveTeam()" class="px-3.5 py-1.5 rounded-lg bg-rose-50 text-rose-600 text-xs font-bold hover:bg-rose-100">Leave Team</button>
            </div>
            <div class="divide-y divide-border">${(my.members || []).map(m => `<div class="p-4 flex justify-between items-center"><div class="flex items-center gap-3">${PB.avatarHtml(m.name, m.profile_photo, 'w-10 h-10 text-xs')}<div><div class="font-bold text-sm">${PB.escapeHtml(m.name)}</div><div class="text-xs text-text-muted">${PB.escapeHtml(m.area || '')}</div></div></div><span class="px-2.5 py-0.5 rounded-full bg-dash-primary-soft text-dash-primary text-[10px] font-bold uppercase">${PB.escapeHtml(m.role)}</span></div>`).join('')}</div>
          </div>` : `
          <div class="grid lg:grid-cols-12 gap-6 items-start">
            <div class="lg:col-span-5 pb-card p-6 border-t-4 border-t-[#6d45bd]">
              <h3 class="font-bold text-sm mb-4">Create a Volunteer Team</h3>
              <form id="create-team-form" class="space-y-3.5">
                <input name="name" required placeholder="Team Name" class="w-full px-3.5 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary" />
                <input name="area" placeholder="Base Area" class="w-full px-3.5 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary" />
                <textarea name="description" rows="3" placeholder="Team mission..." class="w-full px-3.5 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary"></textarea>
                <button type="submit" class="w-full py-2.5 rounded-xl text-white text-xs font-bold shadow-md" style="background:linear-gradient(90deg,#35206f,#6d45bd)">Create Team</button>
              </form>
            </div>
            <div class="lg:col-span-7 pb-card overflow-hidden">
              <div class="px-5 py-4 border-b border-border font-bold text-sm">Browse Existing Teams (${teams.length})</div>
              <div class="divide-y divide-border">${teams.map(t => `<div class="p-4 flex justify-between items-center gap-3 hover:bg-surface-hover/40"><div><div class="font-bold text-sm">${PB.escapeHtml(t.name)}</div><div class="text-xs text-text-muted mt-0.5">${PB.escapeHtml(t.area || '')} · ${t.member_count || 0} members</div></div><button onclick="PBPagesVolunteer.joinTeam(${t.id})" class="px-3.5 py-1.5 rounded-lg border border-dash-primary text-dash-primary text-xs font-bold hover:bg-dash-primary-soft">Request Join</button></div>`).join('') || `<div class="p-10 text-center text-sm text-text-muted">No teams yet. Create the first one!</div>`}</div>
            </div>
          </div>`}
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
