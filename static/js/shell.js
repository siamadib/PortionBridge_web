/* ========================================
   PortionBridge Layout Shell:
   - Public Glass Navbar & Marquee Footer
   - Dashboard Layout (Collapsible Sidebar, Dark Admin Sidebar, TopNavbar, Notifications & Profile Dropdowns)
   ======================================== */
(function () {
  function publicNavbar() {
    const user = PB.State.user;
    const dash = user ? PB.getDashboardPath(user.role) : '/login';
    return `
      <header class="fixed top-0 inset-x-0 z-50 px-4 pt-4 md:px-6">
        <div class="glass-panel max-w-5xl mx-auto flex items-center justify-between px-4 md:px-5 h-12 rounded-2xl">
          <a href="/" data-link class="flex items-center gap-2 font-serif text-sm md:text-base font-semibold text-[#35206f]">
            ${PB.logoSvg('w-7 h-7')}
            PortionBridge
          </a>
          <nav class="hidden md:flex items-center gap-7 font-mono text-[10px] uppercase tracking-wider text-[#35206f]/70">
            <a href="/#roles" class="hover:opacity-70">Roles</a>
            <a href="/#zones" class="hover:opacity-70">Zones</a>
            <a href="/#leaderboard" class="hover:opacity-70">Leaderboard</a>
            <a href="/relief" data-link class="hover:opacity-70">Relief</a>
          </nav>
          <div class="flex items-center gap-2.5">
            ${user ? `
              <a href="${dash}" data-link class="text-xs font-semibold px-3.5 py-1.5 rounded-xl border border-[#35206f]/15 text-[#35206f] hover:border-[#35206f]/35 transition-colors">Dashboard</a>
              <button onclick="PBApp.logout()" class="text-xs font-semibold px-3 py-1.5 rounded-xl bg-rose-50 text-rose-600 hover:bg-rose-100">Logout</button>
            ` : `
              <a href="/login" data-link class="hidden sm:inline-block text-xs font-semibold px-3.5 py-2 rounded-xl border border-[#35206f]/15 text-[#35206f] hover:border-[#35206f]/35 transition-colors">Login</a>
              <a href="/register" data-link class="text-white text-xs font-semibold px-4 py-2 rounded-xl transition-transform hover:scale-105 shadow-sm" style="background: linear-gradient(135deg, #221244, #6d45bd)">Donate now</a>
            `}
          </div>
        </div>
      </header>
    `;
  }

  function publicFooter() {
    const marqueeText = 'Connecting donors and volunteers so spare food and clothes reach the right zone, every time.';
    const items = Array(6).fill(marqueeText).map(t => `<span class="flex items-center gap-8 font-serif font-bold text-lg md:text-2xl text-white">${t}<span class="text-[#b88de0]">✦</span></span>`).join('');
    return `
      <footer style="background:#221244" class="text-white">
        <div class="relative overflow-hidden py-5 border-b border-white/10">
          <div class="flex items-center gap-10 whitespace-nowrap" style="width:max-content; animation: scrollx-ltr-to-rtl 30s linear infinite">${items}</div>
        </div>
        <div class="max-w-6xl mx-auto px-6 md:px-10 pt-14 pb-10">
          <div class="grid md:grid-cols-[2.5fr_1fr_1fr] gap-10 pb-10">
            <div>
              <div class="flex items-center gap-2 font-serif text-lg font-medium mb-4">${PB.logoSvg('w-7 h-7')} PortionBridge</div>
              <p class="text-sm text-white/60 leading-relaxed max-w-md">A youth-led platform turning spare meals and clothes into tracked deliveries, zone by zone — powered by Python, Django, Tailwind &amp; XAMPP MySQL.</p>
            </div>
            <div>
              <div class="font-mono text-[11px] font-semibold tracking-wider text-white/40 mb-4">NAVIGATE</div>
              <div class="flex flex-col gap-2 text-sm text-white/70">
                <a href="/#roles" class="hover:text-white">Roles</a>
                <a href="/#leaderboard" class="hover:text-white">Leaderboard</a>
                <a href="/relief" data-link class="hover:text-white">Disaster Relief</a>
              </div>
            </div>
            <div class="md:text-right">
              <div class="font-mono text-[11px] font-semibold tracking-wider text-white/40 mb-4">REACH US</div>
              <div class="flex flex-col gap-2 text-sm text-white/60">
                <span>Wari, Dhaka</span>
                <span>Bangladesh</span>
              </div>
            </div>
          </div>
          <div class="border-t border-dashed border-white/15 pt-6 flex flex-wrap items-center justify-between gap-5">
            <div class="flex items-center gap-6 text-sm">
              <a href="/#roles" class="text-white font-semibold hover:text-[#e8c6ed]">Donors</a>
              <a href="/#roles" class="text-white/60 hover:text-[#e8c6ed] font-medium">Volunteers</a>
            </div>
            <a href="/register" data-link class="inline-flex items-center gap-2 bg-white text-[#35206f] text-sm font-semibold px-6 py-2.5 rounded-full hover:scale-105 transition-transform shadow-sm">Donate</a>
          </div>
          <div class="mt-8 pt-6 border-t border-white/10 text-xs text-white/35">© 2026 PortionBridge. All rights reserved.</div>
        </div>
      </footer>
    `;
  }

  function navGroupsForRole(role) {
    const nBadge = PB.State.unreadNotifications > 0 ? PB.State.unreadNotifications : null;
    const mBadge = PB.State.unreadMessages > 0 ? (PB.State.unreadMessages > 99 ? '99+' : PB.State.unreadMessages) : null;

    if (role === 'admin') {
      return [
        { label: null, items: [
          { title: 'Dashboard', icon: 'layout-dashboard', path: '/admin/dashboard' },
          { title: 'Disaster Relief', icon: 'life-buoy', path: '/relief' },
          { title: 'Disaster Alerts', icon: 'siren', path: '/admin/alerts' },
        ]},
        { label: 'Operations', items: [
          { title: 'Users', icon: 'users', path: '/admin/users' },
          { title: 'Donations', icon: 'package', path: '/admin/donations' },
          { title: 'Volunteers & Teams', icon: 'hand-heart', path: '/admin/volunteers-teams' },
          { title: 'Live Operations', icon: 'activity', path: '/admin/live-operations' },
        ]},
        { label: 'Moderation', items: [
          { title: 'Reports', icon: 'file-text', path: '/admin/reports' },
          { title: 'Support Inbox', icon: 'headset', path: '/admin/support' },
        ]},
        { label: 'System', items: [
          { title: 'Audit Logs', icon: 'scroll-text', path: '/admin/audit-logs' },
          { title: 'Announcements', icon: 'bell', path: '/admin/notifications', badge: nBadge },
          { title: 'Settings', icon: 'settings', path: '/admin/settings' },
        ]},
      ];
    }

    if (role === 'volunteer') {
      return [
        { label: null, items: [
          { title: 'Dashboard', icon: 'layout-dashboard', path: '/volunteer/dashboard' },
          { title: 'Find Opportunities', icon: 'compass', path: '/volunteer/opportunities' },
          { title: 'Active Missions', icon: 'list-checks', path: '/volunteer/active-missions' },
          { title: 'My Team', icon: 'users', path: '/volunteer/team' },
          { title: 'Mission History', icon: 'history', path: '/volunteer/history' },
          { title: 'Disaster Relief', icon: 'life-buoy', path: '/relief' },
        ]},
        { label: null, items: [
          { title: 'Leaderboard', icon: 'trophy', path: '/volunteer/leaderboard' },
        ]},
        { label: null, items: [
          { title: 'Messages', icon: 'message-square', path: '/messages', badge: mBadge },
          { title: 'Notifications', icon: 'bell', path: '/notifications', badge: nBadge },
          { title: 'Support', icon: 'headset', path: '/support' },
          { title: 'Profile', icon: 'user', path: '/volunteer/profile' },
        ]},
      ];
    }

    return [
      { label: null, items: [
        { title: 'Dashboard', icon: 'layout-dashboard', path: '/donor/dashboard' },
        { title: 'Donate Food', icon: 'utensils', path: '/donation/create?category=food' },
        { title: 'Donate Clothes', icon: 'shirt', path: '/donation/create?category=clothes' },
        { title: 'My Donations', icon: 'package', path: '/donor/my-donations' },
        { title: 'Discover Volunteers', icon: 'compass', path: '/donor/discover-volunteers' },
        { title: 'Disaster Relief', icon: 'life-buoy', path: '/relief' },
        { title: 'My Relief Pledges', icon: 'hand-heart', path: '/donor/relief-pledges' },
      ]},
      { label: null, items: [
        { title: 'Leaderboard', icon: 'trophy', path: '/donor/leaderboard' },
        { title: 'Saved Addresses', icon: 'map-pin', path: '/donor/addresses' },
      ]},
      { label: null, items: [
        { title: 'Messages', icon: 'message-square', path: '/messages', badge: mBadge },
        { title: 'Notifications', icon: 'bell', path: '/notifications', badge: nBadge },
        { title: 'Support', icon: 'headset', path: '/support' },
        { title: 'Profile', icon: 'user', path: '/donor/profile' },
      ]},
    ];
  }

  function renderDashboard(title, contentHtml) {
    const user = PB.State.user;
    if (!user) return '';
    const isAdmin = user.role === 'admin';
    const current = location.pathname + location.search;
    const collapsed = PB.State.sidebarCollapsed;
    const groups = navGroupsForRole(user.role);

    const navHtml = groups.map((g, gi) => `
      ${gi > 0 ? `<div class="my-2 mx-1 border-t ${isAdmin ? 'border-white/10' : 'border-border/60'}"></div>` : ''}
      ${isAdmin && g.label && !collapsed ? `<p class="px-3 mb-1.5 text-[9px] font-bold uppercase tracking-widest text-white/35">${g.label}</p>` : ''}
      <div class="space-y-0.5">
        ${g.items.map(item => {
          const active = current === item.path || (item.path.indexOf('?') === -1 && location.pathname === item.path);
          return `<a href="${item.path}" data-link class="relative flex items-center gap-3 px-3 py-2 rounded-xl text-xs font-medium transition-all ${
            active
              ? (isAdmin ? 'bg-white/10 text-white font-semibold' : 'bg-dash-primary-soft text-dash-primary font-semibold')
              : (isAdmin ? 'text-white/60 hover:bg-white/10 hover:text-white' : 'text-text-secondary hover:bg-surface-hover hover:text-text-primary')
          } ${collapsed ? 'justify-center px-0' : ''}">
            ${active && !collapsed ? `<span class="absolute left-0 top-2 bottom-2 w-1 rounded-r-full ${isAdmin ? 'bg-violet-400' : 'bg-dash-primary'}"></span>` : ''}
            <i data-lucide="${item.icon}" class="w-4 h-4 shrink-0"></i>
            ${!collapsed ? `<span class="flex-1 truncate">${PB.escapeHtml(item.title)}</span>${item.badge ? `<span class="bg-rose-500 text-white text-[9px] font-bold px-1.5 py-0.5 rounded-full">${item.badge}</span>` : ''}` : ''}
          </a>`;
        }).join('')}
      </div>
    `).join('');

    const sidebarBg = isAdmin ? 'bg-slate-900 border-white/10' : 'bg-surface border-border';

    return `
      <div class="min-h-screen bg-page transition-colors duration-200">
        <!-- Mobile Sidebar Overlay -->
        <div id="mobile-overlay" onclick="PBApp.toggleMobileSidebar(false)" class="fixed inset-0 bg-black/50 z-40 lg:hidden ${PB.State.sidebarOpen ? '' : 'hidden'}"></div>

        <!-- Desktop & Mobile Sidebar -->
        <aside id="pb-sidebar" class="fixed left-0 top-0 h-full border-r z-50 flex flex-col transition-all duration-200 ${sidebarBg} ${collapsed ? 'w-16' : 'w-60'} ${PB.State.sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}">
          <div class="flex items-center h-16 px-4 border-b ${isAdmin ? 'border-white/10' : 'border-border'} ${collapsed ? 'justify-center px-0' : 'justify-between'}">
            ${!collapsed ? `<a href="/" data-link class="flex items-center gap-2.5 min-w-0">${PB.logoSvg('w-7 h-7 shrink-0')}<span class="font-bold text-sm truncate ${isAdmin ? 'text-white' : 'text-text-primary'}">PortionBridge</span></a>` : ''}
            <button onclick="PBApp.toggleSidebar()" class="hidden lg:block p-1.5 rounded-lg ${isAdmin ? 'text-white/60 hover:bg-white/10' : 'text-text-secondary hover:bg-surface-hover'}" title="Toggle sidebar"><i data-lucide="menu" class="w-4 h-4"></i></button>
            <button onclick="PBApp.toggleMobileSidebar(false)" class="lg:hidden p-1.5 rounded-lg ${isAdmin ? 'text-white/60 hover:bg-white/10' : 'text-text-secondary hover:bg-surface-hover'}"><i data-lucide="x" class="w-4 h-4"></i></button>
          </div>
          ${isAdmin && !collapsed ? `
            <div class="mx-3 mt-3 mb-1 flex items-center gap-2 px-3 py-1.5 rounded-lg bg-violet-500/15 border border-violet-500/20">
              <span class="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
              <span class="text-[10px] font-bold text-violet-300 uppercase tracking-widest">Admin Panel</span>
            </div>` : ''}
          <nav class="flex-1 overflow-y-auto py-3 px-2.5">${navHtml}</nav>
          <div class="px-2.5 py-2 border-t ${isAdmin ? 'border-white/10' : 'border-border'}">
            <button onclick="PBApp.logout()" class="flex items-center gap-3 px-3 py-2 rounded-xl w-full text-xs font-medium ${isAdmin ? 'text-red-400 hover:bg-white/10' : 'text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/30'} ${collapsed ? 'justify-center px-0' : ''}">
              <i data-lucide="log-out" class="w-4 h-4 shrink-0"></i>
              ${!collapsed ? '<span>Logout</span>' : ''}
            </button>
          </div>
          ${!collapsed ? `
            <div class="p-3 border-t ${isAdmin ? 'border-white/10' : 'border-border'} flex items-center gap-2.5">
              ${PB.avatarHtml(user.name, user.profile_photo, 'w-8 h-8 text-xs')}
              <div class="min-w-0 flex-1">
                <p class="text-xs font-bold truncate ${isAdmin ? 'text-white' : 'text-text-primary'}">${PB.escapeHtml(user.name)}</p>
                <p class="text-[10px] capitalize truncate ${isAdmin ? 'text-white/50' : 'text-text-muted'}">${PB.escapeHtml(user.role)} Account</p>
              </div>
            </div>` : ''}
        </aside>

        <!-- Main Area -->
        <div class="transition-all duration-200 ${collapsed ? 'lg:ml-16' : 'lg:ml-60'}">
          <header class="sticky top-0 z-20 h-14 border-b backdrop-blur-sm ${isAdmin ? 'bg-slate-900/95 border-white/10 text-white' : 'bg-surface/95 border-border'}">
            <div class="flex items-center justify-between h-full px-4 md:px-6 gap-4">
              <div class="flex items-center gap-3">
                <button onclick="PBApp.toggleMobileSidebar(true)" class="lg:hidden p-1.5 rounded-md ${isAdmin ? 'hover:bg-white/10' : 'hover:bg-surface-hover'}"><i data-lucide="menu" class="w-4 h-4"></i></button>
                <h1 class="text-sm font-bold">${PB.escapeHtml(title)}</h1>
                ${isAdmin ? `<span class="hidden sm:inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-violet-500/20 border border-violet-500/30 text-[10px] font-bold text-violet-300 uppercase">Admin</span>` : ''}
              </div>
              <div class="flex items-center gap-1.5">
                <a href="/messages" data-link class="relative p-2 rounded-lg ${isAdmin ? 'hover:bg-white/10 text-white/70' : 'hover:bg-surface-hover text-text-secondary'}" title="Messages">
                  <i data-lucide="message-square" class="w-4 h-4"></i>
                  <span id="nav-msg-badge" class="${PB.State.unreadMessages > 0 ? '' : 'hidden'} absolute -top-0.5 -right-0.5 min-w-[16px] h-4 px-1 flex items-center justify-center bg-rose-500 text-white text-[9px] font-bold rounded-full">${PB.State.unreadMessages}</span>
                </a>
                <a href="${isAdmin ? '/admin/notifications' : '/notifications'}" data-link class="relative p-2 rounded-lg ${isAdmin ? 'hover:bg-white/10 text-white/70' : 'hover:bg-surface-hover text-text-secondary'}" title="Notifications">
                  <i data-lucide="bell" class="w-4 h-4"></i>
                  <span id="nav-notif-badge" class="${PB.State.unreadNotifications > 0 ? '' : 'hidden'} absolute top-1.5 right-1.5 w-2 h-2 bg-rose-500 rounded-full"></span>
                </a>
                <button onclick="PB.toggleDarkMode(); PBApp.rerender()" class="p-2 rounded-lg ${isAdmin ? 'hover:bg-white/10 text-white/70' : 'hover:bg-surface-hover text-text-secondary'}" title="Toggle theme">
                  <i data-lucide="${PB.State.darkMode ? 'sun' : 'moon'}" class="w-4 h-4"></i>
                </button>
                <div class="pl-1">${PB.avatarHtml(user.name, user.profile_photo, 'w-7 h-7 text-xs')}</div>
              </div>
            </div>
          </header>
          <main class="p-4 md:p-6 lg:p-8 max-w-screen-2xl mx-auto animate-fade-in">
            ${contentHtml}
          </main>
        </div>
      </div>
    `;
  }

  PBWS.on('badge_update', () => {
    const nb = document.getElementById('nav-notif-badge');
    if (nb) nb.classList.toggle('hidden', PB.State.unreadNotifications <= 0);
    const mb = document.getElementById('nav-msg-badge');
    if (mb) {
      mb.classList.toggle('hidden', PB.State.unreadMessages <= 0);
      mb.textContent = PB.State.unreadMessages > 99 ? '99+' : String(PB.State.unreadMessages);
    }
  });

  window.PBShell = { publicNavbar, publicFooter, renderDashboard };
})();
