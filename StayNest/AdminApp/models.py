from django.db import models

# Create your models here.
class CategoryDb(models.Model):
    Category = models.CharField(max_length=100, null=True, blank=True)
    Description = models.TextField(null=True, blank=True)
    Category_image = models.ImageField(upload_to="category_image", null=True, blank=True)