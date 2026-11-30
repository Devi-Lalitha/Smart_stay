from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from .views import (
     confirm_mess, mess_report,
     add_maintenance, resolve_maintenance,
     mess_status, student_room,get_gatepasses,create_gatepass,update_gatepass_status,get_students
)
from . import views

urlpatterns = [
    path('register/', views.register_user),
    path('login/', views.login_user),
    path('students/', get_students),
    path('students/<int:id>/', views.delete_student),
    path("allocations/", views.allocations_list),
    path('allocate-room/', views.allocate_room),
    path('room-allocation/<str:username>/', views.get_room_allocation),
    path('delete-allocation/<int:allocation_id>/', views.delete_allocation),
    path("confirm-mess/", confirm_mess),
    path("mess-status/<str:username>/", mess_status),
    path('mess-report/', views.mess_report, name='mess_report'),
    path('maintenance/add/', views.add_maintenance),
    path('maintenance/', views.list_maintenance),
    path('maintenance/update/<int:pk>/', resolve_maintenance),
    path("student-room/<str:username>/", student_room),
    path("gatepass/add/", views.create_gatepass),
    path("gatepass/", views.get_gatepasses),
    path("gatepass/update/<int:pk>/", views.update_gatepass_status),
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
