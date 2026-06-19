from rest_framework import serializers
from .models import Product,  ProductVariant, ProductImage, Cart, CartItem, OrderItem, Order

class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = (
            'id',
            'image',
        )

class ProductVariantSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True)

    class Meta:
        model = ProductVariant
        fields = (
            'id',
            'price',
            'size',
            'color',
            'images',
        )


class ProductCatalogSerializer(serializers.ModelSerializer):
    variants = ProductVariantSerializer(
        source='main_variants',
        many=True
    )

    class Meta:
        model = Product
        fields = (
            'id',
            'name',
            'variants',
        )


class ProductDetailSerializer(serializers.ModelSerializer):

    variants = ProductVariantSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Product
        fields = (
            'id',
            'name',
            'description',
            'variants',
        )



class AddCartItemSerializer(serializers.Serializer):
    variant = serializers.PrimaryKeyRelatedField(
        queryset=ProductVariant.objects.all()
    )

    quantity = serializers.IntegerField(
        min_value=1
    )


class UpdateCartItemSerializer(serializers.Serializer):
    variant = serializers.PrimaryKeyRelatedField(
        queryset=ProductVariant.objects.all()
    )
    quantity = serializers.IntegerField(min_value=1)


class RemoveCartItemSerializer(serializers.Serializer):
    variant = serializers.PrimaryKeyRelatedField(
        queryset=ProductVariant.objects.all()
    )


class CartItemSerializer(serializers.ModelSerializer):

    product_name = serializers.CharField(
        source='variant.product.name',
        read_only=True
    )

    price = serializers.DecimalField(
        source='variant.price',
        max_digits=10,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = CartItem
        fields = (
            'id',
            'product_name',
            'price',
            'quantity',
        )



class CartSerializer(serializers.ModelSerializer):

    items = CartItemSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Cart
        fields = (
            'id',
            'items',
            'total_price',
        )



class OrderCreateSerializer(serializers.Serializer):

    first_name = serializers.CharField(
        max_length=50
    )

    last_name = serializers.CharField(
        max_length=50
    )

    address = serializers.CharField()

    email = serializers.EmailField()


class OrderItemSerializer(serializers.ModelSerializer):

    product_name = serializers.CharField(
        source='variant.product.name'
    )

    class Meta:
        model = OrderItem

        fields = (
            'id',
            'product_name',
            'variant',
            'price',
            'quantity',
        )

class OrderListSerializer(serializers.ModelSerializer):

    class Meta:

        model = Order

        fields = (
            'id',
            'created_at',
            'status',
            'total_price',
        )


class OrderDetailSerializer(serializers.ModelSerializer):

    items = OrderItemSerializer(
        many=True,
        read_only=True
    )


    class Meta:

        model = Order

        fields = (
            'id',

            'created_at',

            'first_name',
            'last_name',
            'address',
            'email',

            'status',
            'total_price',

            'items',
        )