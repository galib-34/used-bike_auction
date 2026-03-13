from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from .models import Bike
from .serializers import BikeSerializer


@login_required
def add_bike_view(request):
    error = None

    if request.method == "POST":
        title = request.POST.get("title")
        description = request.POST.get("description")
        price = request.POST.get("price")

        if not title:
            error = "Bike title is required."
        elif not price:
            error = "Price is required."
        else:
            Bike.objects.create(
                owner=request.user,
                title=title,
                description=description,
                price=price
            )
            return redirect("dashboard")

    return render(
        request,
        "add_bike.html",
        {"error": error}
    )

@login_required
def remove_bike_view(request, bike_id):
    bike = get_object_or_404(Bike, id=bike_id, owner=request.user)

    if bike.is_deleted:
        return redirect("dashboard")

    bike.is_deleted = True
    bike.is_available = False
    bike.save()

    return redirect("dashboard")



def login_view(request):
    error = None

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("home")
        else:
            error = "Invalid username or password."

    return render(request, "login.html", {"error": error})

def register_view(request):
    error = None

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        confirm = request.POST.get("confirm")

        if password != confirm:
            error = "Passwords do not match."
        elif User.objects.filter(username=username).exists():
            error = "Username already exists."
        else:
            user = User.objects.create_user(
                username=username,
                password=password
            )
            login(request, user)
            return redirect("home")

    return render(request, "register.html", {"error": error})

def logout_view(request):
    logout(request)
    return redirect("home")

class ProtectedTestView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "message": "Authentication successful",
            "user": request.user.username
        })

class BikeListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        bikes = Bike.objects.all()
        serializer = BikeSerializer(bikes, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = BikeSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(owner=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BikeDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        bike = get_object_or_404(Bike, pk=pk)
        serializer = BikeSerializer(bike)
        return Response(serializer.data)

    def put(self, request, pk):
        bike = get_object_or_404(Bike, pk=pk)

        if bike.owner != request.user:
            return Response(
                {"detail": "You do not have permission to edit this bike."},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = BikeSerializer(bike, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        bike = get_object_or_404(Bike, pk=pk)

        if bike.owner != request.user:
            return Response(
                {"detail": "You do not have permission to delete this bike."},
                status=status.HTTP_403_FORBIDDEN
            )

        bike.delete()
        return Response(
            {"detail": "Bike deleted successfully."},
            status=status.HTTP_204_NO_CONTENT
        )
