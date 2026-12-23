/* ========================================
   PortionBridge SPA Router & Application Bootstrap
   ======================================== */
(function () {
  function navigate(path) {
    if (location.pathname + location.search !== path) {
      history.pushState({}, '', path);
    }
    PB.State.sidebarOpen = false;
    route();
    window.scrollTo({ top: 0, behavior: 'instant' });
  }

  async function logout() {
    try { await PB.api('/auth/logout', { method: 'POST' }); } catch {}
    PBWS.disconnectApp();
    PB.setToken(null);
    PB.State.user = null;
    PB.toast('Logged out successfully.', 'info');
    navigate('/login');
  }

  function toggleSidebar() {
    PB.State.sidebarCollapsed = !PB.State.sidebarCollapsed;
    route();
  }

  function toggleMobileSidebar(open) {
    PB.State.sidebarOpen = !!open;
    const sb = document.getElementById('pb-sidebar');
    const ov = document.getElementById('mobile-overlay');
    if (sb) sb.classList.toggle('-translate-x-full', !PB.State.sidebarOpen);
    if (ov) ov.classList.toggle('hidden', !PB.State.sidebarOpen);
  }

  function requireAuth(role = null) {
    if (!PB.State.user) { navigate('/login'); return false; }
    if (role && PB.State.user.role !== role) {
      PB.toast('Access restricted for your account role.', 'warning');
      navigate(PB.getDashboardPath(PB.State.user.role));
      return false;
    }
    return true;
  }

  function route() {
    const app = document.getElementById('app');
    if (!app) return;
    const p = location.pathname;

    // Public
    if (p === '/') return PBPagesPublic.renderLanding(app);
    if (p === '/login') return PBPagesPublic.renderLogin(app);
    if (p === '/register') return PBPagesPublic.renderRegister(app);
    if (p === '/forgot-password' || p === '/reset-password') return PBPagesPublic.renderForgotPassword(app);
    if (p === '/relief' || p.startsWith('/relief/')) return PBPagesShared.renderRelief(app);

    // Donor
    if (p === '/donor/dashboard') return requireAuth('donor') && PBPagesDonor.renderDashboard(app);
    if (p === '/donation/create') return requireAuth('donor') && PBPagesDonor.renderCreateDonation(app);
    if (p === '/donor/my-donations') return requireAuth('donor') && PBPagesDonor.renderMyDonations(app);
    if (p === '/donor/addresses') return requireAuth('donor') && PBPagesDonor.renderSavedAddresses(app);
    if (p === '/donor/discover-volunteers') return requireAuth('donor') && PBPagesDonor.renderVolunteerDiscovery(app);
    if (p === '/donor/relief-pledges') return requireAuth('donor') && PBPagesDonor.renderMyPledges(app);
    if (p === '/donor/leaderboard') return requireAuth('donor') && PBPagesShared.renderLeaderboard(app);
    if (p === '/donor/profile' || p === '/donor/settings') return requireAuth('donor') && PBPagesShared.renderProfile(app);

    // Volunteer
    if (p === '/volunteer/dashboard') return requireAuth('volunteer') && PBPagesVolunteer.renderDashboard(app);
    if (p === '/volunteer/opportunities') return requireAuth('volunteer') && PBPagesVolunteer.renderOpportunities(app);
    if (p === '/volunteer/active-missions' || p === '/volunteer/mission') return requireAuth('volunteer') && PBPagesVolunteer.renderMissions(app, 'active');
    if (p === '/volunteer/history') return requireAuth('volunteer') && PBPagesVolunteer.renderMissions(app, 'history');
    if (p === '/volunteer/team') return requireAuth('volunteer') && PBPagesVolunteer.renderTeam(app);
    if (p === '/volunteer/leaderboard') return requireAuth('volunteer') && PBPagesShared.renderLeaderboard(app);
    if (p === '/volunteer/profile') return requireAuth('volunteer') && PBPagesShared.renderProfile(app);

    // Admin
    if (p === '/admin/dashboard') return requireAuth('admin') && PBPagesAdmin.renderDashboard(app);
    if (p === '/admin/users') return requireAuth('admin') && PBPagesAdmin.renderUsers(app);
    if (p === '/admin/donations') return requireAuth('admin') && PBPagesAdmin.renderDonations(app, false);
    if (p === '/admin/live-operations') return requireAuth('admin') && PBPagesAdmin.renderDonations(app, true);
    if (p === '/admin/volunteers-teams') return requireAuth('admin') && PBPagesAdmin.renderVolunteersTeams(app);
    if (p === '/admin/reports') return requireAuth('admin') && PBPagesAdmin.renderReports(app);
    if (p === '/admin/notifications') return requireAuth('admin') && PBPagesAdmin.renderAnnouncements(app);
    if (p === '/admin/support') return requireAuth('admin') && PBPagesAdmin.renderSupportInbox(app);
    if (p === '/admin/audit-logs') return requireAuth('admin') && PBPagesAdmin.renderAuditLogs(app);
    if (p === '/admin/alerts') return requireAuth('admin') && PBPagesAdmin.renderAlerts(app);
    if (p === '/admin/settings') return requireAuth('admin') && PBPagesShared.renderProfile(app);

    // Shared authenticated
    const dMatch = p.match(/^\/donations\/(\d+)$/);
    if (dMatch) return requireAuth() && PBPagesShared.renderDonationDetail(app, Number(dMatch[1]));
    if (p === '/messages') return requireAuth() && PBPagesShared.renderMessages(app);
    if (p === '/notifications') return requireAuth() && PBPagesShared.renderNotifications(app);
    if (p === '/support' || p === '/support/new') return requireAuth() && PBPagesShared.renderSupport(app);

    // Fallback
    return PBPagesPublic.renderLanding(app);
  }

  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[data-link]');
    if (!a) return;
    const href = a.getAttribute('href');
    if (!href || href.startsWith('http')) return;
    e.preventDefault();
    navigate(href);
  });

  window.addEventListener('popstate', route);

  window.PBApp = { navigate, logout, toggleSidebar, toggleMobileSidebar, rerender: route };

  (async function init() {
    await PB.loadCurrentUser();
    PBWS.connectPublic();
    if (PB.State.user) PBWS.connectApp();
    route();
  })();
})();
