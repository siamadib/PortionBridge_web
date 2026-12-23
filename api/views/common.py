"""
Health check, public stats/activity/reviews, master data, and secure image uploads.
Matched to the exact live XAMPP MySQL `portionbridge` schema.
"""
import os
import uuid
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from api import db
from api.response import ok, fail
from api.auth_utils import require_auth

BANGLADESH_DISTRICTS = [
    "Dhaka", "Faridpur", "Gazipur", "Gopalganj", "Kishoreganj", "Madaripur", "Manikganj",
    "Munshiganj", "Narayanganj", "Narsingdi", "Rajbari", "Shariatpur", "Tangail",
    "Bagerhat", "Chuadanga", "Jessore", "Jhenaidah", "Khulna", "Kushtia", "Magura",
    "Meherpur", "Narail", "Satkhira", "Barguna", "Barisal", "Bhola", "Jhalokati",
    "Patuakhali", "Pirojpur", "Bandarban", "Brahmanbaria", "Chandpur", "Chattogram",
    "Comilla", "Cox's Bazar", "Feni", "Khagrachhari", "Lakshmipur", "Noakhali", "Rangamati",
    "Habiganj", "Moulvibazar", "Sunamganj", "Sylhet", "Bogra", "Joypurhat", "Naogaon",
    "Natore", "Chapainawabganj", "Pabna", "Rajshahi", "Sirajganj", "Dinajpur", "Gaibandha",
    "Kurigram", "Lalmonirhat", "Nilphamari", "Panchagarh", "Rangpur", "Thakurgaon",
    "Jamalpur", "Mymensingh", "Netrokona", "Sherpur",
]

DHAKA_ZONES = [
    "Dhanmondi", "Gulshan", "Banani", "Uttara", "Mirpur", "Mohammadpur",
    "Wari", "Motijheel", "Badda", "Khilgaon", "Jatrabari", "Farmgate",
    "Shahbagh", "Tejgaon", "Rampura", "Bashundhara",
]

MAGIC_SIGNATURES = {
    b"\x89PNG\r\n\x1a\n": ".png",
    b"\xff\xd8\xff": ".jpg",
    b"GIF87a": ".gif",
    b"GIF89a": ".gif",
    b"RIFF": ".webp",
}

ALLOWED_IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}


def api_root(request):
    return ok(
        data={
            "service": "PortionBridge API",
            "version": "1.0.0",
            "backend": "Python / Django + XAMPP MySQL",
            "realtime": "Django Channels WebSockets",
        },
        message="PortionBridge API v1",
    )


def health_check(request):
    connected, err = db.check_connection()
    return ok(
        data={
            "status": "ok" if connected else "degraded",
            "database": "connected" if connected else f"disconnected ({err})",
            "engine": "mysql (XAMPP)",
            "framework": "Django",
        },
        message="Health check complete",
        status=200 if connected else 503,
    )


def _compute_public_stats():
    try:
        meals = db.query_scalar(
            "SELECT COALESCE(SUM(quantity), 0) FROM donation_requests WHERE category = 'food' AND status = 'completed' AND is_deleted = 0",
            default=0,
        )
        clothes = db.query_scalar(
            "SELECT COALESCE(SUM(quantity), 0) FROM donation_requests WHERE category = 'clothes' AND status = 'completed' AND is_deleted = 0",
            default=0,
        )
        volunteers = db.query_scalar(
            "SELECT COUNT(*) FROM users WHERE role = 'volunteer' AND is_banned = 0 AND is_deleted = 0",
            default=0,
        )
        zones = db.query_scalar(
            "SELECT COUNT(DISTINCT pickup_location) FROM donation_requests WHERE pickup_location IS NOT NULL AND pickup_location <> '' AND is_deleted = 0",
            default=0,
        )
        donors = db.query_scalar(
            "SELECT COUNT(*) FROM users WHERE role = 'donor' AND is_banned = 0 AND is_deleted = 0",
            default=0,
        )
        completed = db.query_scalar(
            "SELECT COUNT(*) FROM donation_requests WHERE status = 'completed' AND is_deleted = 0",
            default=0,
        )
        total = db.query_scalar(
            "SELECT COUNT(*) FROM donation_requests WHERE is_deleted = 0",
            default=0,
        )
        return {
            "mealsDelivered": int(meals or 0),
            "clothesDonated": int(clothes or 0),
            "verifiedVolunteers": int(volunteers or 0),
            "activeZones": int(zones or 0) or 8,
            "totalDonors": int(donors or 0),
            "completedDonations": int(completed or 0),
            "totalDonations": int(total or 0),
        }
    except Exception:
        return {
            "mealsDelivered": 0,
            "clothesDonated": 0,
            "verifiedVolunteers": 0,
            "activeZones": 0,
            "totalDonors": 0,
            "completedDonations": 0,
            "totalDonations": 0,
        }


def public_stats(request):
    return ok(data=_compute_public_stats(), message="Public statistics retrieved")


