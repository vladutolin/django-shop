from django.db import transaction

from market.models import Cart, CartItem, Order, OrderItem


class OrderService:

    @staticmethod
    @transaction.atomic
    def create_order(
        user,
        first_name,
        last_name,
        address,
        email,
    ):

        cart = (
            Cart.objects
            .prefetch_related(
                'items',
                'items__variant',
            )
            .get(user=user)
        )

        cart_items = cart.items.all()

        if not cart_items:
            raise ValueError(
                'Cart is empty'
            )

        total_price = sum(
            item.variant.price * item.quantity
            for item in cart_items
        )


        order = Order.objects.create(
            user=user,

            first_name=first_name,
            last_name=last_name,
            address=address,
            email=email,

            total_price=total_price,
            status='new',
        )


        order_items = []

        for item in cart_items:

            order_items.append(
                OrderItem(
                    order=order,
                    variant=item.variant,
                    price=item.variant.price,
                    quantity=item.quantity,
                )
            )


        OrderItem.objects.bulk_create(
            order_items
        )


        cart.items.all().delete()


        return order



class CartService:

    @staticmethod
    def get_cart(user):
        cart, _ = Cart.objects.get_or_create(
            user=user
        )
        return cart

    @staticmethod
    def add_item(user, variant, quantity):
        cart = CartService.get_cart(user)

        item, created = CartItem.objects.get_or_create(
            cart=cart,
            variant=variant,
            defaults={
                'quantity': quantity
            }
        )

        if not created:
            item.quantity += quantity
            item.save(update_fields=['quantity'])

        return item

    @staticmethod
    def update_item(user, variant, quantity):
        item = CartItem.objects.get(
            cart__user=user,
            variant=variant
        )

        item.quantity = quantity
        item.save(update_fields=['quantity'])

        return item

    @staticmethod
    def remove_item(user, variant):
        cart = CartService.get_cart(user)

        CartItem.objects.filter(
            cart=cart,
            variant=variant
        ).delete()