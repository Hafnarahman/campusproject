from django.shortcuts import render,redirect
from django.views.generic import CreateView,ListView,UpdateView,DeleteView,DetailView,TemplateView
from django.contrib.auth.views import LoginView,LogoutView
from django.contrib import messages
from django.urls import reverse_lazy
from market.forms import UserRegisterForm,UserLoginForm,ProductUpdateForm
from market.models import User,Product,Cart,Profile,Order
from django.views import View
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.shortcuts import get_object_or_404
import razorpay
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.mail import send_mail
from django.urls import reverse


MAX_ATTEMPTS = 3


client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


class UserRegisterView(CreateView):
    model = User
    form_class = UserRegisterForm
    template_name = 'register.html'
    success_url = reverse_lazy('login_view')  

class UserLoginView(LoginView):
    template_name = 'login.html'
    authentication_form = UserLoginForm

    def form_valid(self, form):
        response = super().form_valid(form)
        role = form.cleaned_data.get('role')

        if role == 'buyer':
            return redirect('buyer_view')
        else:
            return redirect('seller_view')
        
        
class HomePageView(TemplateView):
    template_name = 'home.html'


class ProfileDashboardView(LoginRequiredMixin, UpdateView):
    model = Profile
    fields = ['email', 'department', 'profile_pic']
    template_name = 'profile.html'
    success_url = reverse_lazy('profile_view')

    def get_object(self, queryset=None):
        profile, created = Profile.objects.get_or_create(user=self.request.user)
        return profile



class BuyerHomeView(ListView):
    model = Product
    template_name = 'buyer_home.html'
    context_object_name = 'products'
    ordering = ['-created_at']

    def get_queryset(self):
        queryset = Product.objects.all().order_by('-created_at')
        query = self.request.GET.get("q")
        if query:
            queryset = queryset.filter(name__icontains=query)
        return queryset


class SellerHomeView(View):
    def get(self, request):
        products = Product.objects.filter(seller=request.user)
        return render(request, 'seller_home.html', {'products': products})
    
class ProductCreateView(CreateView):
    model = Product
    template_name = 'add_product.html'
    fields = ['name', 'price', 'description', 'image']
    success_url = reverse_lazy('seller_view')

    def form_valid(self, form):
        form.instance.seller = self.request.user
        return super().form_valid(form)
    

class ProductUpdateView(UpdateView):
    model = Product
    template_name = 'edit_product.html'
    form_class = ProductUpdateForm
    success_url = reverse_lazy('seller_view')

    def get_queryset(self):
        return Product.objects.filter(seller=self.request.user)



class ProductDeleteView(DeleteView):
    model = Product
    template_name = 'delete_product.html'
    success_url = reverse_lazy('seller_view')

    def get_queryset(self):
        return Product.objects.filter(seller=self.request.user)


class AddToCartView(View):
    def get(self, request, product_id):
        product = Product.objects.get(id=product_id)

        item, created = Cart.objects.get_or_create(
            user=request.user,
            product=product
        )

        if not created:
            item.quantity += 1
            item.save()

        return redirect('cart_view')
    

class CartPageView(View):
    def get(self, request):
        cart_items = Cart.objects.filter(user=request.user)
        total = sum(item.subtotal() for item in cart_items)

        return render(request, 'add_to_cart.html', {
            'cart_items': cart_items,
            'total': total,
        })

class RemoveCartItemView(View):
    def get(self, request, item_id):
        Cart.objects.get(id=item_id, user=request.user).delete()
        return redirect('cart_view')

class BuyNowView(View):
    def get(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)

        # Create Razorpay order
        amount_paise = int(product.price * 100)
        payment = client.order.create({
            "amount": amount_paise,
            "currency": "INR",
            "payment_capture": 1,
        })

        # Store product id in session to create Order after payment
        request.session['buy_now_product_id'] = product.id

        return render(request, "payment.html", {
            "order_id": payment['id'],      # Razorpay order id
            "amount": product.price,
            "razorpay_key": settings.RAZORPAY_KEY_ID,
            "single": True
        })


    
class CartBuyView(View):
    def get(self, request):
        cart_items = Cart.objects.filter(user=request.user)
        total = sum(float(item.subtotal()) for item in cart_items)
        amount_paise = int(total * 100)

        payment = client.order.create({
            "amount": amount_paise,
            "currency": "INR",
            "payment_capture": 1
        })

        # Store cart item IDs in session for order creation after payment
        request.session['cart_items'] = [item.id for item in cart_items]

        return render(request, "payment.html", {
            "order_id": payment['id'],
            "amount": total,
            "razorpay_key": settings.RAZORPAY_KEY_ID,
            "cart": True
        })

    
