/* ========================================
   Public Pages: Landing, Login, Register, Forgot & Reset Password
   Preserves the exact PortionBridge royal-violet visual design
   ======================================== */
(function () {
  const DEMO_STATS = { mealsDelivered: 1842, clothesDonated: 967, verifiedVolunteers: 312, activeZones: 8 };
  const ZONES = ['Dhanmondi', 'Gulshan', 'Uttara', 'Mirpur', 'Mohammadpur', 'Wari', 'Banani', 'Motijheel'];

  async function renderLanding(app) {
    app.innerHTML = `
      <div class="min-h-screen w-full bg-white text-[#1A1523] overflow-x-clip">
        ${PBShell.publicNavbar()}

        <!-- Hero Section -->
        <section class="relative pt-28 pb-20 lg:pb-28 overflow-hidden" style="background: linear-gradient(135deg, #f1e5f8 0%, #f8effb 47%, #efe8fa 100%)">
          <div class="absolute -top-36 right-[8%] w-[440px] h-[300px] rounded-full blur-3xl opacity-40 pointer-events-none" style="background:#e8c6ed; animation:float 9s ease-in-out infinite"></div>
          <div class="absolute top-48 -left-20 w-72 h-72 rounded-full blur-3xl opacity-25 pointer-events-none" style="background:#d9c8f1; animation:float 7s ease-in-out infinite reverse"></div>
          <div class="relative max-w-6xl mx-auto px-6 md:px-10 grid lg:grid-cols-2 gap-12 items-center">
            <div class="text-center lg:text-left">
              <div id="hero-badge" class="inline-flex items-center gap-2 font-mono text-[10px] font-semibold tracking-wider uppercase border border-[#6d45bd]/15 rounded-full px-4 py-1.5 mb-7 bg-white/50">
                <span class="relative flex h-2 w-2"><span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-500 opacity-75"></span><span class="relative inline-flex rounded-full h-2 w-2 bg-red-500"></span></span>
                <span id="hero-vol-text">A better way to move surplus forward</span>
              </div>
              <h1 class="font-serif text-5xl sm:text-6xl md:text-7xl leading-[1.03] tracking-tight text-[#1A1523]">
                Turn extra into<br/>
                <span class="italic bg-clip-text text-transparent" style="background-image:linear-gradient(90deg,#221244,#6d45bd,#221244); background-size:200% auto; animation:shimmerSweep 4s linear infinite">One tap</span>
                to the right hands.
              </h1>
              <p class="mt-7 text-[#35206f]/70 text-base md:text-lg leading-relaxed max-w-xl mx-auto lg:mx-0">
                PortionBridge connects donors with verified volunteers — so every meal and every shirt reaches its zone, tracked from pledge to delivery.
              </p>
              <div class="mt-9 flex flex-wrap items-center justify-center lg:justify-start gap-4">
                <a href="/register" data-link class="font-semibold px-6 py-3 rounded-xl text-white shadow-md hover:scale-105 transition-transform inline-flex items-center gap-2" style="background:linear-gradient(135deg,#221244,#6d45bd); animation:pulseGlow 2.4s ease-in-out infinite">
                  Donate food or clothes <i data-lucide="arrow-right" class="w-4 h-4"></i>
                </a>
                <a href="/register?role=volunteer" data-link class="font-semibold px-6 py-3 rounded-xl border border-[#35206f]/20 text-[#35206f] hover:bg-white/60 transition-colors inline-flex items-center gap-2">
                  Join as a volunteer <i data-lucide="arrow-up-right" class="w-4 h-4"></i>
                </a>
              </div>
            </div>

            <!-- Interactive 3D Tilt Preview Card -->
            <div id="hero-visual" class="hero-visual relative mx-auto w-full max-w-[500px]">
              <div class="hero-visual-orbit absolute -inset-5 rounded-[2.5rem] border border-white/65 pointer-events-none"></div>
              <div class="hero-visual-orbit-delayed absolute -inset-10 rounded-[3rem] border border-[#6d45bd]/10 pointer-events-none"></div>
              <div class="glass-panel relative rounded-[2rem] p-3">
                <div class="flex items-center justify-between rounded-2xl bg-[#35206f] px-4 py-3 text-white shadow-lg">
                  <div class="flex items-center gap-2">
                    <span class="flex h-8 w-8 items-center justify-center rounded-lg bg-white/15"><i data-lucide="utensils" class="w-4 h-4"></i></span>
                    <div><div class="text-[10px] uppercase tracking-widest text-white/60">PortionBridge</div><div class="text-sm font-semibold">Impact overview</div></div>
                  </div>
                  <span class="flex items-center gap-1.5 rounded-full bg-white/10 px-2.5 py-1 text-[10px] font-semibold"><span class="h-1.5 w-1.5 rounded-full bg-emerald-300"></span> Live</span>
                </div>
                <div class="grid grid-cols-2 gap-3 p-3 pt-4">
                  <div class="col-span-2 flex items-center justify-between rounded-2xl bg-[#f6effb] p-4">
                    <div>
                      <div class="text-[10px] font-semibold uppercase tracking-wider text-[#6d45bd]/70">Your next handover</div>
                      <div class="mt-1 text-lg font-bold text-[#35206f]">Food essentials</div>
                      <div class="mt-1 flex items-center gap-1 text-xs text-[#35206f]/60"><i data-lucide="map-pin" class="w-3.5 h-3.5"></i> Zone pickup in progress</div>
                    </div>
                    <div class="flex h-12 w-12 items-center justify-center rounded-2xl bg-white shadow-sm text-[#6d45bd]"><i data-lucide="arrow-right" class="w-5 h-5"></i></div>
                  </div>
                  <div class="rounded-2xl border border-[#6d45bd]/10 bg-white p-4 shadow-sm">
                    <div class="flex items-center justify-between mb-2"><span class="text-[10px] font-semibold uppercase text-[#35206f]/50">Progress</span><i data-lucide="zap" class="w-4 h-4 text-[#6d45bd]"></i></div>
                    <div class="text-2xl font-bold text-[#35206f]">84%</div>
                    <div class="mt-2 h-2 rounded-full bg-[#eee5f6] overflow-hidden"><div class="hero-progress h-full w-[84%] rounded-full bg-gradient-to-r from-[#6d45bd] to-[#b88de0]"></div></div>
                  </div>
                  <div class="rounded-2xl border border-[#6d45bd]/10 bg-white p-4 shadow-sm">
                    <div class="flex items-center justify-between mb-2"><span class="text-[10px] font-semibold uppercase text-[#35206f]/50">Connection</span><i data-lucide="hand-heart" class="w-4 h-4 text-[#6d45bd]"></i></div>
                    <div class="text-sm font-bold text-[#35206f]">Volunteer matched</div>
                    <div class="mt-2 flex -space-x-2">
                      <span class="flex h-7 w-7 items-center justify-center rounded-full border-2 border-white bg-[#6d45bd] text-[10px] font-bold text-white">A</span>
                      <span class="flex h-7 w-7 items-center justify-center rounded-full border-2 border-white bg-[#b88de0] text-[10px] font-bold text-white">R</span>
                      <span class="flex h-7 w-7 items-center justify-center rounded-full border-2 border-white bg-[#35206f] text-[10px] font-bold text-white">S</span>
                    </div>
                  </div>
                </div>
                <div class="hero-floating-note hidden lg:flex absolute -right-5 top-24 items-center gap-2 rounded-2xl border border-white/80 bg-white/95 px-3 py-2 shadow-xl">
                  <span class="flex h-8 w-8 items-center justify-center rounded-xl bg-emerald-50 text-emerald-600"><i data-lucide="check" class="w-4 h-4"></i></span>
                  <div><strong class="block text-xs text-[#35206f]">Pickup confirmed</strong><small class="text-[10px] text-[#35206f]/50">A moment ago</small></div>
                </div>
                <div class="hero-floating-note-delayed hidden lg:flex absolute -left-7 bottom-12 items-center gap-2 rounded-2xl border border-white/80 bg-white/95 px-3 py-2 shadow-xl">
                  <span class="flex h-8 w-8 items-center justify-center rounded-xl bg-[#f6effb] text-[#6d45bd]"><i data-lucide="shirt" class="w-4 h-4"></i></span>
                  <div><strong class="block text-xs text-[#35206f]">More than a donation</strong><small class="text-[10px] text-[#35206f]/50">A bridge to someone</small></div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <!-- Stats Section -->
        <section class="py-16 border-b border-black/5 bg-gradient-to-b from-transparent to-[#f5effb]/40">
          <div class="max-w-6xl mx-auto px-6 md:px-10 grid grid-cols-2 md:grid-cols-4 gap-8" id="stats-grid">
            ${[['mealsDelivered','Meals delivered','+','utensils'],['clothesDonated','Clothes donated','+','shirt'],['verifiedVolunteers','Verified volunteers','','hand-heart'],['activeZones','Active zones','','map-pin']].map(([k,l,s,ic]) => `
              <div class="flex flex-col items-center md:items-start text-center md:text-left">
                <span class="w-10 h-10 rounded-xl flex items-center justify-center mb-2 bg-[#6d45bd]/10 text-[#35206f]"><i data-lucide="${ic}" class="w-5 h-5"></i></span>
                <div class="font-serif text-4xl md:text-5xl font-bold text-[#35206f] tabular-nums" data-stat="${k}">—</div>
                <div class="text-sm font-medium text-slate-500 mt-1">${l}${s ? ` (${s})` : ''}</div>
              </div>
            `).join('')}
          </div>
        </section>

        <!-- Roles Section -->
        <section id="roles" class="py-24 max-w-6xl mx-auto px-6 md:px-10">
          <div class="text-center mb-12">
            <div class="font-mono text-xs mb-3 text-[#35206f] uppercase tracking-wider">How it works</div>
            <h2 class="font-serif text-4xl md:text-5xl">Built for every hand in the bridge.</h2>
          </div>
          <div class="grid md:grid-cols-3 gap-6">
            ${[
              ['Donor', 'utensils', 'Post surplus food or clothes in under a minute, track volunteer arrival live, and earn impact milestones.', '/register?role=donor', 'Start donating'],
              ['Volunteer', 'bike', 'Accept nearby pickups with race-safe atomic claiming, coordinate in teams, and deliver directly to families.', '/register?role=volunteer', 'Join as volunteer'],
              ['Disaster Relief', 'life-buoy', 'Monitor nationwide incidents on an interactive GIS map, pledge emergency items, and verify field deliveries.', '/relief', 'Open relief map'],
            ].map(([title, icon, desc, href, cta]) => `
              <div class="rounded-3xl p-7 border border-[#6d45bd]/12 bg-white shadow-sm pb-hover-lift flex flex-col justify-between">
                <div>
                  <div class="w-12 h-12 rounded-2xl bg-[#f5effb] text-[#6d45bd] flex items-center justify-center mb-5"><i data-lucide="${icon}" class="w-6 h-6"></i></div>
                  <h3 class="font-serif text-2xl font-bold text-[#35206f] mb-2">${title}</h3>
                  <p class="text-sm text-slate-600 leading-relaxed">${desc}</p>
                </div>
                <a href="${href}" data-link class="mt-6 inline-flex items-center gap-1.5 text-sm font-semibold text-[#6d45bd] hover:text-[#35206f]">${cta} <i data-lucide="arrow-right" class="w-4 h-4"></i></a>
              </div>
            `).join('')}
          </div>
        </section>

        <!-- Zones Coverage -->
        <section id="zones" class="py-20 bg-[#f8effb]/60">
          <div class="max-w-6xl mx-auto px-6 md:px-10 text-center">
            <div class="font-mono text-xs mb-3 text-[#35206f] uppercase tracking-wider">Active Coverage</div>
            <h2 class="font-serif text-3xl md:text-4xl mb-8">Serving neighborhoods across Dhaka &amp; beyond</h2>
            <div class="flex flex-wrap justify-center gap-3">
              ${ZONES.map(z => `<span class="px-4 py-2 rounded-full bg-white border border-[#6d45bd]/15 text-sm font-medium text-[#35206f] shadow-xs inline-flex items-center gap-2"><span class="w-2 h-2 rounded-full bg-emerald-500"></span>${z}</span>`).join('')}
            </div>
          </div>
        </section>

        <!-- Live Leaderboard -->
        <section id="leaderboard" class="py-24 max-w-5xl mx-auto px-6 md:px-10">
          <div class="text-center mb-10">
            <div class="font-mono text-xs mb-3 text-[#35206f] uppercase tracking-wider">Live Leaderboard</div>
            <h2 class="font-serif text-4xl md:text-5xl mb-3">Updating as you watch.</h2>
            <p class="text-slate-500 max-w-lg mx-auto">Real-time community champions making the biggest difference across zones.</p>
          </div>
          <div id="public-leaderboard" class="rounded-3xl bg-white border border-slate-200 shadow-sm overflow-hidden">
            <div class="p-8 text-center text-sm text-slate-400">Loading leaderboard...</div>
          </div>
        </section>

        ${PBShell.publicFooter()}
      </div>
    `;
    PB.refreshIcons();

    // Subtle 3D tilt on hero preview
    const visual = document.getElementById('hero-visual');
    if (visual) {
      visual.addEventListener('pointermove', (e) => {
        const r = visual.getBoundingClientRect();
        const x = ((e.clientX - r.left) / r.width - 0.5) * 6;
        const y = ((e.clientY - r.top) / r.height - 0.5) * -6;
        visual.style.setProperty('--tilt-x', `${y}deg`);
        visual.style.setProperty('--tilt-y', `${x}deg`);
      });
      visual.addEventListener('pointerleave', () => {
        visual.style.setProperty('--tilt-x', '0deg');
        visual.style.setProperty('--tilt-y', '0deg');
      });
    }

    function applyStats(s) {
      const data = s || DEMO_STATS;
      ['mealsDelivered', 'clothesDonated', 'verifiedVolunteers', 'activeZones'].forEach(k => {
        const el = document.querySelector(`[data-stat="${k}"]`);
        if (el) el.textContent = Number(data[k] ?? 0).toLocaleString();
      });
      const volEl = document.getElementById('hero-vol-text');
      if (volEl && data.verifiedVolunteers > 0) {
        volEl.textContent = `${data.verifiedVolunteers} volunteers active right now`;
      }
    }

    try {
      const res = await PB.api('/public/stats');
      const d = res.data || {};
      const hasAny = (d.mealsDelivered || d.clothesDonated || d.verifiedVolunteers);
      applyStats(hasAny ? d : DEMO_STATS);
    } catch { applyStats(DEMO_STATS); }

    PBWS.on('stats_updated', applyStats);

    try {
      const lb = await PB.api('/public/leaderboard?role=volunteer');
      const rows = lb.data || [];
      const wrap = document.getElementById('public-leaderboard');
      if (wrap) {
        if (!rows.length) {
          wrap.innerHTML = `<div class="p-10 text-center text-sm text-slate-500">No completed deliveries yet. Be the first champion on the board!</div>`;
        } else {
          wrap.innerHTML = rows.map((r, i) => `
            <div class="flex items-center justify-between px-6 py-4 border-b border-slate-100 last:border-0 hover:bg-[#f8effb]/40">
              <div class="flex items-center gap-4">
                <span class="w-8 h-8 rounded-full font-bold text-xs flex items-center justify-center ${i < 3 ? 'bg-[#35206f] text-white' : 'bg-slate-100 text-slate-600'}">#${i + 1}</span>
                ${PB.avatarHtml(r.name, r.profile_photo, 'w-9 h-9 text-xs')}
                <div><div class="font-semibold text-sm text-slate-900">${PB.escapeHtml(r.name)}</div><div class="text-xs text-slate-500">${PB.escapeHtml(r.area || 'Dhaka')}</div></div>
              </div>
              <div class="text-right">
                <div class="font-bold text-sm text-[#35206f]">${r.completed_missions || 0} deliveries</div>
                <div class="text-xs text-amber-600">★ ${Number(r.avg_rating || 0).toFixed(1)}</div>
              </div>
            </div>
          `).join('');
        }
      }
    } catch {}
  }

  function authShell(badge, title, subtitle, formHtml, footerHtml) {
    return `
      <div class="min-h-screen w-full bg-[#f8f7fb] flex items-center justify-center p-4 lg:p-6">
        <div class="w-full max-w-5xl rounded-3xl bg-white border border-slate-200 shadow-[0_20px_60px_-15px_rgba(53,32,111,0.14)] overflow-hidden grid grid-cols-1 lg:grid-cols-12">
          <section class="lg:col-span-5 p-6 lg:p-8 bg-gradient-to-br from-[#241246] via-[#35206f] to-[#1c0e39] text-white flex flex-col justify-between">
            <div>
              <a href="/" data-link class="inline-flex items-center gap-3 mb-6">
                <div class="h-10 w-10 rounded-2xl bg-white/10 border border-white/20 flex items-center justify-center">${PB.logoSvg('w-6 h-6')}</div>
                <div><div class="font-serif font-bold text-lg">PortionBridge</div><p class="text-[9px] uppercase tracking-wider text-[#d9c8f1] font-mono">Surplus Redistribution Network</p></div>
              </a>
              <h1 class="text-2xl lg:text-3xl font-serif font-extrabold leading-tight">Bridging <span class="text-[#e8c6ed]">surplus</span> with those <span class="underline decoration-[#6d45bd]">in need</span>.</h1>
              <p class="text-white/75 text-xs mt-3 leading-relaxed">Connect surplus food and clothing with communities powered by donors, volunteers, and verified local action.</p>
              <div class="mt-6 space-y-3">
                <div class="rounded-2xl p-3 border border-white/15 bg-white/10"><div class="text-xs font-bold">🍲 Meals Redirected</div><div class="text-[11px] text-[#d9c8f1]">Real-time zone tracking &amp; atomic claiming</div></div>
                <div class="rounded-2xl p-3 border border-white/15 bg-white/10"><div class="text-xs font-bold">🧥 Clothing &amp; Relief Drives</div><div class="text-[11px] text-[#d9c8f1]">GIS disaster response across 64 districts</div></div>
                <div class="rounded-2xl p-3 border border-white/15 bg-white/10"><div class="text-xs font-bold">💬 Live Chat &amp; Alerts</div><div class="text-[11px] text-[#d9c8f1]">Powered by Python Django Channels WebSockets</div></div>
              </div>
            </div>
            <div class="mt-8 pt-4 border-t border-white/15 flex items-center justify-between text-[10px] text-white/70">
              <span class="flex items-center gap-1.5"><span class="w-2 h-2 rounded-full bg-emerald-400"></span> Verified Network</span>
              <span class="font-mono">XAMPP MySQL</span>
            </div>
          </section>
          <section class="lg:col-span-7 p-6 lg:p-8 flex flex-col justify-center">
            <a href="/" data-link class="inline-flex items-center gap-1.5 text-xs font-semibold text-[#6d45bd] hover:text-[#35206f] mb-4 w-fit"><i data-lucide="arrow-left" class="w-3.5 h-3.5"></i> Back to Home</a>
            <div class="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[10px] font-semibold tracking-wider text-[#6d45bd] bg-[#f5effb] border border-[#6d45bd]/20 mb-2 uppercase font-mono w-fit">${badge}</div>
            <h2 class="text-2xl font-serif font-bold text-slate-900">${title}</h2>
            <p class="text-xs text-slate-500 mt-1 mb-5">${subtitle}</p>
            <div id="auth-error" class="hidden mb-4 p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs"></div>
            ${formHtml}
            <div class="mt-5 pt-4 border-t border-slate-100 text-center text-xs text-slate-600">${footerHtml}</div>
          </section>
        </div>
      </div>
    `;
  }

  function renderLogin(app) {
    app.innerHTML = authShell(
      'Welcome back',
      'Sign in to your account',
      'Continue creating real impact in your community.',
      `
      <form id="login-form" class="space-y-4">
        <div>
          <label class="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1">Email Address</label>
          <input name="email" type="email" required placeholder="you@domain.org" class="w-full px-4 py-2.5 bg-slate-50 border-2 border-slate-200 rounded-xl text-sm text-slate-900 focus:outline-none focus:border-[#6d45bd] focus:bg-white" />
        </div>
        <div>
          <div class="flex justify-between mb-1">
            <label class="block text-xs font-bold uppercase tracking-wider text-slate-700">Password</label>
            <a href="/forgot-password" data-link class="text-xs font-semibold text-[#6d45bd] hover:underline">Forgot password?</a>
          </div>
          <input name="password" type="password" required placeholder="Enter your password" class="w-full px-4 py-2.5 bg-slate-50 border-2 border-slate-200 rounded-xl text-sm text-slate-900 focus:outline-none focus:border-[#6d45bd] focus:bg-white" />
        </div>
        <button type="submit" class="w-full py-2.5 rounded-xl text-white font-bold text-sm shadow-md hover:opacity-95 transition-opacity" style="background:linear-gradient(90deg,#35206f,#4d2899,#6d45bd)">Sign in →</button>
      </form>`,
      `New to PortionBridge? <a href="/register" data-link class="font-bold text-[#6d45bd] hover:underline">Create an account</a>`
    );
    PB.refreshIcons();

    document.getElementById('login-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const errBox = document.getElementById('auth-error');
      errBox.classList.add('hidden');
      const fd = new FormData(e.target);
      try {
        const res = await PB.api('/auth/login', { method: 'POST', body: { email: fd.get('email'), password: fd.get('password') } });
        PB.setToken(res.data.accessToken);
        PB.State.user = res.data.user;
        PBWS.connectApp();
        PB.toast(`Welcome back, ${res.data.user.name}!`, 'success');
        PBApp.navigate(PB.getDashboardPath(res.data.user.role));
      } catch (err) {
        errBox.textContent = err.message;
        errBox.classList.remove('hidden');
      }
    });
  }

  function renderRegister(app) {
    const presetRole = new URLSearchParams(location.search).get('role') === 'volunteer' ? 'volunteer' : 'donor';
    app.innerHTML = authShell(
      'Get started',
      'Create your PortionBridge account',
      'Join donors and volunteers reducing waste across Bangladesh.',
      `
      <form id="register-form" class="space-y-3">
        <div class="grid grid-cols-2 gap-3">
          <label class="cursor-pointer"><input type="radio" name="role" value="donor" ${presetRole === 'donor' ? 'checked' : ''} class="peer sr-only" /><div class="p-2.5 rounded-xl border-2 text-center text-xs font-bold border-slate-200 text-slate-700 peer-checked:border-[#6d45bd] peer-checked:bg-[#f5effb] peer-checked:text-[#35206f]">🍲 I'm a Donor</div></label>
          <label class="cursor-pointer"><input type="radio" name="role" value="volunteer" ${presetRole === 'volunteer' ? 'checked' : ''} class="peer sr-only" /><div class="p-2.5 rounded-xl border-2 text-center text-xs font-bold border-slate-200 text-slate-700 peer-checked:border-[#6d45bd] peer-checked:bg-[#f5effb] peer-checked:text-[#35206f]">🤝 I'm a Volunteer</div></label>
        </div>
        <div class="flex items-center gap-3 p-2.5 rounded-xl bg-slate-50 border border-dashed border-slate-300">
          <div id="reg-photo-preview" class="w-12 h-12 rounded-full bg-gradient-to-br from-[#35206f] to-[#6d45bd] text-white flex items-center justify-center shrink-0 overflow-hidden shadow-sm">
            <i data-lucide="camera" class="w-5 h-5"></i>
          </div>
          <div class="flex-1 min-w-0">
            <label class="block text-xs font-bold text-slate-700">Profile Picture <span class="font-normal text-slate-400">(Optional)</span></label>
            <div class="flex items-center gap-2 mt-1">
              <label for="reg-photo-input" class="cursor-pointer px-2.5 py-1 rounded-lg bg-white border border-slate-200 hover:border-[#6d45bd] text-[11px] font-semibold text-[#35206f] transition-colors">Choose photo</label>
              <button type="button" id="reg-photo-clear" class="hidden text-[11px] font-semibold text-rose-600 hover:underline">Remove</button>
              <span id="reg-photo-name" class="text-[11px] text-slate-400 truncate">JPG, PNG or WebP (max 5MB)</span>
            </div>
            <input id="reg-photo-input" name="profile_photo" type="file" accept="image/jpeg,image/png,image/webp,image/gif" class="hidden" />
          </div>
        </div>
        <div class="grid sm:grid-cols-2 gap-3">
          <div><label class="block text-xs font-bold uppercase text-slate-700 mb-1">Full Name</label><input name="name" required placeholder="Your full name" class="w-full px-3.5 py-2 bg-slate-50 border-2 border-slate-200 rounded-xl text-sm text-slate-900 focus:outline-none focus:border-[#6d45bd]" /></div>
          <div><label class="block text-xs font-bold uppercase text-slate-700 mb-1">Area / Zone</label><input name="area" placeholder="e.g. Dhanmondi" class="w-full px-3.5 py-2 bg-slate-50 border-2 border-slate-200 rounded-xl text-sm text-slate-900 focus:outline-none focus:border-[#6d45bd]" /></div>
        </div>
        <div><label class="block text-xs font-bold uppercase text-slate-700 mb-1">Email Address</label><input name="email" type="email" required placeholder="you@domain.org" class="w-full px-3.5 py-2 bg-slate-50 border-2 border-slate-200 rounded-xl text-sm text-slate-900 focus:outline-none focus:border-[#6d45bd]" /></div>
        <div class="grid sm:grid-cols-2 gap-3">
          <div><label class="block text-xs font-bold uppercase text-slate-700 mb-1">Phone</label><input name="phone" placeholder="01XXXXXXXXX" class="w-full px-3.5 py-2 bg-slate-50 border-2 border-slate-200 rounded-xl text-sm text-slate-900 focus:outline-none focus:border-[#6d45bd]" /></div>
          <div><label class="block text-xs font-bold uppercase text-slate-700 mb-1">Password</label><input name="password" type="password" required minlength="6" placeholder="Min 6 characters" class="w-full px-3.5 py-2 bg-slate-50 border-2 border-slate-200 rounded-xl text-sm text-slate-900 focus:outline-none focus:border-[#6d45bd]" /></div>
        </div>
        <button type="submit" class="w-full py-2.5 rounded-xl text-white font-bold text-sm shadow-md hover:opacity-95" style="background:linear-gradient(90deg,#35206f,#4d2899,#6d45bd)">Create Account →</button>
      </form>`,
      `Already have an account? <a href="/login" data-link class="font-bold text-[#6d45bd] hover:underline">Sign in</a>`
    );
    PB.refreshIcons();

    const photoInput = document.getElementById('reg-photo-input');
    const photoPreview = document.getElementById('reg-photo-preview');
    const photoClear = document.getElementById('reg-photo-clear');
    const photoName = document.getElementById('reg-photo-name');
    photoInput.addEventListener('change', () => {
      const file = photoInput.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = (ev) => {
        photoPreview.innerHTML = `<img src="${ev.target.result}" alt="Preview" class="w-full h-full object-cover" />`;
      };
      reader.readAsDataURL(file);
      photoName.textContent = file.name;
      photoClear.classList.remove('hidden');
    });
    photoClear.addEventListener('click', () => {
      photoInput.value = '';
      photoPreview.innerHTML = `<i data-lucide="camera" class="w-5 h-5"></i>`;
      photoName.textContent = 'JPG, PNG or WebP (max 5MB)';
      photoClear.classList.add('hidden');
      PB.refreshIcons();
    });

    document.getElementById('register-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const errBox = document.getElementById('auth-error');
      errBox.classList.add('hidden');
      const fd = new FormData(e.target);
      try {
        const hasFile = photoInput && photoInput.files && photoInput.files[0];
        const res = await PB.api('/auth/register', {
          method: 'POST',
          body: hasFile ? fd : Object.fromEntries(fd.entries()),
        });
        PB.setToken(res.data.accessToken);
        PB.State.user = res.data.user;
        PBWS.connectApp();
        PB.toast('Account created successfully!', 'success');
        PBApp.navigate(PB.getDashboardPath(res.data.user.role));
      } catch (err) {
        errBox.textContent = err.message;
        errBox.classList.remove('hidden');
      }
    });
  }

  function renderForgotPassword(app) {
    app.innerHTML = authShell(
      'Account Recovery',
      'Reset your password',
      'Enter your email address and we will generate a reset link.',
      `<form id="fp-form" class="space-y-4">
        <input name="email" type="email" required placeholder="you@domain.org" class="w-full px-4 py-2.5 bg-slate-50 border-2 border-slate-200 rounded-xl text-sm text-slate-900 focus:outline-none focus:border-[#6d45bd]" />
        <button type="submit" class="w-full py-2.5 rounded-xl text-white font-bold text-sm" style="background:linear-gradient(90deg,#35206f,#6d45bd)">Send Reset Link</button>
      </form>`,
      `<a href="/login" data-link class="font-bold text-[#6d45bd] hover:underline">Back to Sign in</a>`
    );
    PB.refreshIcons();
    document.getElementById('fp-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const email = new FormData(e.target).get('email');
      try {
        const res = await PB.api('/auth/forgot-password', { method: 'POST', body: { email } });
        PB.toast(res.message, 'success');
      } catch (err) { PB.toast(err.message, 'error'); }
    });
  }

  window.PBPagesPublic = { renderLanding, renderLogin, renderRegister, renderForgotPassword };
})();
