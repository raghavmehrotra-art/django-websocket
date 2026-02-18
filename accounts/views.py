"""Views for Tasks 1-4: Signup, OTP, Login, Update, Nearby Users."""

import math

from django.contrib.auth import authenticate
from django.core.mail import send_mail
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User
from .serializers import (
    LoginSerializer,
    OTPVerifySerializer,
    SignupSerializer,
    UserListSerializer,
    UserUpdateSerializer,
)


# ---- Task 1a: Sign Up (AJAX compatible) ----

class SignupView(APIView):
    """Register a new user and send OTP to their email."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = SignupSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = serializer.save()
        otp = user.generate_otp()

        # Send OTP email (prints to console in dev)
        send_mail(
            subject="Your OTP for Signup Verification",
            message=f"Your OTP is: {otp}",
            from_email="noreply@techquadra.com",
            recipient_list=[user.email],
        )

        return Response(
            {"message": "User registered. OTP sent to email.", "user_id": user.id},
            status=status.HTTP_201_CREATED,
        )


# ---- Task 1b: OTP Verification ----

class VerifyOTPView(APIView):
    """Verify the OTP sent to the user's email."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = OTPVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        otp = serializer.validated_data["otp"]

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response(
                {"error": "User not found."}, status=status.HTTP_404_NOT_FOUND
            )

        if user.is_verified:
            return Response({"message": "User is already verified."})

        if user.otp != otp:
            return Response(
                {"error": "Invalid OTP."}, status=status.HTTP_400_BAD_REQUEST
            )

        user.is_verified = True
        user.otp = None
        user.save(update_fields=["is_verified", "otp"])

        return Response({"message": "Email verified successfully."})


# ---- Task 1c: List all registered users ----

class UserListView(generics.ListAPIView):
    """List all registered users."""

    queryset = User.objects.all().order_by("-created_at")
    serializer_class = UserListSerializer
    permission_classes = [permissions.AllowAny]


# ---- Task 2: Login with JWT ----

class LoginView(APIView):
    """Authenticate user with email/password and return JWT tokens."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]

        user = authenticate(request, email=email, password=password)

        if user is None:
            return Response(
                {"error": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if not user.is_verified:
            return Response(
                {"error": "Email not verified. Please verify your OTP first."},
                status=status.HTTP_403_FORBIDDEN,
            )

        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "message": "Login successful.",
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserListSerializer(user).data,
            }
        )


# ---- Task 3: Update user details ----

class UserUpdateView(generics.UpdateAPIView):
    """Update authenticated user's details using a serializer."""

    serializer_class = UserUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


# ---- Task 4: Nearby users (0-5 km) ----

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two coordinates in kilometers."""
    R = 6371  # Earth's radius in km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


class NearbyUsersView(APIView):
    """Return all users within 0-5 km of the authenticated user's location."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        current_user = request.user
        max_distance = float(request.query_params.get("radius", 5))

        all_users = User.objects.exclude(id=current_user.id)
        nearby = []

        for user in all_users:
            dist = haversine_distance(
                current_user.latitude,
                current_user.longitude,
                user.latitude,
                user.longitude,
            )
            if dist <= max_distance:
                user_data = UserListSerializer(user).data
                user_data["distance_km"] = round(dist, 2)
                nearby.append(user_data)

        nearby.sort(key=lambda x: x["distance_km"])

        return Response(
            {
                "count": len(nearby),
                "radius_km": max_distance,
                "users": nearby,
            }
        )
