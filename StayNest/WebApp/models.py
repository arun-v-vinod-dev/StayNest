from django.db import models
from AdminApp.models import CategoryDb

# Create your models here.
class UserRegistrationDb(models.Model):
    Username = models.CharField(max_length=100, null=True, blank=True)
    Password = models.CharField(max_length=100, null=True, blank=True)
    Confirm_Password = models.CharField(max_length=100, null=True, blank=True)
    Email = models.EmailField(max_length=100, null=True, blank=True)
    Role = models.CharField(max_length=100, null=True, blank=True)
    is_approved = models.BooleanField(default=False)


class PropertyDb(models.Model):
    owner = models.ForeignKey(UserRegistrationDb, on_delete=models.CASCADE)
    property_name = models.CharField(max_length=200)
    category = models.CharField(max_length=100)
    description = models.TextField()
    features = models.TextField(blank=True)
    mobile = models.IntegerField(null=True, blank=True)
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    price_per_month = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    amenities = models.CharField(max_length=500, blank=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # House Fields
    floors = models.IntegerField(null=True, blank=True)
    rooms = models.IntegerField(null=True, blank=True)
    guest = models.IntegerField(null=True, blank=True)
    kitchen = models.CharField(max_length=10, null=True, blank=True)
    garden = models.CharField(max_length=10, null=True, blank=True)

    # Apartment Fields
    floor_number = models.IntegerField(null=True, blank=True)
    room_number = models.IntegerField(null=True, blank=True)
    guest_number = models.IntegerField(null=True, blank=True)
    kitchen_apart = models.CharField(max_length=10, null=True, blank=True)
    lift = models.CharField(max_length=10, null=True, blank=True)

    # Warehouse Fields
    warehouse_type = models.CharField(max_length=100, null=True, blank=True)
    warehouse_area = models.IntegerField(null=True, blank=True)

    # Location
    location = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)

    def __str__(self):
        return self.property_name


class PropertyImageDb(models.Model):

    property = models.ForeignKey(
        PropertyDb,
        on_delete=models.CASCADE,
        related_name="images"
    )

    image = models.ImageField(upload_to="property_images/")

    def __str__(self):
        return f"Image for {self.property.property_name}"


class BookingDb(models.Model):
    property = models.ForeignKey(PropertyDb, on_delete=models.CASCADE)
    user = models.ForeignKey(UserRegistrationDb, on_delete=models.CASCADE)
    checkin = models.DateField()
    checkout = models.DateField()
    total_days = models.IntegerField(default=0)
    total_amount = models.FloatField(default=0)
    payment_status = models.CharField(
        max_length=20,
        choices=[("Pending", "Pending"), ("Paid", "Paid")],
        default="Pending"
    )
    razorpay_order_id = models.CharField(max_length=200, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

class SavedPropertyDb(models.Model):
    user = models.ForeignKey(UserRegistrationDb, on_delete=models.CASCADE)
    property = models.ForeignKey(PropertyDb, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        unique_together = ("user", "property")  # prevent duplicate save
    def __str__(self):
        return f"{self.user.Username} saved {self.property.property_name}"


class EnquiryDb(models.Model):
    property = models.ForeignKey(PropertyDb, on_delete=models.CASCADE)
    user = models.ForeignKey(UserRegistrationDb, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    message = models.TextField()
    owner_response = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, default="Pending")
    created_at = models.DateTimeField(auto_now_add=True)
    is_read_by_customer = models.BooleanField(default=False)
    is_read_by_owner = models.BooleanField(default=False)
    def _str_(self):
        return f"Enquiry for {self.property.property_name}"


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def _str_(self):
        return self.name
