from django.core.management.base import BaseCommand
from django.utils.text import slugify

from store.models import AnnouncementMessage, Category, FAQItem, PaymentMethod, Product, SiteSettings


class Command(BaseCommand):
    help = "Seeds Golden Pastures Beef with starter categories, products, and payment methods."

    def handle(self, *args, **options):
        categories = ["Steaks", "Ground Beef", "Roasts", "Bundles"]
        cat_objs = {}
        for i, name in enumerate(categories):
            cat, _ = Category.objects.get_or_create(name=name, defaults={"slug": slugify(name), "sort_order": i})
            cat_objs[name] = cat

        products = [
            ("Filet Mignon — 8 Steaks", "Steaks", 92.26, None,
             "Eight center-cut filet mignon steaks, individually vacuum sealed."),
            ("Tri-Tip Steaks — 6 Steaks", "Steaks", 42.59, None,
             "Six pasture-raised tri-tip steaks, perfect for grilling or roasting."),
            ("New York Strip — 6 Steaks", "Steaks", 82.76, 90.25,
             "Six New York strip steaks with a clean beefy flavor and good marbling."),
            ("Top Sirloin — 6 Steaks", "Steaks", 52.49, 58.99,
             "Six top sirloin steaks — lean, versatile, and easy to prepare."),
            ("Ground Beef — 10 lb Bulk Pack", "Ground Beef", 64.99, None,
             "Ten pounds of 85/15 ground beef in 1 lb vacuum-sealed portions."),
            ("Chuck Roast — 3 lb", "Roasts", 38.50, None,
             "A well-marbled chuck roast, ideal for slow cooking or braising."),
            ("Family Freezer Bundle", "Bundles", 189.00, 215.00,
             "A mix of steaks, roasts, and ground beef sized for a family freezer."),
        ]

        for name, cat_name, price, compare_price, desc in products:
            Product.objects.get_or_create(
                name=name,
                defaults={
                    "slug": slugify(name),
                    "category": cat_objs[cat_name],
                    "price": price,
                    "compare_at_price": compare_price,
                    "description": desc,
                    "in_stock": True,
                    "is_active": True,
                },
            )

        payment_methods = [
            ("PayPal", "paypal.me/goldenpasturesbeef", "Send as Goods and Services."),
            ("Cash App", "$GoldenPasturesBeef", "Include your order number in the note."),
            ("Chime", "$GoldenPasturesBeef", "Include your order number in the note."),
        ]
        for i, (name, handle, instructions) in enumerate(payment_methods):
            PaymentMethod.objects.get_or_create(
                name=name,
                defaults={"handle": handle, "instructions": instructions, "sort_order": i},
            )

        announcements = ["Big Discounts Going on Now!", "New Cuts Added Every Week"]
        for i, text in enumerate(announcements):
            AnnouncementMessage.objects.get_or_create(text=text, defaults={"sort_order": i})

        faqs = [
            ("How is the beef shipped?", "Everything ships vacuum-sealed and packed with ice packs in an insulated box."),
            ("Do you offer custom cuts?", "Yes — reach out via the Info & Contact page and we'll work with you directly."),
            ("What payment methods do you accept?", "PayPal, Cash App, and Chime. You'll see the exact handle to send to at checkout."),
        ]
        for i, (q, a) in enumerate(faqs):
            FAQItem.objects.get_or_create(question=q, defaults={"answer": a, "sort_order": i})

        SiteSettings.load()

        self.stdout.write(self.style.SUCCESS("Seed data created."))
