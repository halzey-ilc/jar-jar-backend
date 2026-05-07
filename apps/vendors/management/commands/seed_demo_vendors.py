from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify

from apps.catalog.models import Category, City
from apps.users.models import User, UserRole
from apps.vendors.models import Vendor, VendorService, VendorStatus


class Command(BaseCommand):
    help = "Seed demo vendors for jarjar local development."

    def handle(self, *args, **options):
        with transaction.atomic():
            self.create_catalog()
            vendor_user = self.create_vendor_user()
            self.create_vendors(vendor_user)

        self.stdout.write(self.style.SUCCESS("Demo vendors seeded successfully."))

    def create_catalog(self) -> None:
        cities = [
            ("Бишкек", "bishkek", 1),
            ("Ош", "osh", 2),
            ("Кара-Балта", "kara-balta", 3),
            ("Каракол", "karakol", 4),
        ]

        categories = [
            ("Банкетные залы", "banquet-halls", "Залы для свадеб, тоев и мероприятий.", 1),
            ("Ведущие", "hosts", "Тамада, ведущие и MC.", 2),
            ("Фотографы", "photographers", "Фотосъёмка мероприятий.", 3),
            ("Декор", "decor", "Оформление залов и мероприятий.", 4),
            ("Музыка", "music", "DJ, живая музыка и аппаратура.", 5),
        ]

        for name, slug, ordering in cities:
            City.objects.update_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "ordering": ordering,
                    "is_active": True,
                },
            )

        for name, slug, description, ordering in categories:
            Category.objects.update_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "description": description,
                    "ordering": ordering,
                    "is_active": True,
                },
            )

    def create_vendor_user(self) -> User:
        user, created = User.objects.get_or_create(
            phone="+996700111222",
            defaults={
                "email": "vendor@jarjar.local",
                "full_name": "Demo Vendor",
                "role": UserRole.VENDOR,
                "is_phone_verified": True,
                "is_email_verified": True,
                "is_active": True,
            },
        )

        if created:
            user.set_password("DemoVendor123!")
            user.save(update_fields=["password"])

        if user.role != UserRole.VENDOR:
            user.role = UserRole.VENDOR
            user.is_phone_verified = True
            user.save(update_fields=["role", "is_phone_verified", "updated_at"])

        return user

    def create_vendors(self, owner: User) -> None:
        bishkek = City.objects.get(slug="bishkek")
        osh = City.objects.get(slug="osh")

        banquet_halls = Category.objects.get(slug="banquet-halls")
        hosts = Category.objects.get(slug="hosts")
        photographers = Category.objects.get(slug="photographers")
        decor = Category.objects.get(slug="decor")

        vendors = [
            {
                "business_name": "Royal Palace Hall",
                "category": banquet_halls,
                "city": bishkek,
                "description": "Премиальный банкетный зал для свадеб, тоев и корпоративных мероприятий.",
                "address": "Бишкек, ул. Токтогула 125",
                "phone": "+996700111222",
                "whatsapp_phone": "+996700111222",
                "email": "royal@jarjar.local",
                "instagram_url": "https://instagram.com/royal_palace_demo",
                "price_from": 120000,
                "is_featured": True,
                "services": [
                    {
                        "title": "Аренда зала до 250 гостей",
                        "description": "Полный день аренды банкетного зала.",
                        "price_from": 120000,
                        "price_to": 220000,
                    },
                    {
                        "title": "Банкетное меню",
                        "description": "Меню на одного гостя.",
                        "price_from": 1800,
                        "price_to": 3500,
                    },
                ],
            },
            {
                "business_name": "Ala-Too Wedding Hall",
                "category": banquet_halls,
                "city": bishkek,
                "description": "Современный зал с большой сценой, LED экраном и парковкой.",
                "address": "Бишкек, пр. Чуй 210",
                "phone": "+996700222333",
                "whatsapp_phone": "+996700222333",
                "email": "alatoo@jarjar.local",
                "instagram_url": "https://instagram.com/alatoo_hall_demo",
                "price_from": 90000,
                "is_featured": False,
                "services": [
                    {
                        "title": "Аренда зала до 180 гостей",
                        "description": "Банкетный зал с техническим оборудованием.",
                        "price_from": 90000,
                        "price_to": 160000,
                    },
                ],
            },
            {
                "business_name": "Тамада Эрмек",
                "category": hosts,
                "city": bishkek,
                "description": "Ведущий свадеб, тоев и юбилеев. Русский, кыргызский языки.",
                "address": "Бишкек",
                "phone": "+996700333444",
                "whatsapp_phone": "+996700333444",
                "email": "ermek@jarjar.local",
                "instagram_url": "https://instagram.com/ermek_host_demo",
                "price_from": 30000,
                "is_featured": True,
                "services": [
                    {
                        "title": "Ведение свадьбы",
                        "description": "Полное сопровождение мероприятия.",
                        "price_from": 30000,
                        "price_to": 60000,
                    },
                ],
            },
            {
                "business_name": "Focus KG Studio",
                "category": photographers,
                "city": osh,
                "description": "Фото и видео съёмка свадеб, love story и семейных мероприятий.",
                "address": "Ош, ул. Ленина 45",
                "phone": "+996700444555",
                "whatsapp_phone": "+996700444555",
                "email": "focus@jarjar.local",
                "instagram_url": "https://instagram.com/focus_kg_demo",
                "price_from": 25000,
                "is_featured": False,
                "services": [
                    {
                        "title": "Фотосъёмка полного дня",
                        "description": "До 10 часов съёмки.",
                        "price_from": 25000,
                        "price_to": 50000,
                    },
                    {
                        "title": "Love Story",
                        "description": "Предсвадебная фотосессия.",
                        "price_from": 8000,
                        "price_to": 15000,
                    },
                ],
            },
            {
                "business_name": "Bloom Decor",
                "category": decor,
                "city": bishkek,
                "description": "Оформление зала, фотозоны, президиума и welcome-зоны.",
                "address": "Бишкек",
                "phone": "+996700555666",
                "whatsapp_phone": "+996700555666",
                "email": "bloom@jarjar.local",
                "instagram_url": "https://instagram.com/bloom_decor_demo",
                "price_from": 40000,
                "is_featured": False,
                "services": [
                    {
                        "title": "Оформление президиума",
                        "description": "Цветы, ткань, свет, композиции.",
                        "price_from": 40000,
                        "price_to": 120000,
                    },
                ],
            },
        ]

        for item in vendors:
            services = item.pop("services")
            slug = slugify(item["business_name"], allow_unicode=True)

            vendor, _ = Vendor.objects.update_or_create(
                slug=slug,
                defaults={
                    "owner": owner,
                    "status": VendorStatus.ACTIVE,
                    "rejection_reason": "",
                    "rating_avg": 0,
                    "reviews_count": 0,
                    "leads_count": 0,
                    **item,
                },
            )

            for service in services:
                VendorService.objects.update_or_create(
                    vendor=vendor,
                    title=service["title"],
                    defaults={
                        "description": service.get("description", ""),
                        "price_from": service.get("price_from"),
                        "price_to": service.get("price_to"),
                        "is_active": True,
                    },
                )