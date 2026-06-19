from django.db import models
from django.contrib.auth import get_user_model
from django.db.models import Prefetch


# Create your models here.
class ProductQuerySet(models.QuerySet):
    def catalog(self):
        return (
            self.select_related('category')
            .prefetch_related(
                Prefetch(
                    'variants',
                    queryset=ProductVariant.objects
                    .filter(is_main=True)
                    .prefetch_related(
                        Prefetch('images',
                                 queryset=ProductImage.objects.order_by('order'))),
                    to_attr='main_variants'
                )
            )
        )

    def detail(self):
        return (
            self.select_related('category')
            .prefetch_related(
                Prefetch(
                    'variants',
                    queryset=ProductVariant.objects.prefetch_related(
                        Prefetch(
                            'images',
                            queryset=ProductImage.objects.order_by('order')
                        )
                    )
                )
            )
        )

    def by_category(self, slug):
        return self.filter(category__slug=slug)

class ProductManager(models.Manager):
    def get_queryset(self):
        return ProductQuerySet(self.model, using=self._db)

    def catalog(self):
        return self.get_queryset().catalog()

    def detail(self):
        return self.get_queryset().detail()


class OrderQuerySet(models.QuerySet):
    def for_user(self, user):
        return (
            self.filter(user=user)
        )

    def detail(self):
        return (
            self.prefetch_related(
                'items',
                'items__variant',
                'items__variant__product'
            )
        )


class OrderManager(models.Manager):
    def get_queryset(self):
        return OrderQuerySet(self.model, using=self._db)

    def for_user(self, user):
        return self.get_queryset().for_user(user)

    def detail(self):
        return self.get_queryset().detail()


# товар + вариант твоара + картинки варианта + категории + корзина + товар в корзине + заказ + товар в заказе

class Category(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    category = models.ForeignKey('Category', on_delete=models.PROTECT, related_name='products')

    objects = ProductManager()

    def __str__(self):
        return self.name

    @property
    def main_variant(self):
        return next(
            (variant for variant in self.variants.all() if variant.is_main),
            None
        )

class ProductVariant(models.Model):
    product = models.ForeignKey('Product', on_delete=models.CASCADE, related_name='variants')

    price = models.DecimalField(max_digits=10, decimal_places=2)
    size = models.CharField(max_length=10)
    color = models.CharField(max_length=30)
    is_main = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['product', 'color', 'size'],
                name='unique_variant'
            )
        ]

    def main_image(self):
        return self.images.order_by('order').first()

    def __str__(self):
        return f"{self.product.name} ({self.color}, {self.size})"


class ProductImage(models.Model):
    variant = models.ForeignKey('ProductVariant', on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='products/')
    order = models.PositiveIntegerField(default=0)



class Cart(models.Model):
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, null=True, blank=True)
    session_key = models.CharField(max_length=40, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    @property
    def total_price(self):
        return sum(
            item.variant.price * item.quantity
            for item in self.items.all()
        )

class CartItem(models.Model):
    variant = models.ForeignKey('ProductVariant', on_delete=models.CASCADE, related_name='cart_items')
    cart = models.ForeignKey('Cart', on_delete=models.CASCADE, related_name='items')
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['cart', 'variant'],
                name='unique_cart_variant'
            )
        ]

class Order(models.Model):
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, related_name='orders')
    created_at = models.DateTimeField(auto_now_add=True)
    first_name = models.CharField(max_length=50, blank=True)
    last_name = models.CharField(max_length=50, blank=True)
    address = models.TextField(blank=True)
    email = models.EmailField(blank=True)
    STATUS_CHOICES = [
        ("new", "New"),
        ("paid", "Paid"),
        ("shipped", "Shipped"),
        ("done", "Done"),
    ]

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    objects = OrderManager()
class OrderItem(models.Model):
    order = models.ForeignKey('Order', on_delete=models.CASCADE, related_name='items')
    variant = models.ForeignKey('ProductVariant', on_delete=models.CASCADE, related_name='order_items')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

