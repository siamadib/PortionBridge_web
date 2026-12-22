from django.urls import path

from .views import app, auth, pages

urlpatterns = [
    # Landing & public
    path('', pages.landing, name='landing'),
    path('zones/<int:zone_id>/', pages.zone_details, name='zone_details'),
    path('teams/<int:team_id>/', app.team_detail_public, name='team_detail'),
    path('volunteers/<int:user_id>/', app.volunteer_public_profile, name='volunteer_profile'),

    # Auth
    path('register/', auth.register, name='register'),
    path('login/', auth.login, name='login'),
    path('logout/', auth.logout, name='logout'),
    path('verify-email-pending/', auth.verify_email_pending, name='verify_email_pending'),
    path('verify-email/<str:token>/', auth.verify_email, name='verify_email'),
    path('resend-verification/', auth.resend_verification, name='resend_verification'),
    path('forgot-password/', auth.forgot_password, name='forgot_password'),
    path('forgot-password-pending/', auth.forgot_password_pending, name='forgot_password_pending'),
    path('reset-password/<str:token>/', auth.reset_password, name='reset_password'),

    # Dashboards
    path('dashboard/', pages.dashboard_redirect, name='dashboard'),
    path('donor/dashboard/', pages.donor_dashboard, name='donor_dashboard'),
    path('volunteer/dashboard/', pages.volunteer_dashboard, name='volunteer_dashboard'),
    path('admin/dashboard/', pages.admin_dashboard, name='admin_dashboard'),

    # Donations
    path('donation/create/', app.donation_create, name='donation_create'),
    path('donor/my-donations/', app.my_donations, name='my_donations'),
    path('donations/<int:donation_id>/', app.donation_detail, name='donation_detail'),
    path('donations/<int:donation_id>/action/', app.donation_action, name='donation_action'),
    path('donations/<int:donation_id>/rate/', app.rate_donation, name='rate_donation'),

    # Volunteer
    path('volunteer/opportunities/', app.opportunities, name='opportunities'),
    path('volunteer/mission/', app.mission, name='mission'),
    path('volunteer/active-missions/', app.active_missions, name='active_missions'),
    path('volunteer/history/', app.mission_history, name='mission_history'),
    path('volunteer/team/', app.my_team, name='my_team'),
    path('volunteer/team/create/', app.create_team, name='create_team'),
    path('volunteer/team/leave/', app.leave_team, name='leave_team'),
    path('teams/<int:team_id>/action/', app.team_action, name='team_action'),

    # Profile / settings
    path('profile/', app.profile, name='profile'),
    path('donor/profile/', app.profile, name='donor_profile'),
    path('donor/addresses/', app.addresses, name='addresses'),
    path('settings/', app.settings_page, name='settings'),
    path('donor/settings/', app.settings_page, name='donor_settings'),
    path('help/', app.help_page, name='help'),
    path('donor/help/', app.help_page, name='donor_help'),
    path('volunteer/help/', app.help_page, name='volunteer_help'),

    # Notifications / messages / support / reports
    path('notifications/', app.notifications, name='notifications'),
    path('notifications/<int:notif_id>/read/', app.notification_read, name='notification_read'),
    path('admin/notifications/', app.admin_notifications, name='admin_notifications'),
    path('messages/', app.messages_page, name='messages'),
    path('messages/<int:donation_id>/', app.message_thread, name='message_thread'),
    path('support/', app.support_page, name='support'),
    path('support/<int:ticket_id>/', app.support_thread, name='support_thread'),
    path('report/', app.report_create, name='report_create'),
    path('leaderboard/', app.leaderboard, name='leaderboard'),
    path('donor/leaderboard/', app.leaderboard, name='donor_leaderboard'),
    path('volunteer/leaderboard/', app.leaderboard, name='volunteer_leaderboard'),
    path('analytics/', app.analytics, name='analytics'),
    path('donor/analytics/', app.analytics, name='donor_analytics'),

    # Relief (public-facing)
    path('relief/', app.relief_home, name='relief_home'),
    path('relief/incidents/<int:incident_id>/', app.relief_incident_detail, name='relief_incident'),
    path('relief/requests/<int:request_id>/', app.relief_request_detail, name='relief_request_detail'),
    path('relief/items/<int:item_id>/pledge/', app.relief_pledge, name='relief_pledge'),
    path('donor/relief-pledges/', app.my_relief_pledges, name='my_relief_pledges'),
    path('relief/pledges/<int:pledge_id>/report/', app.relief_report, name='relief_report'),
    path('volunteer/relief-tasks/', app.relief_tasks, name='relief_tasks'),
    path('volunteer/relief-tasks/<int:pledge_id>/action/', app.relief_task_action, name='relief_task_action'),

    # Admin
    path('admin/users/', app.admin_users, name='admin_users'),
    path('admin/users/<int:user_id>/', app.admin_user_detail, name='admin_user_detail'),
    path('admin/donations/', app.admin_donations, name='admin_donations'),
    path('admin/volunteers-teams/', app.admin_volunteers_teams, name='admin_volunteers_teams'),
    path('admin/live-operations/', app.admin_live_operations, name='admin_live_operations'),
    path('admin/attention-center/', app.admin_attention_center, name='admin_attention_center'),
    path('admin/reports/', app.admin_reports, name='admin_reports'),
    path('admin/reports/<int:report_id>/action/', app.admin_report_action, name='admin_report_action'),
    path('admin/support/', app.admin_support, name='admin_support'),
    path('admin/support/<int:ticket_id>/', app.admin_support_thread, name='admin_support_thread'),
    path('admin/analytics/', app.admin_analytics, name='admin_analytics'),
    path('admin/audit-logs/', app.admin_audit_logs, name='admin_audit_logs'),
    path('admin/settings/', app.admin_settings, name='admin_settings'),
    path('admin/relief/', app.admin_relief, name='admin_relief'),
    path('admin/relief/requests/<int:request_id>/action/', app.admin_relief_request_action, name='admin_relief_request_action'),
    path('admin/relief/reports/<int:report_id>/action/', app.admin_relief_report_action, name='admin_relief_report_action'),
    path('admin/incidents/create/', app.admin_incident_create, name='admin_incident_create'),
    path('admin/operations/', app.admin_operations, name='admin_operations'),
    path('admin/alerts/', app.admin_alerts, name='admin_alerts'),
]
