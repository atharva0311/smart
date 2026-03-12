from django.urls import path
from . import views

urlpatterns = [
    path("live/", views.traffic_dashboard, name="live"),
    path("receive_frame/", views.receive_frame, name="receive_frame"),
    path("about/", views.about, name="about"),
    path("", views.home, name="dashboard"),

    path("accident_detect/", views.accident_detect, name="accident_detect"),
    path("manage_controllers/", views.manage_controllers, name="manage_controllers"),

    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("controller-dashboard/", views.controller_dashboard, name="controller_dashboard"),
    path('verify-accident/<int:accident_id>/', views.verify_accident, name='verify_accident'),

]
