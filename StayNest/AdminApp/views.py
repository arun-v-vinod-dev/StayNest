from django.shortcuts import render, redirect
# for file storing
from django.utils.datastructures import MultiValueDictKeyError
from django.core.files.storage import FileSystemStorage
# for admin user login
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from WebApp.models import UserRegistrationDb, ContactMessage, PropertyDb, BookingDb
from AdminApp.models import CategoryDb
from django.contrib.auth.decorators import login_required

# Create your views here.
@login_required(login_url='admin_login_page')
def admin_dashboard(request):
    owners = UserRegistrationDb.objects.filter(Role="owner").count()
    customer = UserRegistrationDb.objects.filter(Role="customer").count()
    category = CategoryDb.objects.count()
    enquiry = ContactMessage.objects.count()
    property_count = PropertyDb.objects.count()
    booking_count = BookingDb.objects.count()
    return render(request, "Dashboard.html", {'owners':owners, 'customer':customer, 'category':category,
                                              "enquiry":enquiry, "property_count":property_count, "booking_count":booking_count})

def admin_login_page(request):
    return render(request, "AdminLogin.html")

def admin_login(request):
    if request.method == 'POST':
        username = request.POST.get("username")
        password = request.POST.get("password")
        if User.objects.filter(username__contains=username).exists():
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                request.session['username']=username
                request.session['password']=password
                return redirect('admin_dashboard')
            else:
                return redirect('admin_login_page')
        else:
            return redirect('admin_login_page')

def admin_logout(request):
    del request.session['username']
    del request.session['password']
    return redirect('admin_login_page')

def display_owner(request):
    owners = UserRegistrationDb.objects.filter(Role="owner")
    return render(request, "display_owner.html", {'owners':owners})

def approve_owner(request, o_id):
    owner = UserRegistrationDb.objects.get(id=o_id)
    owner.is_approved = True
    owner.save()
    return redirect('display_owner')

def reject_owner(request, o_id):
    owner = UserRegistrationDb.objects.get(id=o_id)
    owner.is_approved = False
    owner.save()
    return redirect('display_owner')

def display_customer(request):
    customer = UserRegistrationDb.objects.filter(Role="customer")
    return render(request, "display_customer.html", {'customer':customer})

def delete_customer(request, c_id):
    customer = UserRegistrationDb.objects.filter(id=c_id)
    customer.delete()
    return redirect("display_customer")

def add_category(request):
    return render(request, "add_category.html")

def save_category(request):
    if request.method == "POST":
        name = request.POST.get("category")
        desc = request.POST.get("description")
        image = request.FILES["category_image"]

        obj = CategoryDb(
            Category=name, Description=desc, Category_image=image
        )
        obj.save()

    return redirect("add_category")

def display_category(request):
    category = CategoryDb.objects.all()
    return render(request, "display_category.html", {'category': category})

def edit_category(request, c_id):
    category = CategoryDb.objects.get(id=c_id)
    return render(request, "edit_category.html", {'category':category})

def update_category(request, c_id):
    if request.method == "POST":
        name = request.POST.get("category")
        desc = request.POST.get("description")

        try:
            img = request.FILES["category_image"]
            fs = FileSystemStorage()
            file = fs.save("category_image"+img.name, img)
        except MultiValueDictKeyError:
            file = CategoryDb.objects.get(id=c_id).Category_image

        CategoryDb.objects.filter(id=c_id).update(
            Category=name, Description=desc, Category_image=file
        )
    return redirect("display_category")

def delete_category(request, c_id):
    category = CategoryDb.objects.filter(id=c_id)
    category.delete()
    return redirect("display_category")

def admin_contact_messages(request):
    username = request.session.get("Username")
    messages_list = ContactMessage.objects.all().order_by("-created_at")
    context = {
        "messages": messages_list,
        "unread_count": messages_list.filter(is_read=False).count()
    }
    return render(request, "admin_contact_messages.html", context)

def mark_message_read(request, pk):
    message = ContactMessage.objects.get(id=pk)
    message.is_read = True
    message.save()
    return redirect("admin_messages")