class PaymentSuccessView(View):
    def get(self, request):
        # Fetch BuyNow product
        buy_now_product_id = request.session.pop('buy_now_product_id', None)

        # Fetch Cart items
        cart_item_ids = request.session.pop('cart_items', [])

        orders = []

        # Handle BuyNow product
        if buy_now_product_id:
            product = get_object_or_404(Product, id=buy_now_product_id)
            order = Order.objects.create(
                buyer=request.user,
                seller=product.seller,
                product_name=product.name,
                product_price=product.price,
                product_image=product.image,
                is_paid=True
            )
            orders.append(order)
            product.delete()  # Remove product from marketplace

        # Handle Cart products
        if cart_item_ids:
            cart_items = Cart.objects.filter(id__in=cart_item_ids)
            for item in cart_items:
                order = Order.objects.create(
                    buyer=request.user,
                    seller=item.product.seller,
                    product_name=item.product.name,
                    product_price=item.product.price,
                    product_image=item.product.image,
                    is_paid=True
                )
                orders.append(order)
                item.product.delete()  # Remove product from marketplace
            cart_items.delete()

        # Render success page with all orders
        return render(request, "success.html", {"orders": orders})


class PaymentSuccessView(View):
    def get(self, request):
        # Fetch BuyNow product
        buy_now_product_id = request.session.pop('buy_now_product_id', None)

        # Fetch Cart items
        cart_item_ids = request.session.pop('cart_items', [])

        orders = []

        # Handle BuyNow product
        if buy_now_product_id:
            product = get_object_or_404(Product, id=buy_now_product_id)
            order = Order.objects.create(
                buyer=request.user,
                seller=product.seller,
                product_name=product.name,
                product_price=product.price,
                product_image=product.image,
                is_paid=True
            )
            orders.append(order)
            product.delete()  # Remove product from marketplace

            # Send email for Buy Now
            self.send_order_emails(order)

        # Handle Cart products
        if cart_item_ids:
            cart_items = Cart.objects.filter(id__in=cart_item_ids)
            for item in cart_items:
                order = Order.objects.create(
                    buyer=request.user,
                    seller=item.product.seller,
                    product_name=item.product.name,
                    product_price=item.product.price,
                    product_image=item.product.image,
                    is_paid=True
                )
                orders.append(order)
                item.product.delete()  # Remove product from marketplace

                # Send email for each cart item
                self.send_order_emails(order)

            cart_items.delete()

        # Render success page with all orders
        return render(request, "success.html", {"orders": orders})

    # ---------------------------
    # EMAIL FUNCTION (ADDED ONLY)
    # ---------------------------
    def send_order_emails(self, order):
        buyer_email = order.buyer.email
        seller_email = order.seller.email

        product_name = order.product_name
        order_id = order.order_id

        # Email to Buyer
        buyer_subject = "Order Confirmed - CampusKart"
        buyer_message = f"""
Hi {order.buyer.username},

Your order has been successfully placed!

Product: {product_name}
Order ID: {order_id}

Thank you for using CampusKart!
        """

        if buyer_email:
            send_mail(
                buyer_subject,
                buyer_message,
                settings.EMAIL_HOST_USER,
                [buyer_email],
                fail_silently=False,
            )

        # Email to Seller
        seller_subject = "Your Product Has Been Purchased - CampusKart"
        seller_message = f"""
Hi {order.seller.username},

Your product has been purchased.

Product: {product_name}
Order ID: {order_id}

Please contact the buyer inside campus for delivery.
        """

        if seller_email:
            send_mail(
                seller_subject,
                seller_message,
                settings.EMAIL_HOST_USER,
                [seller_email],
                fail_silently=False,
            )


class SellerOrdersView(LoginRequiredMixin, ListView):
    model = Order
    template_name = "seller_orders.html"
    context_object_name = "orders"

    def get_queryset(self):
        return Order.objects.filter(seller=self.request.user).order_by('-created_at')
    


class BuyerOrdersView(LoginRequiredMixin, ListView):
    model = Order
    template_name = "buyers_order.html"
    context_object_name = "orders"

    def get_queryset(self):
        # Fetch only orders of the logged-in user, latest first
        return Order.objects.filter(buyer=self.request.user).order_by('-created_at')

  

class UserLogoutView(LogoutView):
    next_page = 'login_view'
    http_method_names = ['get', 'post', 'head', 'options', 'trace']

    def get(self, request, *args, **kwargs):
        return self.post(request, *args, **kwargs)


def forgot_password(request):
    if request.method == "POST":
        username = request.POST.get("username")
        college_id = request.POST.get("college_id")
        new_password = request.POST.get("new_password")

        try:
            user = User.objects.get(username=username)

            # Check the college_id
            if user.college_id == college_id:
                user.set_password(new_password)
                user.save()
                messages.success(request, "Password reset successful! Please login.")
                return redirect('login_view')
            else:
                messages.error(request, "Incorrect College ID.")

        except User.DoesNotExist:
            messages.error(request, "User not found.")

    return render(request, "forgot_password.html")