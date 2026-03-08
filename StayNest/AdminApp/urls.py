from django.urls import path, include
from AdminApp import views

urlpatterns = [
    path('webapp/', include('WebApp.urls')),
    path('admin_dashboard/', views.admin_dashboard, name="admin_dashboard"),
    path('admin_login_page/', views.admin_login_page, name="admin_login_page"),
    path('admin_login/', views.admin_login, name="admin_login"),
    path('admin_logout/', views.admin_logout, name="admin_logout"),
    path('display_owner/', views.display_owner, name="display_owner"),
    path('approve_owner/<int:o_id>/', views.approve_owner, name="approve_owner"),
    path('reject_owner/<int:o_id>/', views.reject_owner, name="reject_owner"),
    path('display_customer/', views.display_customer, name="display_customer"),
    path('delete_customer/<int:c_id>/', views.delete_customer, name="delete_customer"),
    path('add_category/', views.add_category, name="add_category"),
    path('save_category/', views.save_category, name="save_category"),
    path('display_category/', views.display_category, name="display_category"),
    path('edit_category/<int:c_id>/', views.edit_category, name="edit_category"),
    path('update_category/<int:c_id>/', views.update_category, name="update_category"),
    path('delete_category/<int:c_id>/', views.delete_category, name="delete_category"),
    path("admin_messages/", views.admin_contact_messages, name="admin_messages"),
    path("mark_read/<int:pk>/", views.mark_message_read, name="mark_message_read"),
]