
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import mixins, status
from .models import Product, Order
from .serializers import ProductCatalogSerializer, ProductDetailSerializer, CartSerializer, AddCartItemSerializer, \
    UpdateCartItemSerializer, RemoveCartItemSerializer, OrderListSerializer, OrderCreateSerializer, \
    OrderDetailSerializer
from .services import CartService, OrderService
from rest_framework.viewsets import GenericViewSet
from rest_framework.decorators import action
class ProductCatalogApiView(ListAPIView):
    serializer_class = ProductCatalogSerializer

    def get_queryset(self):
        return Product.objects.all()

class ProductDetailAPIView(RetrieveAPIView):

    queryset = Product.objects.detail()
    serializer_class = ProductDetailSerializer

class OrderViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    GenericViewSet
):
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # return (
        #     Order.objects
        #     .filter(
        #         user=self.request.user
        #     )
        #     .prefetch_related(
        #         'items',
        #         'items__variant',
        #         'items__variant__product',
        #     )
        #     .order_by(
        #         '-created_at'
        #     )
        # )
        queryset = Order.objects.for_user(self.request.user)
        if self.action == 'retrieve':
            queryset = queryset.detail()
        return queryset

    def get_serializer_class(self):
        if self.action == 'list':
            return OrderListSerializer
        if self.action == 'create_order':
            return OrderCreateSerializer
        return OrderDetailSerializer

    @action(
        detail=False,
        methods=['post'],
        url_path='create_order'
    )
    def create_order(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = OrderService.create_order(
            user=request.user,
            **serializer.validated_data
        )
        result_serializer = OrderDetailSerializer(order)
        return Response(
            result_serializer.data,
            status=status.HTTP_201_CREATED
        )
class CartViewSet(GenericViewSet):

    permission_classes = [IsAuthenticated]

    def list(self, request):
        cart = CartService.get_cart(request.user)
        serializer = CartSerializer(cart)
        return Response(serializer.data)

    @action(detail=False, methods=["post"])
    def add_item(self, request):
        serializer = AddCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        CartService.add_item(
            user=request.user,
            variant=data["variant"],
            quantity=data["quantity"],
        )

        return Response({"status": "added"})

    @action(detail=False, methods=["patch"])
    def update_item(self, request):
        serializer = UpdateCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        CartService.update_item(
            user=request.user,
            variant=data["variant"],
            quantity=data["quantity"],
        )

        return Response({"status": "updated"})

    @action(detail=False, methods=["delete"])
    def remove_item(self, request):
        serializer = RemoveCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        variant = serializer.validated_data["variant"]

        CartService.remove_item(
            user=request.user,
            variant=variant,
        )

        return Response({"status": "deleted"})


class CartAPIView(RetrieveAPIView):

    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return CartService.get_cart(
            self.request.user
        )


class AddCartItemAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = AddCartItemSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        CartService.add_item(
            user=request.user,
            variant=serializer.validated_data['variant'],
            quantity=serializer.validated_data['quantity']
        )

        return Response(
            {'status': 'ok'}
        )


class CartItemAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def patch(self, request):

        serializer = UpdateCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        CartService.update_item(
            user=request.user,
            variant=data["variant"],
            quantity=data["quantity"]
        )

        return Response({"status": "updated"})

    def delete(self, request):

        serializer = RemoveCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        variant = serializer.validated_data["variant"]

        CartService.remove_item(
            user=request.user,
            variant=variant
        )

        return Response({"status": "deleted"})