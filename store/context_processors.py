from .cart import Cart
from .models import AnnouncementMessage, SiteSettings


def cart(request):
    return {"cart_item_count": len(Cart(request))}


def site(request):
    settings_obj = SiteSettings.load()
    announcements = []
    if settings_obj.announcement_enabled:
        if settings_obj.free_shipping_enabled:
            announcements.append(f"Free shipping on orders of ${settings_obj.free_shipping_threshold} or more!")
        announcements += [a.text for a in AnnouncementMessage.objects.filter(is_active=True)]
    return {
        "site_settings": settings_obj,
        "announcements": announcements,
    }
