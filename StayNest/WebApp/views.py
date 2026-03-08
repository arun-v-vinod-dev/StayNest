from django.db.models import Q
from django.db.models.aggregates import Sum
from django.shortcuts import render, redirect, get_object_or_404
# for file storing
from django.utils.datastructures import MultiValueDictKeyError
from django.core.files.storage import FileSystemStorage
from django.core.mail import send_mail
from  django.conf import settings

from django.contrib.auth.hashers import check_password, make_password
from django.contrib import messages
from datetime import datetime, timedelta, date
import razorpay
from razorpay import errors
import json

from WebApp.models import UserRegistrationDb, PropertyDb, PropertyImageDb, BookingDb, SavedPropertyDb, EnquiryDb, ContactMessage
from AdminApp.models import CategoryDb

# Create your views here.
def home_page(request):
    categories = CategoryDb.objects.all()
    properties = PropertyDb.objects.filter(is_available=True)
    featured_property = properties.order_by("-id").first()
    if featured_property:
        properties = properties.exclude(id=featured_property.id)
    sidebar_properties = properties.order_by("-created_at")[:2]
    more_properties = properties[2:4]
    return render(request, "Home.html", {
        "category": categories,
        "featured_property": featured_property,
        "sidebar_properties": sidebar_properties,
        "more_properties": more_properties,
    })

def signin_signup(request):
    return render(request, "signin_signup.html")

def user_registration(request):
    if request.method == "POST":
        name = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm = request.POST.get("confirm_password")
        role =request.POST.get("role")
        # print("ROLE:", role)
        is_approved = True if role == "customer" else False
        # Password check
        if password != confirm:
            return redirect("signin_signup")

        if UserRegistrationDb.objects.filter(Username=name).exists():
            # username already exists
            return redirect("signin_signup")

        elif UserRegistrationDb.objects.filter(Email=email).exists():
            # email id already exists
            return redirect("signin_signup")

        else:
            hashed_password = make_password(password)
            hashed_confirm = make_password(confirm)
            obj = UserRegistrationDb(
                Username=name, Email=email, Password=hashed_password, Confirm_Password=hashed_confirm, Role=role, is_approved=is_approved
            )
            print("role:",role)
            obj.save()

        request.session['Username'] = obj.Username
        request.session['Role'] = obj.Role

        if role == "owner":
            return redirect("home")
        else:
            return redirect("home")


def user_login(request):
    if request.method == "POST":
        uname = request.POST.get("username")
        password = request.POST.get("password")

        user = UserRegistrationDb.objects.filter(Username=uname).first()

        if user and check_password(password, user.Password):
            request.session['Username'] = user.Username
            request.session['Role'] = user.Role

            if user.Role == "owner":
                return redirect("home")
                # return redirect("owner_home_page")
            else:
                return redirect("home")

        else:
            return redirect("signin_signup")

    return redirect("signin_signup")

def user_logout(request):
    # del request.session['Username']
    # del request.session['Role']
    request.session.flush()
    return redirect("signin_signup")

def add_property(request):
    categories = CategoryDb.objects.all()
    username = request.session.get("Username")
    if not username:
        return redirect("signin_signup")
    user_profile = UserRegistrationDb.objects.get(Username=username)

    if request.method == "POST":
        # Amenities
        amenities_list = request.POST.getlist("amenities")
        amenities_string = ", ".join(amenities_list)

        property_obj = PropertyDb.objects.create(
            owner=user_profile,
            property_name=request.POST.get("property_name"),
            category=request.POST.get("product_category"),
            description=request.POST.get("description"),
            mobile = request.POST.get("contact"),
            features=request.POST.get("features"),
            price_per_day=request.POST.get("price_day") or None,
            price_per_month=request.POST.get("price_month") or None,
            amenities=amenities_string,
            # House
            floors=request.POST.get("floors") or None,
            rooms=request.POST.get("rooms") or None,
            guest=request.POST.get("guest") or None,
            kitchen=request.POST.get("kitchen") or None,
            garden=request.POST.get("garden") or None,
            # Apartment
            floor_number=request.POST.get("floor_number") or None,
            room_number=request.POST.get("room_number") or None,
            guest_number=request.POST.get("guest_number") or None,
            kitchen_apart=request.POST.get("kitchen_apart") or None,
            lift=request.POST.get("lift") or None,
            # Warehouse
            warehouse_type=request.POST.get("warehouse_type") or None,
            warehouse_area=request.POST.get("warehouse_area") or None,

            # Location
            location=request.POST.get("location"),
            latitude=request.POST.get("latitude"),
            longitude=request.POST.get("longitude"),
        )

        # Save Multiple Images
        images = request.FILES.getlist("images")

        for img in images:
            PropertyImageDb.objects.create(
                property=property_obj,
                image=img
            )

        return redirect("dashboard")

    return render(request, "owner_post.html", {"categories":categories})


