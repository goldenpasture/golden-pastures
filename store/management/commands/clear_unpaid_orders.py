from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from store.models import Order


class Command(BaseCommand):
    help = (
        "Deletes orders that never received a payment screenshot (or were "
        "cancelled), so fake/abandoned checkouts don't pile up in the dashboard. "
        "Safe to run repeatedly - by default only touches orders older than 24 hours, "
        "so it never deletes someone who is mid-checkout right now."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--older-than-hours", type=int, default=24,
            help="Only delete orders created more than this many hours ago (default: 24).",
        )
        parser.add_argument(
            "--statuses", type=str, default="no_proof",
            help="Comma-separated list of statuses to clear, e.g. 'no_proof,cancelled' (default: no_proof).",
        )
        parser.add_argument(
            "--dry-run", action="store_true",
            help="Show what would be deleted without actually deleting anything.",
        )

    def handle(self, *args, **options):
        cutoff = timezone.now() - timedelta(hours=options["older_than_hours"])
        statuses = [s.strip() for s in options["statuses"].split(",") if s.strip()]

        valid_statuses = {choice for choice, _ in Order.STATUS_CHOICES}
        invalid = [s for s in statuses if s not in valid_statuses]
        if invalid:
            self.stderr.write(self.style.ERROR(f"Unknown status(es): {', '.join(invalid)}"))
            return

        queryset = Order.objects.filter(status__in=statuses, created_at__lt=cutoff)
        count = queryset.count()

        if count == 0:
            self.stdout.write("No matching orders found.")
            return

        if options["dry_run"]:
            self.stdout.write(f"[DRY RUN] Would delete {count} order(s):")
            for order in queryset:
                self.stdout.write(
                    f"  #{order.pk} - {order.full_name} - {order.get_status_display()} - {order.created_at}"
                )
            return

        queryset.delete()
        self.stdout.write(self.style.SUCCESS(f"Deleted {count} order(s) (statuses: {', '.join(statuses)})."))