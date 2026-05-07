from django.core.management.base import BaseCommand

from apps.catalog.models import Category, City


class Command(BaseCommand):
    help = "Seed jarjar cities and categories."

    def handle(self, *args, **options):
        cities = [
            ("Бишкек", "bishkek", 1),
            ("Ош", "osh", 2),
            ("Джалал-Абад", "jalal-abad", 3),
            ("Каракол", "karakol", 4),
            ("Токмок", "tokmok", 5),
            ("Кара-Балта", "kara-balta", 6),
            ("Нарын", "naryn", 7),
            ("Талас", "talas", 8),
            ("Баткен", "batken", 9),
            ("Чолпон-Ата", "cholpon-ata", 10),
        ]

        categories = [
            ("Банкетные залы", "banquet-halls", "Залы для свадеб, тоев и мероприятий.", 1),
            ("Ведущие", "hosts", "Тамада, ведущие и MC.", 2),
            ("Фотографы", "photographers", "Фотосъёмка мероприятий.", 3),
            ("Видеографы", "videographers", "Видеосъёмка и монтаж.", 4),
            ("Декор", "decor", "Оформление залов и мероприятий.", 5),
            ("Музыка", "music", "Живая музыка, DJ и аппаратура.", 6),
            ("Платья", "dresses", "Свадебные и вечерние платья.", 7),
            ("Кортеж", "cars", "Авто для свадеб и мероприятий.", 8),
            ("Кейтеринг", "catering", "Еда, фуршет и обслуживание.", 9),
            ("Кондитеры", "cakes", "Торты и сладости.", 10),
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

        self.stdout.write(self.style.SUCCESS("Catalog seeded successfully."))