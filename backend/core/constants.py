"""Application constants — ported from portionbridge/server/constants/index.js."""

USER_ROLES = {
    'DONOR': 'donor',
    'VOLUNTEER': 'volunteer',
    'ADMIN': 'admin',
}
PUBLIC_REGISTERABLE_ROLES = ['donor', 'volunteer']

DONATION_CATEGORY = {'FOOD': 'food', 'CLOTHES': 'clothes'}

DONATION_STATUS = {
    'PENDING': 'pending',
    'ACCEPTED': 'accepted',
    'SCHEDULED': 'scheduled',
    'ON_THE_WAY': 'on_the_way',
    'PICKED_UP': 'picked_up',
    'COMPLETED': 'completed',
    'CANCELLED': 'cancelled',
}
# Valid forward transitions for donation_requests.status
DONATION_TRANSITIONS = {
    'pending': ['accepted', 'cancelled'],
    'accepted': ['scheduled', 'cancelled'],
    'scheduled': ['on_the_way', 'cancelled'],
    'on_the_way': ['picked_up', 'cancelled'],
    'picked_up': ['completed', 'cancelled'],
    'completed': [],
    'cancelled': [],
}

NOTIFICATION_TYPES = {
    'DONATION_CREATED': 'donation_created',
    'VOLUNTEER_ASSIGNED': 'volunteer_assigned',
    'DONATION_ACCEPTED': 'donation_accepted',
    'PICKUP_SCHEDULED': 'pickup_scheduled',
    'VOLUNTEER_ON_THE_WAY': 'volunteer_on_the_way',
    'PICKUP_COMPLETED': 'pickup_completed',
    'DONATION_CANCELLED': 'donation_cancelled',
    'ASSIGNMENT_CHANGED': 'assignment_changed',
    'NEW_MESSAGE': 'new_message',
    'STATUS_UPDATED': 'status_updated',
    'RATING_RECEIVED': 'rating_received',
    'REPORT_FILED': 'report_filed',
    'TEAM_INVITATION_RECEIVED': 'team_invitation_received',
    'TEAM_INVITATION_ACCEPTED': 'team_invitation_accepted',
    'TEAM_JOIN_REQUEST_RECEIVED': 'team_join_request_received',
    'TEAM_JOIN_REQUEST_ACCEPTED': 'team_join_request_accepted',
    'TEAM_JOIN_REQUEST_REJECTED': 'team_join_request_rejected',
    'TEAM_MEMBER_JOINED': 'team_member_joined',
    'TEAM_MEMBER_LEFT': 'team_member_left',
    'TEAM_LEADERSHIP_TRANSFERRED': 'team_leadership_transferred',
    'TEAM_MEMBER_PROMOTED': 'team_member_promoted',
    'TEAM_MEMBER_REMOVED': 'team_member_removed',
    'TEAM_ANNOUNCEMENT': 'team_announcement',
    'TEAM_DONATION_ASSIGNED': 'team_donation_assigned',
    'TEAM_DONATION_COMPLETED': 'team_donation_completed',
    'ADMIN_ANNOUNCEMENT': 'admin_announcement',
    'SUPPORT_TICKET_CREATED': 'support_ticket_created',
    'SUPPORT_TICKET_USER_REPLY': 'support_ticket_user_reply',
    'SUPPORT_TICKET_REPLY': 'support_ticket_reply',
    'SUPPORT_TICKET_STATUS': 'support_ticket_status',
    'DISASTER_ALERT': 'disaster_alert',
}

REPORT_STATUS = {'PENDING': 'pending', 'REVIEWED': 'reviewed', 'RESOLVED': 'resolved', 'DISMISSED': 'dismissed'}

AUTH = {
    'EMAIL_VERIFICATION_EXPIRES_HOURS': 24,
    'RESET_TOKEN_EXPIRES_MINUTES': 15,
    'PASSWORD_HISTORY_LIMIT': 5,
    'ACCOUNT_LOCK_MAX_ATTEMPTS': 5,
    'ACCOUNT_LOCK_DURATION_MINUTES': 15,
}

