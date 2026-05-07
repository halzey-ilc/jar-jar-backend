from django.db import models

from apps.common.models import BaseModel


class City(BaseModel):
    name = models.CharField(
        max_length=120,
        unique=True,
    )
    slug = models.SlugField(
        max_length=140,
        unique=True,
        allow_unicode=True,
        db_index=True,
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
    )
    ordering = models.PositiveIntegerField(
        default=0,
        db_index=True,
    )

    class Meta:
        db_table = "cities"
        ordering = ("ordering", "name")
        verbose_name = "City"
        verbose_name_plural = "Cities"

    def __str__(self) -> str:
        return self.name


class Category(BaseModel):
    name = models.CharField(
        max_length=120,
        unique=True,
    )
    slug = models.SlugField(
        max_length=140,
        unique=True,
        allow_unicode=True,
        db_index=True,
    )
    description = models.TextField(
        blank=True,
    )
    icon = models.ImageField(
        upload_to="catalog/categories/icons/%Y/%m/%d/",
        null=True,
        blank=True,
    )
    cover_image = models.ImageField(
        upload_to="catalog/categories/covers/%Y/%m/%d/",
        null=True,
        blank=True,
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
    )
    ordering = models.PositiveIntegerField(
        default=0,
        db_index=True,
    )

    class Meta:
        db_table = "categories"
        ordering = ("ordering", "name")
        verbose_name = "Category"
        verbose_name_plural = "Categories"

    def __str__(self) -> str:
        return self.name