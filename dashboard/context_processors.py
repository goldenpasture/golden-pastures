from store.models import ContactMessage


def badges(request):
    """
    Makes the unread contact-message count available in every dashboard
    template's sidebar, not just the ones whose view happens to query it.
    """
    if request.path.startswith("/manage/") and request.user.is_authenticated and request.user.is_staff:
        return {"unread_messages": ContactMessage.objects.filter(is_resolved=False).count()}
    return {}