# Donation form enums
FOOD_TYPE = {'COOKED': 'cooked', 'RAW': 'raw', 'PACKAGED': 'packaged'}
QUANTITY_UNIT = {'PLATE': 'plate', 'BOX': 'box', 'PACKET': 'packet', 'PIECE': 'piece', 'KG': 'kg', 'GRAM': 'gram', 'LITER': 'liter'}
STORAGE_REQUIREMENT = {'ROOM_TEMPERATURE': 'room_temperature', 'REFRIGERATED': 'refrigerated', 'FROZEN': 'frozen'}
VEGETARIAN = {'VEGETARIAN': 'vegetarian', 'NON_VEGETARIAN': 'non_vegetarian'}
HALAL = {'YES': 'yes', 'NO': 'no'}
REFRIGERATION_REQUIRED = {'YES': 'yes', 'NO': 'no'}
ALLERGENS = ['milk', 'egg', 'nuts', 'soy', 'wheat', 'fish', 'shellfish']
CLOTHING_CATEGORY = {
    'shirt': 'shirt', 't_shirt': 't-shirt', 'pants': 'pants', 'jeans': 'jeans',
    'jacket': 'jacket', 'sweater': 'sweater', 'saree': 'saree',
    'salwar_kameez': 'salwar-kameez', 'hijab': 'hijab', 'shoes': 'shoes',
    'blanket': 'blanket', 'others': 'others',
}
GENDER = {'MALE': 'male', 'FEMALE': 'female', 'UNISEX': 'unisex'}
AGE_GROUP = {'BABY': 'baby', 'CHILD': 'child', 'TEEN': 'teen', 'ADULT': 'adult', 'SENIOR': 'senior'}
CONDITION = {'NEW': 'new', 'LIKE_NEW': 'like_new', 'GOOD': 'good', 'FAIR': 'fair'}
SIZE = {'XS': 'xs', 'S': 's', 'M': 'm', 'L': 'l', 'XL': 'xl', 'XXL': 'xxl', 'FREE_SIZE': 'free_size'}
SEASON = {'SUMMER': 'summer', 'WINTER': 'winter', 'RAINY': 'rainy', 'ALL_SEASON': 'all_season'}
ADDRESS_LABEL = {'HOME': 'home', 'OFFICE': 'office', 'OTHER': 'other', 'CUSTOM': 'custom'}
TIME_SLOT = {'MORNING': 'morning', 'AFTERNOON': 'afternoon', 'EVENING': 'evening', 'NIGHT': 'night'}
VEHICLE_TYPE = {'WALKING': 'walking', 'BICYCLE': 'bicycle', 'MOTORCYCLE': 'motorcycle', 'CAR': 'car'}
AVAILABILITY = ['morning', 'afternoon', 'evening', 'night']
ASSIGNMENT_MODE = {'INDIVIDUAL': 'individual', 'TEAM': 'team'}

SUPPORT_TICKET_STATUSES = ['open', 'in_progress', 'awaiting_user', 'resolved', 'closed']
SUPPORT_CATEGORIES = ['account', 'donation', 'pickup', 'technical', 'safety', 'feedback', 'other']
SUPPORT_PRIORITIES = ['low', 'normal', 'high', 'urgent']

