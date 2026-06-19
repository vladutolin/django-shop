from django.contrib import admin
from django.utils.html import mark_safe
# Register your models here.
from .models import *


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name', 'slug')
    prepopulated_fields = {"slug": ("name",)}

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    readonly_fields = ("image_preview",)

    def image_preview(self, obj):
        if obj.pk and obj.image:
            return mark_safe(
                f'<img src="{obj.image.url}" width="80" style="border-radius:6px;" />'
            )
        return "-"

@admin.register(ProductVariant)
class ProductVariantAdmin(admin.ModelAdmin):
    list_display = ('product', 'color', 'size', 'price', 'is_main', 'image_thumb')
    list_filter = ('color', 'size', 'is_main')
    search_fields = ('product__name',)

    inlines = [ProductImageInline]

    def image_thumb(self, obj):
        first_image = obj.images.order_by('order').first()
        if first_image:
            return mark_safe(
                f'<img src="{first_image.image.url}" width="50" height="50" style="object-fit:cover; border-radius:8px;" />'
            )
        return "-"

@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ('variant', 'order', 'image', 'image_preview')
    list_filter = ('variant',)

    def image_preview(self, obj):
        if obj.image:
            return mark_safe(f'<img src="{obj.image.url}" width="60" height="60" style="object-fit:cover; border-radius:6px;" />')
        return "-"
class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 1
    readonly_fields = ("variant_preview",)

    def variant_preview(self, obj):
        first_image = obj.images.order_by('order').first()
        if first_image:
            return mark_safe(
                f'<img src="{first_image.image.url}" width="60" style="border-radius:6px;" />'
            )
        return "-"

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'product_preview')
    list_filter = ('category', )
    search_fields = ('name', 'category',)
    inlines = [ProductVariantInline,]

    def product_preview(self, obj):
        variant = obj.variants.first()
        if variant:
            img = variant.images.order_by('order').first()
            if img:
                return mark_safe(
                    f'<img src="{img.image.url}" width="60" style="border-radius:8px;" />'
                )
        return "-"

class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ('variant', 'quantity')


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'session_key', 'created_at')
    inlines = [CartItemInline]


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('variant', 'price', 'quantity')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'status', 'total_price', 'created_at')
    list_filter = ('status',)
    search_fields = ('user__username',)
    inlines = [OrderItemInline]

