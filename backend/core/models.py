from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email is required')
        user = self.model(email=self.normalize_email(email), **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('role', 'admin')
        extra_fields.setdefault('email_verified', True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser):
    """Maps to the existing `users` MySQL table (managed=False)."""

    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    email = models.CharField(max_length=150, unique=True)
    # `password` column already exists on the table; AbstractBaseUser provides it.
    role = models.CharField(max_length=20, default='donor')
    email_verified = models.BooleanField(default=False)
    phone = models.CharField(max_length=20, null=True, blank=True)
    phone_verified = models.BooleanField(default=False)
    address = models.CharField(max_length=255, null=True, blank=True)
    profile_photo = models.CharField(max_length=255, null=True, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=30, null=True, blank=True)
    provider = models.CharField(max_length=20, null=True, blank=True)
    google_id = models.CharField(max_length=64, null=True, blank=True, unique=True)
    profile_picture = models.CharField(max_length=500, null=True, blank=True)
    show_on_leaderboard = models.BooleanField(default=True)
    is_banned = models.BooleanField(default=False)
    failed_login_attempts = models.PositiveSmallIntegerField(default=0)
    lock_until = models.DateTimeField(null=True, blank=True)
    last_login = models.DateTimeField(db_column='last_login_at', null=True, blank=True)
    last_login_ip = models.CharField(max_length=45, null=True, blank=True)
    last_user_agent = models.CharField(max_length=255, null=True, blank=True)
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name']

    class Meta:
        db_table = 'users'
        managed = False
        app_label = 'core'

    def __str__(self):
        return self.email

    @property
    def is_active(self):
        return not self.is_banned and not self.is_deleted

    @property
    def is_staff(self):
        return self.role == 'admin'

    @property
    def is_superuser(self):
        return self.role == 'admin'

    def set_password(self, raw_password):
        # Node backend stored plain bcrypt $2b$ hashes; keep compatible.
        import bcrypt
        self.password = bcrypt.hashpw(raw_password.encode(), bcrypt.gensalt()).decode()

    def check_password(self, raw_password):
        import bcrypt
        try:
            return bcrypt.checkpw(raw_password.encode(), self.password.encode())
        except Exception:
            return False


class AchievementDefinitions(models.Model):
    type = models.CharField(unique=True, max_length=50)
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=255)
    icon = models.CharField(max_length=50)
    role = models.CharField(max_length=9)
    criteria_type = models.CharField(max_length=15)
    criteria_value = models.PositiveIntegerField()
    points = models.PositiveIntegerField()
    is_active = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'achievement_definitions'


class AdminSettings(models.Model):
    setting_key = models.CharField(unique=True, max_length=100)
    setting_value = models.TextField(db_collation='utf8mb4_bin')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'admin_settings'


class AuditLogs(models.Model):
    user = models.ForeignKey('core.User', models.DB_SET_NULL, blank=True, null=True)
    action = models.CharField(max_length=100)
    ip_address = models.CharField(max_length=45, blank=True, null=True)
    user_agent = models.CharField(max_length=255, blank=True, null=True)
    metadata = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'audit_logs'


class ChatMessages(models.Model):
    donation_request = models.ForeignKey('DonationRequests', models.DB_CASCADE)
    sender = models.ForeignKey('core.User', models.DB_CASCADE)
    message = models.TextField()
    is_read = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'chat_messages'


class DisasterAlertDistricts(models.Model):
    pk = models.CompositePrimaryKey('alert_id', 'district')
    alert = models.ForeignKey('DisasterAlerts', models.DB_CASCADE)
    district = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'disaster_alert_districts'


