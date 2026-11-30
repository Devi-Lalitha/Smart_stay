from rest_framework.decorators import api_view
from rest_framework.response import Response
from .serializers import UserSerializer,MaintenanceSerializer,RoomAllocationSerializer,StudentSerializer
from rest_framework import status
from django.contrib.auth import authenticate, get_user_model
from .models import MessConfirmation, Maintenance, MessAttendance,RoomAllocation
from .models import User
from datetime import date
from django.views.decorators.csrf import csrf_exempt
import json
from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from .models import GatePass
from .serializers import GatePassSerializer
from django.contrib.auth import authenticate, login as auth_login
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.contrib.auth import authenticate, login
from rest_framework.permissions import AllowAny
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.decorators import parser_classes
from rest_framework.authtoken.models import Token


User = get_user_model()

@api_view(["GET"])
@permission_classes([AllowAny])
def mess_status(request, username):
    confirmed = MessConfirmation.objects.filter(username=username).exists()
    return Response({"confirmed": confirmed})
@api_view(['DELETE'])
@permission_classes([AllowAny])
def delete_student(request, id):
    try:
        student = User.objects.get(id=id, role="student")
        student.delete()
        return Response({"message": "Deleted"}, status=200)
    except User.DoesNotExist:
        return Response({"error": "Not found"}, status=404)




# Student submits request


# Student submits maintenance request
@api_view(['POST'])
@permission_classes([AllowAny])
def add_maintenance(request):

    student_id = request.data.get("student")
    room = request.data.get("room_number")
    problem = request.data.get("problem")

    try:
        student = User.objects.get(id=student_id)
    except User.DoesNotExist:
        return Response({"error": "Student not found"}, status=404)

    maintenance = Maintenance.objects.create(
        student=student,
        room_number=room,
        problem=problem
    )

    serializer = MaintenanceSerializer(maintenance)
    return Response(serializer.data, status=201)


# Admin gets all maintenance requests
@api_view(['GET'])
@permission_classes([AllowAny])
def list_maintenance(request):

    requests = Maintenance.objects.all().order_by("-id")

    serializer = MaintenanceSerializer(requests, many=True)
    return Response(serializer.data)


# Admin marks request resolved

@api_view(['PATCH'])
@permission_classes([AllowAny])
def resolve_maintenance(request, pk):
    """
    Mark maintenance request as resolved.
    """
    try:
        issue = Maintenance.objects.get(pk=pk)
    except Maintenance.DoesNotExist:
        return Response({"error": "Not found"}, status=404)

    issue.status =  request.data.get("status", "Resolved")
    issue.save()
    serializer = MaintenanceSerializer(issue)
    return Response(serializer.data)


# Admin views requests

# views.py

@api_view(["POST"])
@permission_classes([AllowAny])
def confirm_mess(request):
    username = request.data.get("username")
    
    if not username:
        return Response({"error": "Username required"}, status=400)
    
    # ✅ Correct filter using 'username'
    if MessConfirmation.objects.filter(username=username).exists():
        return Response({"already_confirmed": True})

    # ✅ Create a confirmation
    MessConfirmation.objects.create(username=username)
    
    return Response({"already_confirmed": False})






@api_view(['POST'])
@permission_classes([AllowAny])
def register_user(request):

    username = request.data.get("username")
    password = request.data.get("password")
    email = request.data.get("email")
    role = request.data.get("role", "student")  # 🔥 default student

    if User.objects.filter(username=username).exists():
        return Response({"error": "Username already exists"}, status=400)

    user = User.objects.create_user(
        username=username,
        password=password,
        email=email,
    )

    user.role = role
    user.save()

    return Response({"message": "User created successfully"})

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def login_user(request):
    print("DATA RECEIVED:", request.data)
    username = request.data.get('username')
    password = request.data.get('password')
   

    user = authenticate(request, username=username, password=password)

    if user is None:
        return Response({"error": "Invalid credentials"}, status=400)

    
    # if user.is_staff:
    #     role = "admin"
    # else:
    #     role = "student"

    return Response({
        "id": user.id,
        "username": user.username,
        "role": user.role
    })

@api_view(['GET'])
def students_list(request):
    students = User.objects.filter(
        role='student',
        is_superuser=False   # 🔥 This removes superusers
    ).values('id', 'username')

    return Response(list(students))




@api_view(['GET'])
def student_room(request, username):
    try:
        user = User.objects.get(username=username)

        allocation = RoomAllocation.objects.filter(student=user).first()

        if allocation:
            return Response({
                "room_number": allocation.roomNumber
            })

        return Response({"room_number": None})

    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=404)
@api_view(['GET'])
@permission_classes([AllowAny])   # ⭐ THIS FIXES THE 401 ERROR
def mess_report(request):

    total_students =User.objects.filter(role="student").count()
    confirmed_students = MessConfirmation.objects.count()

    data = {
        "total_students": total_students,
        "confirmed_students": confirmed_students
    }

    return Response(data)


@api_view(['GET'])
def get_allocations(request):
    allocations  = RoomAllocation.objects.all()
    serializer = RoomAllocationSerializer(allocations , many=True)
    return Response(serializer.data)
@api_view(["POST"])
@permission_classes([AllowAny])
def create_gatepass(request):
    serializer = GatePassSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=201)

    return Response(serializer.errors, status=400)
@api_view(["GET"])
@permission_classes([AllowAny])
def get_gatepasses(request):
    passes = GatePass.objects.all().order_by("-id")
    serializer = GatePassSerializer(passes, many=True)
    return Response(serializer.data)

@api_view(["PATCH"])
@permission_classes([AllowAny])
def update_gatepass_status(request, pk):
    gatepass = GatePass.objects.get(id=pk)
    gatepass.status = request.data.get("status")
    gatepass.save()
    return Response({"message": "Updated"})
@api_view(['GET'])
@permission_classes([AllowAny])   # 🔥 VERY IMPORTANT
def get_students(request):

    students = User.objects.filter(
        role="student",
        is_superuser=False,
        is_staff=False
    )

    data = [
        {
            "id": user.id,
            "username": user.username,
            "role": user.role
        }
        for user in students
    ]

    return Response(data)
@api_view(['POST'])
@permission_classes([AllowAny])
def allocate_room(request):
    student_id = request.data.get('studentId')
    room_number = request.data.get('roomNumber')

    allocation = RoomAllocation.objects.create(
        student_id=student_id,
        room_number=room_number
    )

    return Response({"message": "Room allocated successfully"})


# ✅ Get Room Allocation for a Student
@api_view(['GET'])
@permission_classes([AllowAny])
def get_room_allocation(request, username):
    try:
        allocation = RoomAllocation.objects.get(student__username=username)
        room_number = allocation.roomNumber
    except RoomAllocation.DoesNotExist:
        room_number = None

    return Response({"roomNumber": room_number})


# ✅ Delete Allocation
@api_view(['DELETE'])
def delete_allocation(request, allocation_id):
    try:
        allocation = RoomAllocation.objects.get(id=allocation_id)
        allocation.delete()
        return Response({"success": "Allocation deleted"})
    except RoomAllocation.DoesNotExist:
        return Response({"error": "Allocation not found"}, status=404)



@api_view(['GET'])
@permission_classes([AllowAny])
def allocations_list(request):
    allocations = RoomAllocation.objects.select_related('student').all()

    data = [
        {
            "id": a.id,
            "studentId": a.student.id,
            "studentName": a.student.username,  # 🔥 add this
           "roomNumber": a.room_number,  
        }
         for a in RoomAllocation.objects.all()
    ]

    return Response(data)