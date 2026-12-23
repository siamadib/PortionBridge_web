from django.urls import path
from .views import common, auth, donations, community, relief, admin

urlpatterns = [
    path("", common.api_root),
    path("health", common.health_check),
    path("public/stats", common.public_stats),
    path("public/activity", common.public_activity),
    path("public/reviews", common.public_reviews),
    path("public/leaderboard", common.public_leaderboard),
    path("master", common.master_data),
    path("uploads/donation", lambda r: common.upload_image(r, "donations")),
    path("uploads/profile", lambda r: common.upload_image(r, "profiles")),

    # Auth
    path("auth/register", auth.register),
    path("auth/login", auth.login),
    path("auth/google-login", auth.google_login),
    path("auth/refresh-token", auth.refresh_token_view),
    path("auth/logout", auth.logout),
    path("auth/logout-all", auth.logout_all),
    path("auth/me", auth.me),
    path("auth/forgot-password", auth.forgot_password),
    path("auth/reset-password", auth.reset_password),
    path("auth/reset-password/<str:token>", auth.reset_password),
    path("auth/verify-email", auth.verify_email),
    path("auth/resend-verification", auth.resend_verification),
    path("auth/admin-check", auth.admin_check),

    # Donations
    path("donations", donations.donations_collection),
    path("donations/my-history/summary", donations.donor_history_summary),
    path("donations/my-history", donations.donor_history),
    path("donations/assigned-history/summary", donations.volunteer_history_summary),
    path("donations/assigned-history", donations.volunteer_history),
    path("donations/<int:donation_id>", donations.donation_detail),
    path("donations/<int:donation_id>/history", donations.donation_history_trail),
    path("donations/<int:donation_id>/accept", donations.accept_donation),
    path("donations/<int:donation_id>/schedule", lambda r, donation_id: donations.transition_donation(r, donation_id, "scheduled")),
    path("donations/<int:donation_id>/on-the-way", lambda r, donation_id: donations.transition_donation(r, donation_id, "on_the_way")),
    path("donations/<int:donation_id>/picked-up", lambda r, donation_id: donations.transition_donation(r, donation_id, "picked_up")),
    path("donations/<int:donation_id>/complete", lambda r, donation_id: donations.transition_donation(r, donation_id, "completed")),

    # Saved Addresses / Ratings / Reports / Recurring
    path("saved-addresses", donations.saved_addresses),
    path("saved-addresses/<int:address_id>", donations.saved_addresses),
    path("ratings", donations.ratings_collection),
    path("reports", donations.reports_collection),
    path("recurring-donations", donations.recurring_donations_collection),
    path("recurring-donations/<int:rec_id>", donations.recurring_donations_collection),

    # Volunteer & Community
    path("volunteer/dashboard", community.volunteer_dashboard),
    path("volunteer/assignments", community.volunteer_assignments),
    path("volunteer-discovery", community.volunteer_discovery),
    path("profile", community.profile_view),
    path("profile/password", community.change_password),
    path("profile/<int:user_id>", community.profile_view),
    path("teams", community.teams_collection),
    path("teams/my", community.my_team),
    path("teams/my/leave", community.leave_team),
    path("teams/<int:team_id>/join", community.team_join),
    path("leaderboard", community.leaderboard_view),
    path("achievements", community.achievements_view),

    # Notifications & Chat
    path("notifications", community.notifications_list),
    path("notifications/unread-count", community.notifications_unread_count),
    path("notifications/read-all", lambda r: community.notification_mark_read(r, None)),
    path("notifications/<int:notification_id>/read", community.notification_mark_read),
    path("chat/threads", community.chat_threads),
    path("chat/unread-count", community.chat_unread_count),
    path("chat/<int:donation_id>/messages", community.chat_messages),

    # Support
    path("support/tickets", community.support_tickets),
    path("support/tickets/<int:ticket_id>", community.support_ticket_detail),

    # Disaster Relief & Alerts
    path("relief/incidents", relief.incidents_collection),
    path("relief/incidents/<int:incident_id>", relief.incident_detail),
    path("relief/incidents/<int:incident_id>/requests", relief.relief_requests),
    path("relief/requests", relief.relief_requests),
    path("relief/items/<int:item_id>/pledges", relief.create_pledge),
    path("relief/pledges/mine", relief.my_pledges),
    path("relief/tasks", relief.relief_tasks),
    path("alerts", relief.alerts_collection),

    # Admin
    path("admin/dashboard", admin.admin_dashboard),
    path("admin/users", admin.admin_users),
    path("admin/users/<int:user_id>/disable", lambda r, user_id: admin.admin_user_status(r, user_id, "disable")),
    path("admin/users/<int:user_id>/enable", lambda r, user_id: admin.admin_user_status(r, user_id, "enable")),
    path("admin/donations", admin.admin_donations),
    path("admin/volunteers-teams", admin.admin_volunteers_teams),
    path("admin/live-operations", admin.admin_live_operations),
    path("admin/reports", admin.admin_reports),
    path("admin/reports/<int:report_id>/resolve", lambda r, report_id: admin.admin_report_action(r, report_id, "resolved")),
    path("admin/reports/<int:report_id>/dismiss", lambda r, report_id: admin.admin_report_action(r, report_id, "dismissed")),
    path("admin/audit-logs", admin.admin_audit_logs),
    path("admin/announcements", admin.admin_announcements),
    path("admin/support", admin.admin_support_inbox),
    path("admin/support/<int:ticket_id>/status", admin.admin_support_status),
]