class DisasterAlertEvents(models.Model):
    alert = models.ForeignKey('DisasterAlerts', models.DB_CASCADE)
    incident = models.ForeignKey('DisasterIncidents', models.DB_CASCADE)
    event_type = models.CharField(max_length=13)
    dedupe_key = models.CharField(unique=True, max_length=190)
    severity = models.CharField(max_length=8)
    scope = models.CharField(max_length=10)
    relief_request_id = models.PositiveIntegerField(blank=True, null=True)
    note = models.CharField(max_length=500, blank=True, null=True)
    title = models.CharField(max_length=150, blank=True, null=True)
    message = models.CharField(max_length=500, blank=True, null=True)
    status = models.CharField(max_length=10)
    attempts = models.PositiveIntegerField()
    locked_at = models.DateTimeField(blank=True, null=True)
    processed_at = models.DateTimeField(blank=True, null=True)
    last_error = models.CharField(max_length=500, blank=True, null=True)
    recipient_count = models.PositiveIntegerField()
    created_by = models.ForeignKey('core.User', models.DB_SET_NULL, db_column='created_by', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'disaster_alert_events'


class DisasterAlertPrefCategories(models.Model):
    pk = models.CompositePrimaryKey('user_id', 'disaster_type')
    user = models.ForeignKey('core.User', models.DB_CASCADE)
    disaster_type = models.CharField(max_length=17)

    class Meta:
        managed = False
        db_table = 'disaster_alert_pref_categories'


class DisasterAlertPrefDistricts(models.Model):
    pk = models.CompositePrimaryKey('user_id', 'district')
    user = models.ForeignKey('core.User', models.DB_CASCADE)
    district = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'disaster_alert_pref_districts'


class DisasterAlertPreferences(models.Model):
    user = models.OneToOneField('core.User', models.DB_CASCADE, primary_key=True)
    nearby_enabled = models.IntegerField()
    nationwide_enabled = models.IntegerField()
    in_app_enabled = models.IntegerField()
    min_severity = models.CharField(max_length=8)
    radius_km = models.PositiveSmallIntegerField(blank=True, null=True)
    center_latitude = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    center_longitude = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'disaster_alert_preferences'


class DisasterAlerts(models.Model):
    incident = models.ForeignKey('DisasterIncidents', models.DB_CASCADE)
    scope = models.CharField(max_length=10)
    severity = models.CharField(max_length=8)
    status = models.CharField(max_length=9)
    radius_km = models.PositiveSmallIntegerField(blank=True, null=True)
    admin_note = models.CharField(max_length=500, blank=True, null=True)
    version = models.PositiveIntegerField()
    auto_generated = models.IntegerField()
    created_by = models.ForeignKey('core.User', models.DB_SET_NULL, db_column='created_by', blank=True, null=True)
    updated_by = models.ForeignKey('core.User', models.DB_SET_NULL, db_column='updated_by', related_name='disasteralerts_updated_by_set', blank=True, null=True)
    resolved_at = models.DateTimeField(blank=True, null=True)
    cancelled_at = models.DateTimeField(blank=True, null=True)
    cancelled_by = models.ForeignKey('core.User', models.DB_SET_NULL, db_column='cancelled_by', related_name='disasteralerts_cancelled_by_set', blank=True, null=True)
    cancel_reason = models.CharField(max_length=500, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    open_slot = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'disaster_alerts'
        unique_together = (('incident', 'open_slot'),)


class DisasterIncidentHistory(models.Model):
    incident = models.ForeignKey('DisasterIncidents', models.DB_CASCADE)
    action = models.CharField(max_length=14)
    from_status = models.CharField(max_length=20, blank=True, null=True)
    to_status = models.CharField(max_length=20, blank=True, null=True)
    reason = models.CharField(max_length=1000, blank=True, null=True)
    details = models.TextField(blank=True, null=True)
    actor = models.ForeignKey('core.User', models.DB_SET_NULL, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'disaster_incident_history'


class DisasterIncidents(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    disaster_type = models.CharField(max_length=17)
    severity = models.CharField(max_length=8)
    priority = models.CharField(max_length=6)
    latitude = models.DecimalField(max_digits=10, decimal_places=7, blank=True, null=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=7, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)
    district = models.CharField(max_length=100)
    affected_area = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=12)
    source_type = models.CharField(max_length=15)
    source_reference = models.CharField(max_length=500, blank=True, null=True)
    verification_status = models.CharField(max_length=10)
    verified_by = models.ForeignKey('core.User', models.DB_SET_NULL, db_column='verified_by', blank=True, null=True)
    verified_at = models.DateTimeField(blank=True, null=True)
    verification_notes = models.CharField(max_length=1000, blank=True, null=True)
    reported_by = models.ForeignKey('core.User', models.DB_SET_NULL, db_column='reported_by', related_name='disasterincidents_reported_by_set', blank=True, null=True)
    resolved_at = models.DateTimeField(blank=True, null=True)
    merged_into = models.ForeignKey('self', models.DB_SET_NULL, blank=True, null=True)
    merged_at = models.DateTimeField(blank=True, null=True)
    merged_by = models.ForeignKey('core.User', models.DB_SET_NULL, db_column='merged_by', related_name='disasterincidents_merged_by_set', blank=True, null=True)
    info_requested_at = models.DateTimeField(blank=True, null=True)
    info_requested_by = models.ForeignKey('core.User', models.DB_SET_NULL, db_column='info_requested_by', related_name='disasterincidents_info_requested_by_set', blank=True, null=True)
    info_request_note = models.CharField(max_length=500, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'disaster_incidents'


class DonationAssignments(models.Model):
    donation = models.ForeignKey('DonationRequests', models.DB_CASCADE)
    team = models.ForeignKey('Teams', models.DB_CASCADE)
    member = models.ForeignKey('core.User', models.DB_CASCADE)
    assigned_by = models.ForeignKey('core.User', models.DB_CASCADE, db_column='assigned_by', related_name='donationassignments_assigned_by_set')
    assigned_at = models.DateTimeField()
    status = models.CharField(max_length=11)
    completed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'donation_assignments'
        unique_together = (('donation', 'member'),)


class DonationRequests(models.Model):
    title = models.CharField(max_length=200)
    donor = models.ForeignKey('core.User', models.DB_CASCADE)
    volunteer = models.ForeignKey('core.User', models.DB_SET_NULL, related_name='donationrequests_volunteer_set', blank=True, null=True)
    assignment_mode = models.CharField(max_length=10)
    team = models.ForeignKey('Teams', models.DB_SET_NULL, blank=True, null=True)
    assigned_member = models.ForeignKey('core.User', models.DB_SET_NULL, related_name='donationrequests_assigned_member_set', blank=True, null=True)
    accepted_at = models.DateTimeField(blank=True, null=True)
    category = models.CharField(max_length=7)
    food_type = models.CharField(max_length=8, blank=True, null=True)
    food_name = models.CharField(max_length=200, blank=True, null=True)
    quantity = models.PositiveIntegerField()
    quantity_unit = models.CharField(max_length=6, blank=True, null=True)
    number_of_servings = models.PositiveIntegerField(blank=True, null=True)
    description = models.CharField(max_length=500, blank=True, null=True)
    ingredients = models.CharField(max_length=500, blank=True, null=True)
    allergens = models.TextField(db_collation='utf8mb4_bin', blank=True, null=True)
    storage_requirement = models.CharField(max_length=16, blank=True, null=True)
    is_vegetarian = models.CharField(max_length=14, blank=True, null=True)
    is_halal = models.CharField(max_length=3, blank=True, null=True)
    refrigeration_required = models.CharField(max_length=3, blank=True, null=True)
    clothing_category = models.CharField(max_length=13, blank=True, null=True)
    gender = models.CharField(max_length=6, blank=True, null=True)
    age_group = models.CharField(max_length=6, blank=True, null=True)
    item_condition = models.CharField(max_length=8, blank=True, null=True)
    brand = models.CharField(max_length=100, blank=True, null=True)
    size = models.CharField(max_length=9, blank=True, null=True)
    color = models.CharField(max_length=50, blank=True, null=True)
    season = models.CharField(max_length=10, blank=True, null=True)
    photo = models.CharField(max_length=255, blank=True, null=True)
    images = models.TextField(db_collation='utf8mb4_bin', blank=True, null=True)
    additional_notes = models.TextField(blank=True, null=True)
    pickup_location = models.CharField(max_length=255)
    saved_address = models.ForeignKey('SavedAddresses', models.DB_SET_NULL, blank=True, null=True)
    pickup_address_details = models.TextField(db_collation='utf8mb4_bin', blank=True, null=True)
    pickup_time = models.DateTimeField()
    pickup_date = models.DateField()
    pickup_time_slot = models.CharField(max_length=9)
    expiry_date = models.DateTimeField(blank=True, null=True)
    contact_phone = models.CharField(max_length=20)
    scheduled_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    status = models.CharField(max_length=10)
    is_deleted = models.IntegerField()
    deleted_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'donation_requests'


class DonationStatusHistory(models.Model):
    donation_request = models.ForeignKey(DonationRequests, models.DB_CASCADE)
    changed_by = models.ForeignKey('core.User', models.DB_SET_NULL, db_column='changed_by', blank=True, null=True)
    old_status = models.CharField(max_length=20, blank=True, null=True)
    new_status = models.CharField(max_length=20)
    changed_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'donation_status_history'


class EmailVerifications(models.Model):
    user = models.ForeignKey('core.User', models.DB_CASCADE)
    token_hash = models.CharField(unique=True, max_length=255)
    expires_at = models.DateTimeField()
    is_used = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'email_verifications'


class NotificationSettings(models.Model):
    user = models.OneToOneField('core.User', models.DB_CASCADE)
    email_notifications = models.IntegerField()
    push_notifications = models.IntegerField()
    sms_notifications = models.IntegerField()
    donation_updates = models.IntegerField()
    chat_messages = models.IntegerField()
    rating_notifications = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'notification_settings'


class NotificationTemplates(models.Model):
    title = models.CharField(max_length=150)
    message = models.CharField(max_length=500)
    created_by = models.ForeignKey('core.User', models.DB_CASCADE, db_column='created_by')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'notification_templates'


class Notifications(models.Model):
    user = models.ForeignKey('core.User', models.DB_CASCADE)
    type = models.CharField(max_length=27)
    title = models.CharField(max_length=150)
    message = models.CharField(max_length=500)
    related_id = models.PositiveIntegerField(blank=True, null=True)
    incident = models.ForeignKey(DisasterIncidents, models.DB_SET_NULL, blank=True, null=True)
    relief_request_id = models.PositiveIntegerField(blank=True, null=True)
    relief_pledge_id = models.PositiveIntegerField(blank=True, null=True)
    alert_event = models.ForeignKey(DisasterAlertEvents, models.DB_SET_NULL, blank=True, null=True)
    severity = models.CharField(max_length=8, blank=True, null=True)
    is_read = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'notifications'
        unique_together = (('user', 'alert_event'),)


class PasswordHistory(models.Model):
    user = models.ForeignKey('core.User', models.DB_CASCADE)
    password_hash = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'password_history'


class PasswordResets(models.Model):
    user = models.ForeignKey('core.User', models.DB_CASCADE)
    token = models.CharField(unique=True, max_length=255)
    expires_at = models.DateTimeField()
    is_used = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'password_resets'


class Ratings(models.Model):
    donation_request = models.ForeignKey(DonationRequests, models.DB_CASCADE)
    rated_by = models.ForeignKey('core.User', models.DB_CASCADE, db_column='rated_by')
    rated_user = models.ForeignKey('core.User', models.DB_CASCADE, db_column='rated_user', related_name='ratings_rated_user_set')
    stars = models.PositiveIntegerField()
    comment = models.CharField(max_length=500, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'ratings'
        unique_together = (('donation_request', 'rated_by'),)


class RecurringDonations(models.Model):
    donor = models.ForeignKey('core.User', models.DB_CASCADE)
    title = models.CharField(max_length=150)
    category = models.CharField(max_length=7)
    description = models.TextField(blank=True, null=True)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    quantity_unit = models.CharField(max_length=50)
    pickup_location = models.CharField(max_length=500)
    contact_phone = models.CharField(max_length=20)
    frequency = models.CharField(max_length=7)
    interval_value = models.PositiveIntegerField()
    day_of_week = models.PositiveIntegerField(blank=True, null=True)
    day_of_month = models.PositiveIntegerField(blank=True, null=True)
    food_details = models.TextField(db_collation='utf8mb4_bin', blank=True, null=True)
    clothing_details = models.TextField(db_collation='utf8mb4_bin', blank=True, null=True)
    is_active = models.IntegerField()
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    next_occurrence = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'recurring_donations'


class RefreshTokens(models.Model):
    user = models.ForeignKey('core.User', models.DB_CASCADE)
    token_hash = models.CharField(unique=True, max_length=255)
    user_agent = models.CharField(max_length=255, blank=True, null=True)
    ip_address = models.CharField(max_length=45, blank=True, null=True)
    is_revoked = models.IntegerField()
    replaced_by_token = models.ForeignKey('self', models.DB_SET_NULL, blank=True, null=True)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'refresh_tokens'


class ReliefDeliveryCorrections(models.Model):
    report = models.ForeignKey('ReliefPledgeReports', models.DB_CASCADE)
    pledge = models.ForeignKey('ReliefPledges', models.DB_CASCADE)
    old_verified = models.DecimalField(max_digits=12, decimal_places=3)
    new_verified = models.DecimalField(max_digits=12, decimal_places=3)
    reason = models.CharField(max_length=500)
    actor = models.ForeignKey('core.User', models.DB_SET_NULL, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'relief_delivery_corrections'


class ReliefItemQuantityHistory(models.Model):
    relief_request = models.ForeignKey('ReliefRequests', models.DB_CASCADE)
    item_id = models.PositiveIntegerField(blank=True, null=True)
    item_name = models.CharField(max_length=100)
    unit = models.CharField(max_length=6)
    change_type = models.CharField(max_length=16)
    old_quantity = models.DecimalField(max_digits=12, decimal_places=3, blank=True, null=True)
    new_quantity = models.DecimalField(max_digits=12, decimal_places=3, blank=True, null=True)
    request_status = models.CharField(max_length=20)
    reason = models.CharField(max_length=500, blank=True, null=True)
    changed_by = models.ForeignKey('core.User', models.DB_SET_NULL, db_column='changed_by', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'relief_item_quantity_history'


class ReliefPledgeReports(models.Model):
    pledge = models.ForeignKey('ReliefPledges', models.DB_CASCADE)
    reporter = models.ForeignKey('core.User', models.DB_SET_NULL, blank=True, null=True)
    report_type = models.CharField(max_length=15)
    quantity = models.DecimalField(max_digits=12, decimal_places=3, blank=True, null=True)
    verified_quantity = models.DecimalField(max_digits=12, decimal_places=3, blank=True, null=True)
    is_final = models.IntegerField()
    status = models.CharField(max_length=8)
    notes = models.CharField(max_length=1000, blank=True, null=True)
    reviewed_by = models.ForeignKey('core.User', models.DB_SET_NULL, db_column='reviewed_by', related_name='reliefpledgereports_reviewed_by_set', blank=True, null=True)
    reviewed_at = models.DateTimeField(blank=True, null=True)
    review_notes = models.CharField(max_length=1000, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'relief_pledge_reports'


class ReliefPledges(models.Model):
    relief_request_item = models.ForeignKey('ReliefRequestItems', models.DO_NOTHING)
    donor = models.ForeignKey('core.User', models.DB_CASCADE)
    quantity_pledged = models.DecimalField(max_digits=12, decimal_places=3)
    quantity_collected = models.DecimalField(max_digits=12, decimal_places=3)
    quantity_delivered = models.DecimalField(max_digits=12, decimal_places=3)
    quantity_pending_verification = models.DecimalField(max_digits=12, decimal_places=3)
    status = models.CharField(max_length=19)
    donation_request = models.OneToOneField(DonationRequests, models.DB_SET_NULL, blank=True, null=True)
    idempotency_key = models.CharField(max_length=64, blank=True, null=True)
    notes = models.CharField(max_length=500, blank=True, null=True)
    collected_at = models.DateTimeField(blank=True, null=True)
    delivered_at = models.DateTimeField(blank=True, null=True)
    cancelled_at = models.DateTimeField(blank=True, null=True)
    failed_at = models.DateTimeField(blank=True, null=True)
    cancelled_by = models.ForeignKey('core.User', models.DB_SET_NULL, db_column='cancelled_by', related_name='reliefpledges_cancelled_by_set', blank=True, null=True)
    cancellation_reason = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    active_slot = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'relief_pledges'
        unique_together = (('donor', 'idempotency_key'), ('relief_request_item', 'donor', 'active_slot'),)


class ReliefRequestItems(models.Model):
    relief_request = models.ForeignKey('ReliefRequests', models.DB_CASCADE)
    item_name = models.CharField(max_length=100)
    item_key = models.CharField(max_length=100)
    item_category = models.CharField(max_length=17)
    unit = models.CharField(max_length=6)
    quantity_requested = models.DecimalField(max_digits=12, decimal_places=3)
    priority = models.CharField(max_length=6)
    status = models.CharField(max_length=9)
    notes = models.CharField(max_length=500, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'relief_request_items'
        unique_together = (('relief_request', 'item_key', 'unit'),)


class ReliefRequests(models.Model):
    incident = models.ForeignKey(DisasterIncidents, models.DO_NOTHING)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    location_name = models.CharField(max_length=200)
    address = models.CharField(max_length=255, blank=True, null=True)
    delivery_instructions = models.CharField(max_length=500, blank=True, null=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=7, blank=True, null=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=7, blank=True, null=True)
    priority = models.CharField(max_length=6)
    status = models.CharField(max_length=14)
    requested_by = models.ForeignKey('core.User', models.DB_SET_NULL, db_column='requested_by', blank=True, null=True)
    requesting_organization = models.CharField(max_length=200, blank=True, null=True)
    approved_by = models.ForeignKey('core.User', models.DB_SET_NULL, db_column='approved_by', related_name='reliefrequests_approved_by_set', blank=True, null=True)
    approved_at = models.DateTimeField(blank=True, null=True)
    review_notes = models.CharField(max_length=1000, blank=True, null=True)
    reassessment_flagged_at = models.DateTimeField(blank=True, null=True)
    reassessment_flagged_by = models.ForeignKey('core.User', models.DB_SET_NULL, db_column='reassessment_flagged_by', related_name='reliefrequests_reassessment_flagged_by_set', blank=True, null=True)
    reassessment_reason = models.CharField(max_length=500, blank=True, null=True)
    correction_requested_at = models.DateTimeField(blank=True, null=True)
    correction_note = models.CharField(max_length=500, blank=True, null=True)
    expires_at = models.DateTimeField(blank=True, null=True)
    closed_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'relief_requests'


class ReliefTaskAssignments(models.Model):
    pledge = models.ForeignKey(ReliefPledges, models.DB_CASCADE)
    action = models.CharField(max_length=10)
    from_volunteer = models.ForeignKey('core.User', models.DB_SET_NULL, blank=True, null=True)
    to_volunteer = models.ForeignKey('core.User', models.DB_SET_NULL, related_name='relieftaskassignments_to_volunteer_set', blank=True, null=True)
    reason = models.CharField(max_length=500, blank=True, null=True)
    actor = models.ForeignKey('core.User', models.DB_SET_NULL, related_name='relieftaskassignments_actor_set', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'relief_task_assignments'


class Reports(models.Model):
    reporter = models.ForeignKey('core.User', models.DB_CASCADE)
    reported_user = models.ForeignKey('core.User', models.DB_CASCADE, related_name='reports_reported_user_set', blank=True, null=True)
    reported_donation = models.ForeignKey(DonationRequests, models.DB_CASCADE, blank=True, null=True)
    reason = models.CharField(max_length=500)
    details = models.TextField(blank=True, null=True)
    resolution_notes = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=9)
    resolved_by = models.ForeignKey('core.User', models.DB_SET_NULL, db_column='resolved_by', related_name='reports_resolved_by_set', blank=True, null=True)
    resolved_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'reports'
        unique_together = (('reporter', 'reported_donation'),)


class SavedAddresses(models.Model):
    user = models.ForeignKey('core.User', models.DB_CASCADE)
    label = models.CharField(max_length=6)
    custom_label = models.CharField(max_length=50, blank=True, null=True)
    full_address = models.CharField(max_length=500)
    division = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    area = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20, blank=True, null=True)
    building_name = models.CharField(max_length=100, blank=True, null=True)
    floor = models.CharField(max_length=20, blank=True, null=True)
    landmark = models.CharField(max_length=255, blank=True, null=True)
    delivery_instructions = models.CharField(max_length=500, blank=True, null=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=8, blank=True, null=True)
    longitude = models.DecimalField(max_digits=11, decimal_places=8, blank=True, null=True)
    contact_person_name = models.CharField(max_length=100)
    contact_phone = models.CharField(max_length=20)
    is_default = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'saved_addresses'


class SchemaMigrations(models.Model):
    id = models.CharField(primary_key=True, max_length=100)
    applied_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'schema_migrations'


class SupportMessages(models.Model):
    id = models.BigAutoField(primary_key=True)
    ticket = models.ForeignKey('SupportTickets', models.DB_CASCADE)
    sender = models.ForeignKey('core.User', models.DB_CASCADE)
    sender_role = models.CharField(max_length=5)
    message = models.TextField()
    is_internal = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'support_messages'


class SupportTickets(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey('core.User', models.DB_CASCADE)
    subject = models.CharField(max_length=150)
    category = models.CharField(max_length=9)
    priority = models.CharField(max_length=6)
    status = models.CharField(max_length=13)
    donation = models.ForeignKey(DonationRequests, models.DB_SET_NULL, blank=True, null=True)
    assigned_admin = models.ForeignKey('core.User', models.DB_SET_NULL, related_name='supporttickets_assigned_admin_set', blank=True, null=True)
    user_unread = models.IntegerField()
    admin_unread = models.IntegerField()
    last_message_at = models.DateTimeField()
    resolved_at = models.DateTimeField(blank=True, null=True)
    closed_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'support_tickets'


class TeamInvitations(models.Model):
    team = models.ForeignKey('Teams', models.DB_CASCADE)
    invited_by = models.ForeignKey('core.User', models.DB_CASCADE, db_column='invited_by')
    invited_user = models.ForeignKey('core.User', models.DB_CASCADE, related_name='teaminvitations_invited_user_set')
    invited_email = models.CharField(max_length=150, blank=True, null=True)
    status = models.CharField(max_length=8)
    expires_at = models.DateTimeField()
    responded_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'team_invitations'
        unique_together = (('team', 'invited_user', 'status'),)


class TeamJoinRequests(models.Model):
    team = models.ForeignKey('Teams', models.DB_CASCADE)
    user = models.ForeignKey('core.User', models.DB_CASCADE)
    status = models.CharField(max_length=9)
    message = models.CharField(max_length=255, blank=True, null=True)
    responded_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    pending_flag = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'team_join_requests'
        unique_together = (('team', 'user', 'pending_flag'),)


class TeamMembers(models.Model):
    team = models.ForeignKey('Teams', models.DB_CASCADE)
    user = models.OneToOneField('core.User', models.DB_CASCADE)
    role = models.CharField(max_length=6)
    joined_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'team_members'


class Teams(models.Model):
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=500, blank=True, null=True)
    leader = models.OneToOneField('core.User', models.DB_CASCADE)
    latitude = models.DecimalField(max_digits=10, decimal_places=8, blank=True, null=True)
    longitude = models.DecimalField(max_digits=11, decimal_places=8, blank=True, null=True)
    coverage_radius = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    base_address = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'teams'


class UserAchievements(models.Model):
    user = models.ForeignKey('core.User', models.DB_CASCADE)
    achievement_type = models.CharField(max_length=50)
    achievement_name = models.CharField(max_length=100)
    description = models.CharField(max_length=255)
    icon = models.CharField(max_length=50, blank=True, null=True)
    unlocked_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'user_achievements'
        unique_together = (('user', 'achievement_type'),)


class UserPreferences(models.Model):
    user = models.OneToOneField('core.User', models.DB_CASCADE)
    preferred_contact = models.CharField(max_length=5)
    receive_notifications = models.IntegerField()
    preferred_pickup_time = models.CharField(max_length=50, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'user_preferences'



class VolunteerProfiles(models.Model):
    user = models.OneToOneField('core.User', models.DB_CASCADE)
    bio = models.TextField(blank=True, null=True)
    skills = models.TextField(db_collation='utf8mb4_bin', blank=True, null=True)
    availability = models.TextField(db_collation='utf8mb4_bin', blank=True, null=True)
    service_areas = models.TextField(db_collation='utf8mb4_bin', blank=True, null=True)
    vehicle_type = models.CharField(max_length=10, blank=True, null=True)
    total_pickups = models.PositiveIntegerField()
    rating = models.DecimalField(max_digits=3, decimal_places=2, blank=True, null=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=8, blank=True, null=True)
    longitude = models.DecimalField(max_digits=11, decimal_places=8, blank=True, null=True)
    is_online = models.IntegerField()
    last_location_update = models.DateTimeField(blank=True, null=True)
    coverage_radius = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    base_address = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'volunteer_profiles'
