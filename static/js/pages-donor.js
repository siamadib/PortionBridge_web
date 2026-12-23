/* ========================================
   Donor Pages: Dashboard, Create Donation, My Donations,
   Saved Addresses, Volunteer Discovery, Relief Pledges
   ======================================== */
(function () {
  function statCard(label, value, icon, colorClass) {
    return `
      <div class="pb-card p-5 flex items-center justify-between pb-hover-lift">
        <div>
          <p class="text-xs font-medium text-text-muted">${PB.escapeHtml(label)}</p>
          <p class="text-2xl font-bold text-text-primary mt-1 tabular-nums">${value ?? 0}</p>
        </div>
        <div class="w-11 h-11 rounded-2xl flex items-center justify-center ${colorClass}">
          <i data-lucide="${icon}" class="w-5 h-5"></i>
        </div>
      </div>`;
  }

  async function renderDashboard(app) {
    app.innerHTML = PBShell.renderDashboard('Dashboard', `<div class="text-sm text-text-muted py-12 text-center">Loading dashboard...</div>`);
    PB.refreshIcons();
    try {
      const [sumRes, listRes] = await Promise.all([
        PB.api('/donations/my-history/summary'),
        PB.api('/donations/my-history?limit=6'),
      ]);
      const s = sumRes.data || {};
      const items = listRes.data || [];
      const html = `
        <div class="space-y-6">
          <div class="pb-card p-6 bg-gradient-to-r from-[#35206f] to-[#6d45bd] text-white flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <p class="text-xs font-mono uppercase tracking-wider text-white/70">Donor Dashboard</p>
              <h2 class="font-serif text-2xl font-bold mt-1">Hello, ${PB.escapeHtml(PB.State.user.name)} 👋</h2>
              <p class="text-sm text-white/80 mt-1">Ready to bridge surplus food or clothes to communities near you?</p>
            </div>
            <div class="flex gap-2.5 shrink-0">
              <a href="/donation/create?category=food" data-link class="px-4 py-2.5 rounded-xl bg-white text-[#35206f] text-xs font-bold hover:scale-105 transition-transform">+ Donate Food</a>
              <a href="/donation/create?category=clothes" data-link class="px-4 py-2.5 rounded-xl bg-white/15 border border-white/25 text-white text-xs font-bold hover:bg-white/25">+ Donate Clothes</a>
            </div>
          </div>

          <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
            ${statCard('Total Donations', s.total || 0, 'package', 'bg-[#f5effb] text-[#6d45bd]')}
            ${statCard('Active Pickups', s.active || 0, 'truck', 'bg-sky-50 text-sky-600')}
            ${statCard('Meals Donated', s.meals_donated || 0, 'utensils', 'bg-emerald-50 text-emerald-600')}
            ${statCard('Clothes Donated', s.clothes_donated || 0, 'shirt', 'bg-pink-50 text-pink-600')}
          </div>

          <div class="pb-card overflow-hidden">
            <div class="px-5 py-4 border-b border-border flex items-center justify-between">
              <h3 class="text-sm font-bold text-text-primary">Recent Donations</h3>
              <a href="/donor/my-donations" data-link class="text-xs font-semibold text-dash-primary hover:underline">View all →</a>
            </div>
            ${items.length ? `
              <div class="overflow-x-auto">
                <table class="w-full text-sm">
                  <thead class="bg-surface-hover/60 text-xs text-text-muted uppercase">
                    <tr><th class="px-5 py-3 text-left">Item</th><th class="px-5 py-3 text-left">Area</th><th class="px-5 py-3 text-left">Qty</th><th class="px-5 py-3 text-left">Status</th><th class="px-5 py-3 text-right">Action</th></tr>
                  </thead>
                  <tbody class="divide-y divide-border">
                    ${items.map(d => `
                      <tr class="hover:bg-surface-hover/40">
                        <td class="px-5 py-3 font-semibold">${PB.escapeHtml(d.title)}<div class="text-xs font-normal text-text-muted capitalize">${PB.escapeHtml(d.category)}</div></td>
                        <td class="px-5 py-3 text-text-secondary">${PB.escapeHtml(d.area)}</td>
                        <td class="px-5 py-3">${d.quantity} ${PB.escapeHtml(d.unit || '')}</td>
                        <td class="px-5 py-3">${PB.statusBadge(d.status)}</td>
                        <td class="px-5 py-3 text-right"><a href="/donations/${d.id}" data-link class="text-xs font-semibold text-dash-primary hover:underline">Details</a></td>
                      </tr>`).join('')}
                  </tbody>
                </table>
              </div>` : `<div class="p-10 text-center text-sm text-text-muted">No donations yet. Create your first donation to get started!</div>`}
          </div>
        </div>`;
      app.innerHTML = PBShell.renderDashboard('Dashboard', html);
      PB.refreshIcons();
    } catch (err) {
      app.innerHTML = PBShell.renderDashboard('Dashboard', `<div class="pb-card p-6 text-rose-600 text-sm">${PB.escapeHtml(err.message)}</div>`);
    }
  }

  function renderCreateDonation(app) {
    const presetCat = new URLSearchParams(location.search).get('category') === 'clothes' ? 'clothes' : 'food';
    const html = `
      <div class="max-w-2xl mx-auto pb-card p-6 md:p-8">
        <h2 class="font-serif text-2xl font-bold mb-1">Create a Donation</h2>
        <p class="text-sm text-text-muted mb-6">Share details so nearby verified volunteers can claim and pick up quickly.</p>
        <form id="create-donation-form" class="space-y-4">
          <div class="grid grid-cols-2 gap-3">
            <label class="cursor-pointer"><input type="radio" name="category" value="food" ${presetCat === 'food' ? 'checked' : ''} class="peer sr-only" /><div class="p-3 rounded-xl border-2 border-border text-center text-sm font-bold peer-checked:border-[#6d45bd] peer-checked:bg-dash-primary-soft peer-checked:text-dash-primary">🍲 Food</div></label>
            <label class="cursor-pointer"><input type="radio" name="category" value="clothes" ${presetCat === 'clothes' ? 'checked' : ''} class="peer sr-only" /><div class="p-3 rounded-xl border-2 border-border text-center text-sm font-bold peer-checked:border-[#6d45bd] peer-checked:bg-dash-primary-soft peer-checked:text-dash-primary">🧥 Clothes</div></label>
          </div>
          <div><label class="block text-xs font-bold uppercase text-text-secondary mb-1">Title *</label><input name="title" required placeholder="e.g. Fresh Cooked Biryani — 20 Boxes" class="w-full px-4 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary" /></div>
          <div class="grid sm:grid-cols-2 gap-4">
            <div><label class="block text-xs font-bold uppercase text-text-secondary mb-1">Quantity *</label><input name="quantity" type="number" min="1" value="10" required class="w-full px-4 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary" /></div>
            <div><label class="block text-xs font-bold uppercase text-text-secondary mb-1">Unit</label><input name="unit" value="${presetCat === 'food' ? 'meals' : 'items'}" class="w-full px-4 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary" /></div>
          </div>
          <div class="grid sm:grid-cols-2 gap-4">
            <div><label class="block text-xs font-bold uppercase text-text-secondary mb-1">Area / Zone *</label><input name="area" required value="${PB.escapeHtml(PB.State.user?.area || '')}" placeholder="e.g. Dhanmondi" class="w-full px-4 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary" /></div>
            <div><label class="block text-xs font-bold uppercase text-text-secondary mb-1">Expiry / Best Before</label><input name="expiry_time" type="datetime-local" class="w-full px-4 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary" /></div>
          </div>
          <div><label class="block text-xs font-bold uppercase text-text-secondary mb-1">Pickup Address</label><input name="pickup_address" placeholder="House, Road, Block, Landmark" class="w-full px-4 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary" /></div>
          <div><label class="block text-xs font-bold uppercase text-text-secondary mb-1">Description</label><textarea name="description" rows="3" placeholder="Packaging notes, allergen info, pickup instructions..." class="w-full px-4 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary"></textarea></div>
          <div><label class="block text-xs font-bold uppercase text-text-secondary mb-1">Photo (optional, magic-byte verified)</label><input id="donation-photo" type="file" accept="image/*" class="w-full text-xs text-text-muted" /></div>
          <button type="submit" class="w-full py-3 rounded-xl text-white font-bold text-sm shadow-md" style="background:linear-gradient(90deg,#35206f,#6d45bd)">Post Donation</button>
        </form>
      </div>`;
    app.innerHTML = PBShell.renderDashboard('New Donation', html);
    PB.refreshIcons();

    document.getElementById('create-donation-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      const body = Object.fromEntries(fd.entries());
      const fileInput = document.getElementById('donation-photo');
      try {
        if (fileInput && fileInput.files[0]) {
          const up = new FormData();
          up.append('image', fileInput.files[0]);
          const upRes = await PB.api('/uploads/donation', { method: 'POST', body: up });
          body.image_url = upRes.data?.url;
        }
        const res = await PB.api('/donations', { method: 'POST', body });
        PB.toast('Donation posted! Nearby volunteers can now claim it.', 'success');
        PBApp.navigate(`/donations/${res.data.id}`);
      } catch (err) { PB.toast(err.message, 'error'); }
    });
  }

  async function renderMyDonations(app) {
    app.innerHTML = PBShell.renderDashboard('My Donations', `<div class="py-12 text-center text-sm text-text-muted">Loading...</div>`);
    try {
      const res = await PB.api('/donations/my-history?limit=100');
      const items = res.data || [];
      const html = `
        <div class="space-y-4">
          <div class="flex flex-wrap items-center justify-between gap-3">
            <h2 class="font-serif text-xl font-bold">My Donations (${items.length})</h2>
            <a href="/donation/create" data-link class="px-4 py-2 rounded-xl bg-[#6d45bd] text-white text-xs font-bold">+ New Donation</a>
          </div>
          ${items.length ? `<div class="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
            ${items.map(d => `
              <div class="pb-card p-5 flex flex-col justify-between pb-hover-lift">
                <div>
                  <div class="flex items-start justify-between gap-2 mb-2">
                    <h3 class="font-bold text-sm">${PB.escapeHtml(d.title)}</h3>
                    ${PB.statusBadge(d.status)}
                  </div>
                  <p class="text-xs text-text-muted mb-3">${PB.escapeHtml(d.area)} · ${d.quantity} ${PB.escapeHtml(d.unit || '')} · ${PB.formatDate(d.created_at)}</p>
                  ${d.volunteer_name ? `<p class="text-xs text-dash-primary font-medium">Volunteer: ${PB.escapeHtml(d.volunteer_name)}</p>` : `<p class="text-xs text-text-muted italic">Waiting for a volunteer...</p>`}
                </div>
                <div class="mt-4 pt-3 border-t border-border flex justify-between items-center">
                  <a href="/donations/${d.id}" data-link class="text-xs font-bold text-dash-primary hover:underline">Manage →</a>
                  ${d.volunteer_id ? `<a href="/messages?donation=${d.id}" data-link class="text-xs font-semibold text-text-secondary hover:text-dash-primary">Chat</a>` : ''}
                </div>
              </div>`).join('')}
          </div>` : `<div class="pb-card p-12 text-center text-sm text-text-muted">You haven't posted any donations yet.</div>`}
        </div>`;
      app.innerHTML = PBShell.renderDashboard('My Donations', html);
      PB.refreshIcons();
    } catch (err) {
      app.innerHTML = PBShell.renderDashboard('My Donations', `<div class="pb-card p-6 text-rose-600 text-sm">${PB.escapeHtml(err.message)}</div>`);
    }
  }

  async function renderSavedAddresses(app) {
    const res = await PB.api('/saved-addresses').catch(() => ({ data: [] }));
    const rows = res.data || [];
    const labelIcon = (l) => l === 'office' ? 'building-2' : (l === 'home' ? 'home' : 'map-pin');
    const html = `
      <div class="max-w-5xl mx-auto px-1 sm:px-2 space-y-6">
        <!-- Hero Banner -->
        <div class="rounded-2xl p-6 md:p-7 bg-gradient-to-r from-[#241246] via-[#35206f] to-[#6d45bd] text-white shadow-lg flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div class="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white/15 border border-white/20 text-[10px] font-mono uppercase tracking-wider mb-2">
              <i data-lucide="map-pin" class="w-3 h-3"></i> Pickup Locations
            </div>
            <h2 class="font-serif text-2xl font-bold">Saved Addresses</h2>
            <p class="text-xs sm:text-sm text-white/80 mt-1">Manage your favorite pickup points for faster food &amp; clothing donations.</p>
          </div>
          <div class="px-4 py-3 rounded-2xl bg-white/10 border border-white/20 text-center shrink-0">
            <div class="text-2xl font-extrabold tabular-nums">${rows.length}</div>
            <div class="text-[10px] uppercase tracking-wider text-white/70">Saved Points</div>
          </div>
        </div>

        <div class="grid lg:grid-cols-12 gap-6 items-start">
          <!-- Add Form -->
          <div class="lg:col-span-5 pb-card p-6 border-t-4 border-t-[#6d45bd]">
            <div class="flex items-center gap-2.5 mb-4">
              <div class="w-9 h-9 rounded-xl bg-dash-primary-soft text-dash-primary flex items-center justify-center"><i data-lucide="plus-circle" class="w-4 h-4"></i></div>
              <div>
                <h3 class="font-bold text-sm text-text-primary">Add New Address</h3>
                <p class="text-[11px] text-text-muted">Volunteers will see this after claiming</p>
              </div>
            </div>
            <form id="addr-form" class="space-y-3.5">
              <div>
                <label class="block text-[11px] font-bold uppercase tracking-wider text-text-secondary mb-1">Label</label>
                <input name="label" required placeholder="Home, Office, Restaurant..." class="w-full px-3.5 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary focus:ring-2 focus:ring-dash-primary/15" />
              </div>
              <div>
                <label class="block text-[11px] font-bold uppercase tracking-wider text-text-secondary mb-1">Area / Zone</label>
                <input name="area" required placeholder="e.g. Dhanmondi, Mirpur" class="w-full px-3.5 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary focus:ring-2 focus:ring-dash-primary/15" />
              </div>
              <div>
                <label class="block text-[11px] font-bold uppercase tracking-wider text-text-secondary mb-1">Full Street Address</label>
                <textarea name="address" rows="3" required placeholder="House, Road, Block, Landmark..." class="w-full px-3.5 py-2.5 rounded-xl bg-page border border-border text-sm focus:outline-none focus:border-dash-primary focus:ring-2 focus:ring-dash-primary/15"></textarea>
              </div>
              <label class="flex items-center gap-2 text-xs font-medium text-text-secondary cursor-pointer">
                <input type="checkbox" name="is_default" value="1" class="w-4 h-4 rounded accent-[#6d45bd]" />
                Set as default pickup address
              </label>
              <button type="submit" class="w-full py-2.5 rounded-xl text-white text-xs font-bold shadow-md hover:opacity-95 transition-opacity inline-flex items-center justify-center gap-2" style="background:linear-gradient(90deg,#35206f,#6d45bd)">
                <i data-lucide="bookmark-plus" class="w-4 h-4"></i> Save Address
              </button>
            </form>
          </div>

          <!-- Saved List -->
          <div class="lg:col-span-7 space-y-3.5">
            ${rows.map(a => `
              <div class="pb-card p-5 pb-hover-lift flex items-start gap-4 ${a.is_default ? 'ring-2 ring-[#6d45bd]/30' : ''}">
                <div class="w-11 h-11 rounded-2xl shrink-0 flex items-center justify-center ${a.is_default ? 'bg-[#35206f] text-white' : 'bg-dash-primary-soft text-dash-primary'}">
                  <i data-lucide="${labelIcon(a.label)}" class="w-5 h-5"></i>
                </div>
                <div class="flex-1 min-w-0">
                  <div class="flex flex-wrap items-center gap-2">
                    <span class="font-bold text-sm capitalize text-text-primary">${PB.escapeHtml(a.custom_label || a.label)}</span>
                    ${a.is_default ? '<span class="inline-flex items-center gap-1 text-[10px] font-bold bg-emerald-100 text-emerald-700 dark:bg-emerald-900/40 dark:text-emerald-300 px-2 py-0.5 rounded-full"><i data-lucide="check-circle-2" class="w-3 h-3"></i> Default</span>' : ''}
                  </div>
                  <p class="text-xs font-semibold text-dash-primary mt-0.5">${PB.escapeHtml(a.area)}</p>
                  <p class="text-xs text-text-secondary mt-1 leading-relaxed">${PB.escapeHtml(a.address)}</p>
                </div>
                <div class="flex flex-col items-end gap-2 shrink-0">
                  ${!a.is_default ? `<button onclick="PBPagesDonor.setDefaultAddr(${a.id})" class="px-2.5 py-1 rounded-lg bg-surface-hover hover:bg-dash-primary-soft text-[11px] font-semibold text-dash-primary transition-colors">Set Default</button>` : ''}
                  <button onclick="PBPagesDonor.deleteAddr(${a.id})" class="px-2.5 py-1 rounded-lg text-[11px] font-semibold text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/40 transition-colors inline-flex items-center gap-1"><i data-lucide="trash-2" class="w-3 h-3"></i> Delete</button>
                </div>
              </div>`).join('') || `
              <div class="pb-card p-12 text-center">
                <div class="w-14 h-14 mx-auto rounded-2xl bg-dash-primary-soft text-dash-primary flex items-center justify-center mb-3"><i data-lucide="map-pin-off" class="w-6 h-6"></i></div>
                <h4 class="font-bold text-sm">No saved addresses yet</h4>
                <p class="text-xs text-text-muted mt-1">Add your first pickup point using the form on the left.</p>
              </div>`}
          </div>
        </div>
      </div>`;
    app.innerHTML = PBShell.renderDashboard('Saved Addresses', html);
    PB.refreshIcons();
    document.getElementById('addr-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      const body = Object.fromEntries(fd.entries());
      body.is_default = fd.get('is_default') === '1';
      try {
        await PB.api('/saved-addresses', { method: 'POST', body });
        PB.toast('Address saved!', 'success');
        renderSavedAddresses(app);
      } catch (err) { PB.toast(err.message, 'error'); }
    });
  }

  async function setDefaultAddr(id) {
    try { await PB.api(`/saved-addresses/${id}`, { method: 'PATCH', body: { is_default: true } }); PB.toast('Default address updated!', 'success'); renderSavedAddresses(document.getElementById('app')); }
    catch (err) { PB.toast(err.message, 'error'); }
  }

  async function deleteAddr(id) {
    try { await PB.api(`/saved-addresses/${id}`, { method: 'DELETE' }); PB.toast('Address deleted', 'info'); renderSavedAddresses(document.getElementById('app')); }
    catch (err) { PB.toast(err.message, 'error'); }
  }

  async function renderVolunteerDiscovery(app) {
    const res = await PB.api('/volunteer-discovery').catch(() => ({ data: [] }));
    const vols = res.data || [];
    const html = `
      <div class="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
        ${vols.map(v => `
          <div class="pb-card p-5 pb-hover-lift">
            <div class="flex items-center gap-3 mb-3">
              ${PB.avatarHtml(v.name, v.profile_photo, 'w-11 h-11 text-sm')}
              <div><div class="font-bold text-sm">${PB.escapeHtml(v.name)}</div><div class="text-xs text-text-muted">${PB.escapeHtml(v.area || 'Dhaka')} · ${PB.escapeHtml(v.vehicle_type)}</div></div>
            </div>
            <div class="flex items-center justify-between text-xs pt-3 border-t border-border">
              <span class="${v.is_online ? 'text-emerald-600 font-semibold' : 'text-text-muted'}">${v.is_online ? '● Online' : '○ Offline'}</span>
              <span>${v.completed_missions || 0} deliveries · ★ ${Number(v.avg_rating || 0).toFixed(1)}</span>
            </div>
          </div>`).join('') || `<div class="pb-card p-10 text-center text-sm text-text-muted sm:col-span-3">No volunteers found yet.</div>`}
      </div>`;
    app.innerHTML = PBShell.renderDashboard('Discover Volunteers', html);
    PB.refreshIcons();
  }

  async function renderMyPledges(app) {
    const res = await PB.api('/relief/pledges/mine').catch(() => ({ data: [] }));
    const rows = res.data || [];
    const html = `<div class="pb-card overflow-hidden">
      <div class="px-5 py-4 border-b border-border flex justify-between items-center"><h3 class="font-bold text-sm">My Relief Pledges</h3><a href="/relief" data-link class="text-xs font-semibold text-dash-primary hover:underline">Browse Relief Needs →</a></div>
      ${rows.length ? `<div class="divide-y divide-border">${rows.map(p => `<div class="p-4 flex justify-between items-center"><div><div class="font-bold text-sm">${PB.escapeHtml(p.item_name)} — ${p.pledged_quantity} ${PB.escapeHtml(p.unit)}</div><div class="text-xs text-text-muted">${PB.escapeHtml(p.incident_title)} (${PB.escapeHtml(p.district)})</div></div>${PB.statusBadge(p.status)}</div>`).join('')}</div>` : `<div class="p-10 text-center text-sm text-text-muted">No disaster relief pledges yet.</div>`}
    </div>`;
    app.innerHTML = PBShell.renderDashboard('My Relief Pledges', html);
    PB.refreshIcons();
  }

  window.PBPagesDonor = { renderDashboard, renderCreateDonation, renderMyDonations, renderSavedAddresses, setDefaultAddr, deleteAddr, renderVolunteerDiscovery, renderMyPledges };
})();