def my_properties(request):
    username = request.session.get("Username")
    if not username:
        return redirect("signin_signup")
    user_profile = get_object_or_404(UserRegistrationDb, Username=username)

    properties = PropertyDb.objects.filter(owner=user_profile).order_by("-id")
    return render(request, "display_post.html", {'properties':properties})


def delete_property(request, pk):
    username = request.session.get("Username")
    if not username:
        return redirect("signin_signup")

    user_profile = get_object_or_404(UserRegistrationDb, Username=username)
    property_obj = get_object_or_404(PropertyDb, id=pk, owner=user_profile)
    property_obj.delete()

    return redirect("my_properties")


def edit_property(request, pk):
    categories = CategoryDb.objects.all()
    username = request.session.get("Username")
    if not username:
        return redirect("signin_signup")
    user_profile = get_object_or_404(UserRegistrationDb, Username=username)
    property_obj = get_object_or_404(PropertyDb, id=pk, owner=user_profile)
    amenities_list = []
    if property_obj.amenities:
        amenities_list = [a.strip() for a in property_obj.amenities.split(",")]

    if request.method == "POST":
        amenities_string = ",".join(request.POST.getlist("amenities"))

        PropertyDb.objects.filter(id=pk, owner=user_profile).update(
            property_name=request.POST.get("property_name"),
            category=request.POST.get("product_category"),
            description=request.POST.get("description"),
            features=request.POST.get("features"),
            mobile = request.POST.get("contact"),
            price_per_day=request.POST.get("price_day") or None,
            price_per_month=request.POST.get("price_month") or None,
            amenities=amenities_string,
            location=request.POST.get("location"),
            latitude=request.POST.get("latitude"),
            longitude=request.POST.get("longitude"),
            # House
            floors=request.POST.get("floors") or None,
            rooms=request.POST.get("rooms") or None,
            guest=request.POST.get("guest") or None,
            kitchen=request.POST.get("kitchen") or None,
            garden=request.POST.get("garden") or None,
            # Apartment
            floor_number=request.POST.get("floor_number") or None,
            room_number=request.POST.get("room_number") or None,
            guest_number=request.POST.get("guest_number") or None,
            kitchen_apart=request.POST.get("kitchen_apart") or None,
            lift=request.POST.get("lift") or None,
            # Warehouse
            warehouse_type=request.POST.get("warehouse_type") or None,
            warehouse_area=request.POST.get("warehouse_area") or None,
        )
        # delete image
        delete_ids = request.POST.getlist("delete_images")
        if delete_ids:
            for img_id in delete_ids:
                try:
                    image_obj = PropertyImageDb.objects.get(
                        id=img_id,
                        property=property_obj
                    )
                    image_obj.delete()
                except PropertyImageDb.DoesNotExist:
                    pass

        images = request.FILES.getlist("images")
        for img in images:
            PropertyImageDb.objects.create(
                property=property_obj,
                image=img
            )
        return redirect("my_properties")
    return render(request, "edit_property.html", {"property": property_obj, 'category':categories, "amenities_list": amenities_list})

