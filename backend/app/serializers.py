from rest_framework import serializers
from django.contrib.auth.models import User
from .models import MessConfirmation, Maintenance, MessAttendance,RoomAllocation,GatePass
from rest_framework import generics


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'email', 'password']
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def create(self, validated_data):
       return User.objects.create_user(**validated_data)
class MessConfirmationSerializer(serializers.ModelSerializer):
    class Meta:
        model = MessConfirmation
        fields = "__all__"




class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'role']


class MaintenanceSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.username", read_only=True)

    class Meta:
        model = Maintenance
        fields = ["id", "student", "student_name", "room_number", "problem", "status"]
        



class RoomAllocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomAllocation
        fields = ['id', 'student', 'roomNumber']


class MaintenanceCreateView(generics.CreateAPIView):
    serializer_class = MaintenanceSerializer
    queryset = Maintenance.objects.all()

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)

class GatePassSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.username", read_only=True)

    class Meta:
        model = GatePass
        fields = ["id", "student", "student_name", "reason", "date", "status"]     