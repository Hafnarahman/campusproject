"""
URL configuration for campus_marketplace project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from market import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('register/',views.UserRegisterView.as_view(),name='register_view'),
    path('login',views.UserLoginView.as_view(),name='login_view'),
    path('',views.HomePageView.as_view(),name="home_view"),
    path('profile/',views.ProfileDashboardView.as_view(), name='profile_view'),
    path('buyer',views.BuyerHomeView.as_view(),name="buyer_view"),
    path('seller',views.SellerHomeView.as_view(),name="seller_view"),
    path('seller/add/',views.ProductCreateView.as_view(),name='add_product'),
    path('seller/edit/<int:pk>/',views.ProductUpdateView.as_view(),name='edit_product'),
    path('seller/delete/<int:pk>/',views.ProductDeleteView.as_view(),name='delete_product'),
    path('add-to-cart/<int:product_id>/',views.AddToCartView.as_view(),name='add_to_cart'),
    path('cart/',views.CartPageView.as_view(),name='cart_view'),
    path('remove/<int:item_id>/',views.RemoveCartItemView.as_view(),name='remove_cart_item'),
    path('buy-now/<int:product_id>/',views.BuyNowView.as_view(),name='buy_now'),
    path('cart-buy/',views.CartBuyView.as_view(),name='cart_buy'),
    path("payment-success/",views.PaymentSuccessView.as_view(),name="success_view"),
    path('logout/',views.UserLogoutView.as_view(),name='logout_view'),
    path("seller-orders/",views.SellerOrdersView.as_view(), name="seller_orders"),
    path('my-orders/',views.BuyerOrdersView.as_view(), name='buyer_orders'),
    path('forgot-password/', views.forgot_password, name='forgot_password'),


]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