def dashboard(request):
    username = request.session.get("Username")
    role = request.session.get("Role")
    if not username:
        return redirect("signin_signup")
    # ================= OWNER DASHBOARD =================
    if role == "owner":
        user_profile = UserRegistrationDb.objects.get(Username=username)
        properties = PropertyDb.objects.filter(owner=user_profile).order_by("-id")
        owner = get_object_or_404(UserRegistrationDb, Username=username)
        total_revenue = BookingDb.objects.filter(property__owner=owner, payment_status="Paid").aggregate(total=Sum("total_amount"))["total"] or 0
        total_bookings = BookingDb.objects.filter(property__owner=owner, payment_status="Paid").count()
        new_enquiry = EnquiryDb.objects.filter(property__owner=owner, is_read_by_owner=False).order_by("-id").first()
        if new_enquiry:
            new_enquiry.is_read_by_owner = True
            new_enquiry.save()
        context = {
            "total_properties": properties.count(),
            "available_properties": properties.filter(is_available=True).count(),
            "recent_properties": properties,
            "total_revenue": total_revenue,
            "total_bookings":total_bookings,
            "is_approved": user_profile.is_approved,
            "new_enquiry": new_enquiry
        }
        return render(request, "owner_dashboard.html", context)

    # ================= CUSTOMER DASHBOARD =================
    elif role == "customer":
        today = date.today()
        bookings = BookingDb.objects.filter(user__Username=username, payment_status="Paid").order_by("-id")
        enquiries_count = EnquiryDb.objects.filter(user__Username=username).order_by("-id").count()
        upcoming_booking = BookingDb.objects.filter(user__Username=username, payment_status="Paid", checkout__gte=today).order_by("checkin")
        new_reply = EnquiryDb.objects.filter(user__Username=username, status="Replied", is_read_by_customer=False).order_by("-id").first()
        if new_reply:
            new_reply.is_read_by_customer = True
            new_reply.save()
        context = {
            "total_bookings": bookings.count(),
            "recent_bookings": bookings[:4],
            "upcoming_bookings": upcoming_booking,
            "total_upcoming": upcoming_booking.count(),
            "enquiries_count": enquiries_count,
            "new_reply": new_reply
        }
        return render(request, "customer_dashboard.html", context)
    return redirect("home")


def all_properties(request):
    properties = PropertyDb.objects.filter(is_available=True).order_by("-id")
    categories = CategoryDb.objects.all()
    return render(request, "all_properties.html", {"properties": properties, "total_properties": properties.count(), 'category':categories})

def single_property(request, pk):
    property_obj = get_object_or_404(PropertyDb, id=pk)
    amenities_list = []
    if property_obj.amenities:
        amenities_list = [a.strip() for a in property_obj.amenities.split(",")]

    bookings = BookingDb.objects.filter(property=property_obj, payment_status="Paid")
    events = []
    for booking in bookings:
        events.append({
            "title": "Booked",
            "start": booking.checkin.strftime("%Y-%m-%d"),
            "end": (booking.checkout + timedelta(days=1)).strftime("%Y-%m-%d"),
            "color": "#dc3545"
        })
    similar_properties = PropertyDb.objects.filter(
        Q(category=property_obj.category) |
        Q(location__icontains=property_obj.location)
    ).exclude(id=property_obj.id)[:2]
    context = {
        "property": property_obj,
        "amenities_list": amenities_list,
        "similar_properties": similar_properties,
        "events":json.dumps(events)
    }
    return render(request, "single_property.html", context)

def filter_property(request):
    categories = CategoryDb.objects.all()
    properties = PropertyDb.objects.filter(is_available=True)
    location = request.GET.get("location")
    property_type = request.GET.get("property_type")
    checkin = request.GET.get("checkin")
    checkout = request.GET.get("checkout")
    if location:
        properties = properties.filter(location__icontains=location)
    if property_type:
        properties = properties.filter(category__iexact=property_type)
    if checkin and checkout:
        try:
            checkin_date = datetime.strptime(checkin, "%Y-%m-%d").date()
            checkout_date = datetime.strptime(checkout, "%Y-%m-%d").date()
            booked_properties = BookingDb.objects.filter(
                checkin__lt=checkout_date,
                checkout__gt=checkin_date,
                payment_status="Paid"
            ).values_list("property_id", flat=True)
            properties = properties.exclude(id__in=booked_properties)
        except ValueError:
            pass
    context = {
        "properties": properties,
        "total_properties": properties.count(),
        'category': categories
    }
    return render(request, "filter_property.html", context)


