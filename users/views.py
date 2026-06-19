from django.shortcuts import render

# Create your views here.
from django.urls import reverse_lazy
from django.contrib.auth import login

from django.contrib.auth.views import (
    LoginView,
    LogoutView
)

from django.views.generic import CreateView

from .forms import (
    LoginUserForm,
    RegisterUserForm
)
from market.models import *


class LoginUser(LoginView):
    form_class = LoginUserForm
    template_name = 'users/login.html'

    extra_context = {
        'title': 'Вход'
    }

    def form_valid(self, form):

        request = self.request


        old_session_key = request.session.session_key

        if not old_session_key:
            request.session.create()
            old_session_key = request.session.session_key

        response = super().form_valid(form)

        user = self.request.user

        session_cart = Cart.objects.filter(
            session_key=old_session_key
        ).first()

        user_cart, _ = Cart.objects.get_or_create(user=user)

        if session_cart and session_cart != user_cart:

            for item in session_cart.items.all():

                existing = CartItem.objects.filter(
                    cart=user_cart,
                    variant=item.variant
                ).first()

                if existing:
                    existing.quantity += item.quantity
                    existing.save()
                else:
                    item.cart = user_cart
                    item.save()

            session_cart.delete()

        return response

class RegisterUser(CreateView):
    form_class = RegisterUserForm
    template_name = 'users/register.html'

    def get_success_url(self):
        return reverse_lazy('users:login')


class LogoutUser(LogoutView):
    next_page = reverse_lazy('home')