# Disaster relief
RELIEF = {
    'DISASTER_TYPES': ['flood', 'flash_flood', 'fire', 'building_collapse', 'earthquake', 'cyclone', 'storm', 'other'],
    'SEVERITIES': ['low', 'moderate', 'high', 'critical'],
    'PRIORITIES': ['low', 'normal', 'high', 'urgent'],
    'INCIDENT_SOURCE_TYPES': ['user_report', 'admin_entry', 'official_source', 'media', 'other'],
    'INCIDENT_STATUS': {
        'REPORTED': 'reported', 'UNDER_REVIEW': 'under_review', 'VERIFIED': 'verified',
        'ACTIVE': 'active', 'RESOLVED': 'resolved', 'REJECTED': 'rejected', 'MERGED': 'merged',
    },
    'PUBLIC_INCIDENT_STATUSES': ['verified', 'active', 'resolved'],
    'OPEN_INCIDENT_STATUSES': ['verified', 'active'],
    'REQUEST_STATUS': {
        'PENDING_REVIEW': 'pending_review', 'APPROVED': 'approved', 'REJECTED': 'rejected',
        'COMPLETED': 'completed', 'CANCELLED': 'cancelled', 'EXPIRED': 'expired',
    },
    'PUBLIC_REQUEST_STATUSES': ['approved', 'completed'],
    'ITEM_CATEGORIES': ['drinking_water', 'dry_food', 'ready_to_eat_food', 'clothing', 'blanket', 'hygiene_kit', 'other'],
    'ITEM_UNITS': ['piece', 'packet', 'box', 'set', 'kg', 'liter'],
    'FRACTIONAL_UNITS': ['kg', 'liter'],
    'PLEDGE_STATUS': {
        'PLEDGED': 'pledged', 'COLLECTED': 'collected', 'DELIVERED': 'delivered',
        'PARTIALLY_FULFILLED': 'partially_fulfilled', 'CANCELLED': 'cancelled', 'FAILED': 'failed',
    },
    'REPORT_TYPES': ['pickup', 'delivery', 'failed_delivery', 'problem', 'release'],
    'QUANTITY_SCALE': 1000,
    'MAX_QUANTITY': 999999999.999,
    'PUBLIC_COORD_DECIMALS': 2,
    'BD_BOUNDS': {'minLat': 20.0, 'maxLat': 27.0, 'minLng': 87.5, 'maxLng': 93.0},
    'ALERT': {
        'SCOPES': ['local', 'regional', 'nationwide'],
        'STATUS': {'ACTIVE': 'active', 'RESOLVED': 'resolved', 'CANCELLED': 'cancelled'},
        'EVENT_TYPES': ['issued', 'updated', 'escalated', 'area_expanded', 'relief_update', 'correction', 'resolved', 'cancelled'],
        'SEVERITY_ORDER': ['low', 'moderate', 'high', 'critical'],
        'SEVERITY_LABELS': {'low': 'Information', 'moderate': 'Warning', 'high': 'High priority', 'critical': 'Critical emergency'},
        'DEFAULT_RADIUS_KM': 25,
        'MAX_RADIUS_KM': 500,
    },
}

# Bangladesh districts (id => name) — used by relief forms/filters
BD_DISTRICTS = {
    1: 'Bandarban', 2: 'Barguna', 3: 'Barishal', 4: 'Bhola', 5: 'Bogura',
    6: 'Brahmanbaria', 7: 'Chandpur', 8: 'Chattogram', 9: 'Chuadanga', 10: 'Cox\'s Bazar',
    11: 'Cumilla', 12: 'Dhaka', 13: 'Dinajpur', 14: 'Faridpur', 15: 'Feni',
    16: 'Gaibandha', 17: 'Gazipur', 18: 'Gopalganj', 19: 'Habiganj', 20: 'Jamalpur',
    21: 'Jashore', 22: 'Jhalokati', 23: 'Jhenaidah', 24: 'Joypurhat', 25: 'Khagrachari',
    26: 'Khulna', 27: 'Kishoreganj', 28: 'Kurigram', 29: 'Kushtia', 30: 'Lakshmipur',
    31: 'Lalmonirhat', 32: 'Madaripur', 33: 'Magura', 34: 'Manikganj', 35: 'Meherpur',
    36: 'Moulvibazar', 37: 'Munshiganj', 38: 'Mymensingh', 39: 'Naogaon', 40: 'Narail',
    41: 'Narayanganj', 42: 'Narsingdi', 43: 'Natore', 44: 'Netrokona', 45: 'Nilphamari',
    46: 'Noakhali', 47: 'Pabna', 48: 'Panchagarh', 49: 'Patuakhali', 50: 'Pirojpur',
    51: 'Rajbari', 52: 'Rajshahi', 53: 'Rangamati', 54: 'Rangpur', 55: 'Satkhira',
    56: 'Shariatpur', 57: 'Sherpur', 58: 'Sirajganj', 59: 'Sunamganj', 60: 'Sylhet',
    61: 'Tangail', 62: 'Thakurgaon', 63: 'Bagerhat', 64: 'Pabna',
}