def create_booking(request, pk):
    if request.method == "POST":
        username = request.session.get("Username")
        if not username:
            return redirect("signin_signup")
        user = get_object_or_404(UserRegistrationDb, Username=username)
        property_obj = get_object_or_404(PropertyDb, id=pk)
        checkin = request.POST.get("checkin")
        checkout = request.POST.get("checkout")
        if not checkin or not checkout:
            messages.error(request, "Please select valid dates.")
            return redirect("single_property", pk=pk)
        checkin_date = datetime.strptime(checkin, "%Y-%m-%d").date()
        checkout_date = datetime.strptime(checkout, "%Y-%m-%d").date()
        if checkout_date <= checkin_date:
            messages.error(request, "Checkout must be after checkin.")
            return redirect("single_property", pk=pk)
        overlapping = BookingDb.objects.filter(
            property=property_obj,
            checkin__lt=checkout_date,
            checkout__gt=checkin_date,
            payment_status="Paid"
        ).exists()
        if overlapping:
            messages.error(request, "These dates are already booked.")
            return redirect("single_property", pk=pk)
        total_days = (checkout_date - checkin_date).days
        price_per_day = property_obj.price_per_day or 0
        total_amount = total_days * price_per_day
        booking = BookingDb.objects.create(
            property=property_obj,
            user=user,
            checkin=checkin_date,
            checkout=checkout_date,
            total_days=total_days,
            total_amount=total_amount,
            payment_status="Pending"
        )

        RAZORPAY_KEY_ID = "rzp_test_0ib0jPwwZ7I1lT"
        RAZORPAY_KEY_SECRET = "VjHNO5zKeKxz8PYe7VnzwxMR"
        client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))
        payment = client.order.create({
            "amount": int(total_amount * 100),  # paise
            "currency": "INR",
            "payment_capture": 1
        })
        booking.razorpay_order_id = payment["id"]
        booking.save()
        return render(request, "payment.html", {
            "booking": booking,
            "payment": payment,
            "razorpay_key": RAZORPAY_KEY_ID
        })

    return redirect("single_property", pk=pk)



def payment_success(request):
    if request.method == "POST":
        payment_id = request.POST.get('razorpay_payment_id')
        order_id = request.POST.get('razorpay_order_id')
        signature = request.POST.get('razorpay_signature')
        booking_id = request.POST.get('booking_id')
        booking = get_object_or_404(BookingDb, id=booking_id)
        RAZORPAY_KEY_ID = "rzp_test_0ib0jPwwZ7I1lT"
        RAZORPAY_KEY_SECRET = "VjHNO5zKeKxz8PYe7VnzwxMR"
        client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))
        try:
            client.utility.verify_payment_signature({
                'razorpay_order_id': order_id,
                'razorpay_payment_id': payment_id,
                'razorpay_signature': signature
            })
            booking.payment_status = "Paid"
            booking.save()
            # Email send to customer
            subject = "Booking Confirmed - StayNest"

            message = f"""
            Hello {booking.user.Username},

            Your booking has been successfully confirmed.

            Property: {booking.property.property_name}
            Location: {booking.property.location}
            Check-in: {booking.checkin}
            Check-out: {booking.checkout}
            Total Amount: ₹{booking.total_amount}

            We look forward to hosting you!

            Thank you,
            StayNest Team"""
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL,[booking.user.Email], fail_silently=False,)
            messages.success(request, "Booking Confirmed Successfully")

        except razorpay.errors.SignatureVerificationError:
            booking.delete()  # remove failed booking
            messages.error(request, "Payment Failed!")
        return redirect("single_property", pk=booking.property.id)
    return redirect("home")

def my_bookings(request):
    username = request.session.get("Username")
    if not username:
        return redirect("signin_signup")
    user = get_object_or_404(UserRegistrationDb, Username=username)
    bookings = BookingDb.objects.filter(user=user, payment_status="Paid").order_by("-id")
    return render(request, "my_booking.html", {
        "bookings": bookings
    })

def cancel_booking(request, pk):
    username = request.session.get("Username")
    if not username:
        return redirect("signin_signup")
    booking = get_object_or_404(BookingDb, id=pk)
    booking.payment_status = "Cancelled"
    booking.save()
    return redirect("my_bookings")

