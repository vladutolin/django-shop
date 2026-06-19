from django.urls import path, re_path, register_converter, include
from .views import *
from .api_view import *
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from rest_framework.routers import DefaultRouter


urlpatterns = [
    path('', ShopHomeView.as_view(), name='home'),
    path('category/<slug:category_slug>/', ShopHomeView.as_view(), name='category'),
    path('product/<int:pk>/', ProductCardView.as_view(), name='product_card'),
    path('cart/add/<int:variant_id>/', AddToCartView.as_view(), name='cart_add'),
    path('cart/', CartView.as_view(), name='cart'),
    path('create_order/', OrderCreateView.as_view(), name='create_order'),
    path('orders/', OrdersListView.as_view(), name='orders'),
    path('order/<int:pk>/', OrderDetailView.as_view(), name='order'),
    path('api/products/', ProductCatalogApiView.as_view(), name='api_products'),
    path('api/product/<int:pk>/', ProductDetailAPIView.as_view(), name='api_product_detail'),
    path(
        'api/token/',
        TokenObtainPairView.as_view(),
        name='token_obtain_pair'
    ),

    path(
        'api/token/refresh/',
        TokenRefreshView.as_view(),
        name='token_refresh'
    ),
]

urlpatterns += [
    path(
        'api/cart1/',
        CartAPIView.as_view()
    ),

    path(
        'api/cart/item/',
        AddCartItemAPIView.as_view()
    ),

    path(
        'api/cart/items/',
        CartItemAPIView.as_view()
    ),
    path('api/', include('market.api_urls')),
]