def public_activity(request):
    try:
        rows = db.query_all(
            """
            SELECT d.id, d.title, d.category, d.quantity, d.quantity_unit AS unit,
                   d.pickup_location AS area, d.status, d.updated_at, u.name AS donor_name
            FROM donation_requests d
            JOIN users u ON u.id = d.donor_id
            WHERE d.is_deleted = 0
            ORDER BY d.updated_at DESC
            LIMIT 15
            """
        )
    except Exception:
        rows = []
    return ok(data=rows, message="Recent activity retrieved")


def public_reviews(request):
    try:
        rows = db.query_all(
            """
            SELECT r.id, r.stars AS rating, r.comment, r.created_at,
                   u.name AS reviewer_name, u.role AS reviewer_role,
                   COALESCE(u.profile_photo, u.profile_picture) AS reviewer_photo
            FROM ratings r
            JOIN users u ON u.id = r.rated_by
            WHERE r.comment IS NOT NULL AND TRIM(r.comment) <> ''
            ORDER BY r.created_at DESC
            LIMIT 12
            """
        )
    except Exception:
        rows = []
    return ok(data=rows, message="Public reviews retrieved")


def public_leaderboard(request):
    role_filter = request.GET.get("role", "volunteer")
    try:
        if role_filter == "donor":
            rows = db.query_all(
                """
                SELECT u.id, u.name, u.address AS area,
                       COALESCE(u.profile_photo, u.profile_picture) AS profile_photo,
                       COUNT(d.id) AS total_donations,
                       COALESCE(SUM(CASE WHEN d.status = 'completed' THEN d.quantity ELSE 0 END), 0) AS total_units
                FROM users u
                LEFT JOIN donation_requests d ON d.donor_id = u.id AND d.is_deleted = 0
                WHERE u.role = 'donor' AND u.is_banned = 0 AND u.is_deleted = 0 AND u.show_on_leaderboard = 1
                GROUP BY u.id, u.name, u.address, u.profile_photo, u.profile_picture
                ORDER BY total_units DESC, total_donations DESC
                LIMIT 10
                """
            )
        else:
            rows = db.query_all(
                """
                SELECT u.id, u.name, u.address AS area,
                       COALESCE(u.profile_photo, u.profile_picture) AS profile_photo,
                       COUNT(DISTINCT CASE WHEN d.status = 'completed' THEN d.id END) AS completed_missions,
                       COALESCE(AVG(r.stars), 0) AS avg_rating
                FROM users u
                LEFT JOIN donation_requests d ON d.volunteer_id = u.id AND d.is_deleted = 0
                LEFT JOIN ratings r ON r.rated_user = u.id
                WHERE u.role = 'volunteer' AND u.is_banned = 0 AND u.is_deleted = 0 AND u.show_on_leaderboard = 1
                GROUP BY u.id, u.name, u.address, u.profile_photo, u.profile_picture
                ORDER BY completed_missions DESC, avg_rating DESC
                LIMIT 10
                """
            )
    except Exception:
        rows = []
    return ok(data=rows, message="Public leaderboard retrieved")


def master_data(request):
    return ok(
        data={
            "districts": BANGLADESH_DISTRICTS,
            "zones": DHAKA_ZONES,
            "categories": ["food", "clothes"],
            "vehicleTypes": ["none", "bicycle", "motorcycle", "car", "van", "truck"],
            "reliefCategories": ["dry_food", "water", "medicine", "clothes", "blankets", "hygiene", "other"],
            "reliefUnits": ["kg", "g", "L", "mL", "units", "packs", "boxes"],
            "incidentTypes": ["flood", "cyclone", "landslide", "cold_wave", "fire", "earthquake", "drought", "other"],
            "severities": ["low", "medium", "high", "critical"],
        },
        message="Master data retrieved",
    )


def _validate_image_magic(file_obj):
    header = file_obj.read(16)
    file_obj.seek(0)
    for sig, ext in MAGIC_SIGNATURES.items():
        if header.startswith(sig):
            if sig == b"RIFF" and b"WEBP" not in header[:16]:
                return None
            return ext
    return None


@csrf_exempt
@require_auth
def upload_image(request, folder="donations"):
    if request.method != "POST":
        return fail("Method not allowed", status=405)
    file_obj = request.FILES.get("image") or request.FILES.get("file") or request.FILES.get("photo")
    if not file_obj:
        return fail("No image file provided", status=400)
    if file_obj.size > 5 * 1024 * 1024:
        return fail("Image must be 5MB or smaller", status=400)
    ext = os.path.splitext(file_obj.name)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTS:
        return fail("Unsupported file extension. Use JPG, PNG, GIF, or WebP.", status=400)
    real_ext = _validate_image_magic(file_obj)
    if not real_ext:
        return fail("Invalid image file signature (magic-byte check failed).", status=400)

    safe_folder = "profiles" if folder == "profiles" else "donations"
    target_dir = settings.MEDIA_ROOT / safe_folder
    target_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}{real_ext}"
    dest = target_dir / filename
    with open(dest, "wb") as out:
        for chunk in file_obj.chunks():
            out.write(chunk)

    url = f"/uploads/{safe_folder}/{filename}"
    return ok(data={"url": url, "filename": filename}, message="Image uploaded successfully", status=201)