def property_booked(request):
    username = request.session.get("Username")
    if not username:
        return redirect("signin_signup")
    owner = get_object_or_404(UserRegistrationDb, Username=username)
    bookings = BookingDb.objects.filter(
        property__owner=owner, payment_status="Paid"
    ).order_by("-id")
    return render(request, "property_booked_details.html", {
        "bookings": bookings
    })


def save_property(request, pk):
    username = request.session.get("Username")
    if not username:
        return redirect("signin_signup")
    user = get_object_or_404(UserRegistrationDb, Username=username)
    property_obj = get_object_or_404(PropertyDb, id=pk)
    saved = SavedPropertyDb.objects.filter(
        user=user,
        property=property_obj
    )
    if saved.exists():
        saved.delete()  # unsave
        return redirect("display_saved_properties")
    else:
        SavedPropertyDb.objects.create(
            user=user,
            property=property_obj
        )
        return redirect("all_properties")


def display_saved_properties(request):
    username = request.session.get("Username")
    if not username:
        return redirect("signin_signup")
    user = get_object_or_404(UserRegistrationDb, Username=username)
    today = date.today()
    bookings = BookingDb.objects.filter(user__Username=username, payment_status="Paid").order_by("-id")
    enquiries_count = EnquiryDb.objects.filter(user__Username=username).order_by("-id").count()
    upcoming_booking = BookingDb.objects.filter(user__Username=username, payment_status="Paid",
                                                checkout__gte=today).order_by("checkin")
    saved_list = SavedPropertyDb.objects.filter(
        user=user
    ).select_related("property")
    return render(request, "saved_properties.html", {
        "saved_list": saved_list, "total_bookings": bookings.count(),
            "upcoming_bookings": upcoming_booking,
            "total_upcoming": upcoming_booking.count(),
            "enquiries_count": enquiries_count,
    })


def send_enquiry(request, pk):
    if request.method == "POST":
        property_obj = get_object_or_404(PropertyDb, id=pk)
        username = request.session.get("Username")
        user = None
        if username:
            user = UserRegistrationDb.objects.filter(Username=username).first()
        EnquiryDb.objects.create(
            property=property_obj,
            user=user,
            name=request.POST.get("name"),
            email=request.POST.get("email"),
            phone=request.POST.get("phone"),
            message=request.POST.get("message"),
            is_read_by_owner=False,
        )
        messages.success(request, "Enquiry sent successfully!")
        return redirect("single_property", pk=pk)
    return redirect("home")

def owner_enquiries(request):
    username = request.session.get("Username")
    if not username:
        return redirect("signin_signup")
    owner = get_object_or_404(UserRegistrationDb, Username=username)
    enquiries = EnquiryDb.objects.filter(property__owner=owner).order_by("-id")
    return render(request, "owner_enquiries.html", {
        "enquiries": enquiries
    })

def respond_enquiry(request, pk):
    if request.method == "POST":
        enquiry = get_object_or_404(EnquiryDb, id=pk)
        enquiry.owner_response = request.POST.get("response")
        enquiry.status = "Replied"
        enquiry.is_read_by_customer = False
        enquiry.save()
        messages.success(request, "Response sent successfully!")
    return redirect("owner_enquiries")


def customer_enquiries(request):
    username = request.session.get("Username")
    if not username:
        return redirect("signin_signup")
    user = get_object_or_404(UserRegistrationDb, Username=username)
    enquiries = EnquiryDb.objects.filter(user=user).order_by("-id")
    context = {
        "enquiries": enquiries
    }
    return render(request, "customer_enquiries.html", context)

def contact_page(request):
    return render(request, "contact_page.html")

def contact_save(request):
    if request.method == "POST":
        ContactMessage.objects.create(
            name=request.POST.get("name"),
            email=request.POST.get("email"),
            subject=request.POST.get("subject"),
            message=request.POST.get("message"),
        )
        messages.success(request, "Message sent successfully!")
        return redirect("contact_page")
    return render(request, "contact_page.html")

def property_status_available(request, pk):
    property_obj = get_object_or_404(PropertyDb, id=pk)
    username = request.session.get("Username")
    if not username:
        return redirect("signin_signup")
    property_obj.is_available = not property_obj.is_available
    property_obj.save()
    return redirect("dashboard")

def about_page(request):
    return render(request, "about_page.html")