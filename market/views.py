from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Prefetch
from django.http import HttpResponseNotFound
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, DetailView, TemplateView, FormView
from .models import *
from .forms import *
from django.db import transaction
# Create your views here.



class ShopHomeView(ListView):
    model = Product
    template_name = 'market/index.html'
    context_object_name = 'products'
    paginate_by = 1

    def get_queryset(self):
        qs = Product.objects.catalog()
        category = self.kwargs.get('category_slug')
        if category:
            qs = qs.by_category(category)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # query = self.request.GET.copy()
        # if 'page' in query:
        #     del query['page']
        #
        # context['querystring'] = query.urlencode()
        context['active_category'] = self.kwargs.get('category_slug')
        context['categories'] = Category.objects.all()
        return context


class ProductCardView(DetailView):
    model = Product
    template_name = 'market/product_card.html'
    context_object_name = 'product'

    def get_queryset(self):
        return (
            Product.objects
            .select_related('category')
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

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        product = self.object
        variants = list(product.variants.all())

        # variant from URL
        variant_id = self.request.GET.get('variant')

        # active variant
        active_variant = None

        if variant_id:
            active_variant = next(
                (v for v in variants if str(v.id) == str(variant_id)),
                None
            )

        if not active_variant:
            active_variant = next(
                (v for v in variants if v.is_main),
                None
            )

        if not active_variant and variants:
            active_variant = variants[0]

        context['active_variant'] = active_variant
        context['variants'] = variants
        context['active_images'] = (
            active_variant.images.all() if active_variant else []
        )

        return context


class AddToCartView(View):

    def post(self, request, variant_id):

        variant = get_object_or_404(
            ProductVariant,
            pk=variant_id
        )

        cart = self.get_cart(request)

        item, created = CartItem.objects.get_or_create(
            cart=cart,
            variant=variant,
            defaults={
                'quantity': 1
            }
        )

        if not created:
            item.quantity += 1
            item.save(update_fields=['quantity'])

        return redirect(request.META.get('HTTP_REFERER', '/'))

    def get_cart(self, request):

        if request.user.is_authenticated:

            cart, _ = Cart.objects.get_or_create(
                user=request.user
            )

            return cart

        if not request.session.session_key:
            request.session.create()

        cart, _ = Cart.objects.get_or_create(
            session_key=request.session.session_key
        )

        return cart


class CartView(TemplateView):
    template_name = 'market/cart.html'

    def get_cart(self):
        request = self.request

        if request.user.is_authenticated:
            cart, _ = Cart.objects.get_or_create(
                user=request.user
            )
            return cart

        if not request.session.session_key:
            request.session.create()

        cart, _ = Cart.objects.get_or_create(
            session_key=request.session.session_key
        )
        return cart

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        cart = self.get_cart()

        items = (
            CartItem.objects
            .filter(cart=cart)
            .select_related(
                'variant',
                'variant__product'
            )
            .prefetch_related(
                'variant__images'
            )
        )

        # можно сразу посчитать итог
        total = sum(
            item.variant.price * item.quantity
            for item in items
        )

        context['cart'] = cart
        context['items'] = items
        context['total_price'] = total

        return context


class OrderCreateView(LoginRequiredMixin, FormView):
    template_name = 'market/create_order.html'
    form_class = OrderCreateForm
    success_url = reverse_lazy('home')

    def get_cart(self):
        if self.request.user.is_authenticated:
            return Cart.objects.filter(
                user=self.request.user
            ).first()

        return Cart.objects.filter(
            session_key=self.request.session.session_key
        ).first()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        cart = self.get_cart()

        context['items'] = cart.items.select_related(
            'variant',
            'variant__product'
        )

        context['total'] = sum(
            item.variant.price * item.quantity
            for item in context['items']
        )

        return context

    def form_valid(self, form):

        cart = self.get_cart()

        if not cart:
            return self.form_invalid(form)

        items = (
            cart.items
            .select_related(
                'variant',
                'variant__product'
            )
        )

        total_price = sum(
            item.variant.price * item.quantity
            for item in items
        )

        with transaction.atomic():

            order = form.save(commit=False)

            order.user = self.request.user
            order.total_price = total_price

            order.save()

            for item in items:
                OrderItem.objects.create(
                    order=order,
                    variant=item.variant,
                    quantity=item.quantity,
                    price=item.variant.price,
                )

            cart.items.all().delete()

        return super().form_valid(form)

class OrdersListView(LoginRequiredMixin, ListView):
    model = Order
    template_name = 'market/orders.html'
    context_object_name = 'orders'
    paginate_by = 10

    def get_queryset(self):
        qs = Order.objects.filter(user=self.request.user).order_by('-created_at')
        return qs

from django.views.generic import DetailView
from django.http import Http404


class OrderDetailView(LoginRequiredMixin, DetailView):
    model = Order
    template_name = 'market/order.html'
    context_object_name = 'order'

    def get_queryset(self):
        return (
            Order.objects
            .filter(user=self.request.user)
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        order = self.object

        items = (
            OrderItem.objects
            .filter(order=order)
            .select_related(
                'variant',
                'variant__product'
            )
            .prefetch_related(
                'variant__images'
            )
        )

        context['items'] = items

        return context


def page_not_found(request, exception):
    return HttpResponseNotFound('zalupa')