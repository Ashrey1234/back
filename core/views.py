from rest_framework import viewsets, generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser
from rest_framework.decorators import action
from django.contrib.auth import authenticate
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import os, random

from .models import User, Payment, FeeStructure, Application, Document, Certificate, PDFTemplate
from .serializers import (
    UserSerializer, UserReadSerializer, PaymentSerializer,
    FeeStructureSerializer, ApplicationSerializer,
    DocumentSerializer, CertificateSerializer, PDFTemplateSerializer
)

# ----------------------
# Login & Register Views
# ----------------------
class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")
        if not username or not password:
            return Response({"error": "Username and password are required."},
                            status=status.HTTP_400_BAD_REQUEST)

        user = authenticate(username=username, password=password)
        if user:
            redirect_to = {
                "admin": "/admin-dashboard",
                "officer": "/officer-dashboard"
            }.get(user.role, "/dashboard")

            return Response({
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user.role,
                "category": user.category,
                "redirect_to": redirect_to
            })
        return Response({"error": "Invalid username or password"},
                        status=status.HTTP_400_BAD_REQUEST)


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer


# ----------------------
# User Management
# ----------------------
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserReadSerializer
    permission_classes = [IsAuthenticated]


# ----------------------
# Fee Structure
# ----------------------
class FeeStructureViewSet(viewsets.ModelViewSet):
    queryset = FeeStructure.objects.all()
    serializer_class = FeeStructureSerializer
    permission_classes = [IsAuthenticated]


# ----------------------
# Payment Management
# ----------------------
class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Payment.objects.filter(user=self.request.user).order_by("-generated_at")

    def perform_create(self, serializer):
        user = self.request.user
        try:
            fee = FeeStructure.objects.get(role_type=user.role, category=user.category)
        except FeeStructure.DoesNotExist:
            raise serializers.ValidationError("Fee structure not defined for this user")

        payment = serializer.save(user=user, amount=fee.amount)
        payment.generate_control_number()


# ----------------------
# Application Management
# ----------------------
class ApplicationViewSet(viewsets.ModelViewSet):
    queryset = Application.objects.all()
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated]


# ----------------------
# Document Management
# ----------------------


# class DocumentViewSet(viewsets.ModelViewSet):
#     queryset = Document.objects.all()
#     serializer_class = DocumentSerializer
#     permission_classes = [IsAuthenticated]


class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all()   # 👈 hii ndio inakosekana
    serializer_class = DocumentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Document.objects.filter(application__user=self.request.user)




# ----------------------
# Certificate Management
# ----------------------
class CertificateViewSet(viewsets.ModelViewSet):
    queryset = Certificate.objects.all()
    serializer_class = CertificateSerializer
    permission_classes = [IsAuthenticated]


# ----------------------
# Admin User Management
# ----------------------
class AdminUserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserReadSerializer
    permission_classes = [IsAdminUser]

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        user = self.get_object()
        user.is_active = True
        user.save()
        return Response({"detail": "User activated."})

    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        user = self.get_object()
        user.is_active = False
        user.save()
        return Response({"detail": "User deactivated."})


# ----------------------
# Admin Statistics
# ----------------------
class AdminStatsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        return Response({
            "user_count": User.objects.count(),
            "payment_count": Payment.objects.count(),
            "application_count": Application.objects.count()
        })


# ----------------------
# Application Summary
# ----------------------
class ApplicationSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response({
            "pending": Application.objects.filter(user=user, status="pending").count(),
            "approved": Application.objects.filter(user=user, status="approved").count(),
            "rejected": Application.objects.filter(user=user, status="rejected").count()
        })


# ----------------------
# PDF Template List (Public)
# ----------------------
class PDFTemplateListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        pdf_dir = os.path.join(settings.MEDIA_ROOT, 'pdfs')
        pdf_files = []
        if not os.path.exists(pdf_dir):
            os.makedirs(pdf_dir)
        for fname in os.listdir(pdf_dir):
            if fname.lower().endswith('.pdf'):
                media_url = settings.MEDIA_URL.rstrip('/')
                pdf_path = f"{media_url}/pdfs/{fname}"
                pdf_path = pdf_path.replace('//', '/').replace(':/', '://')
                full_url = request.build_absolute_uri(pdf_path)
                pdf_files.append({
                    "name": fname,
                    "view_url": full_url,
                    "download_url": full_url
                })
        return Response(pdf_files)


# ----------------------
# Control Number Generation
# ----------------------
# @method_decorator(csrf_exempt, name='dispatch')
# class GenerateControlNumberView(APIView):
#     permission_classes = [AllowAny]

#     def get(self, request):
#         payments = Payment.objects.all().order_by("-generated_at")
#         data = [
#             {
#                 "controlNumber": p.control_number,
#                 "role": p.role,
#                 "nationality": p.nationality,
#                 "amount": p.amount,
#                 "date": str(p.generated_at.date()),
#             } for p in payments
#         ]
#         return Response(data, status=200)

#     def post(self, request):
#         role = request.data.get("role")
#         nationality = request.data.get("nationality")
#         year = request.data.get("year")

#         if not role or not nationality:
#             return Response({"error": "role and nationality are required"}, status=400)

#         if nationality not in ["local", "foreign"]:
#             return Response({"error": "Invalid nationality"}, status=400)

#         valid_roles = ["student", "institute", "university"]
#         if role not in valid_roles:
#             return Response({"error": "Invalid role"}, status=400)

#         # Determine amount
#         if nationality == "local":
#             amount = {"student": 100000, "institute": 200000, "university": 300000}[role]
#         else:
#             amount = {"student": 10000000, "institute": 20000000, "university": 30000000}[role]

#         # Generate unique control number
#         control_number = ""
#         for _ in range(10):
#             cn = "20007" + ''.join([str(random.randint(0, 9)) for _ in range(7)])
#             if not Payment.objects.filter(control_number=cn).exists():
#                 control_number = cn
#                 break
#         if not control_number:
#             return Response({"error": "Failed to generate unique control number"}, status=500)

#         payment = Payment.objects.create(
#             user=None,
#             role=role,
#             nationality=nationality,
#             control_number=control_number,
#             amount=amount
#         )

#         return Response({
#             "controlNumber": payment.control_number,
#             "amount": payment.amount,
#             "role": payment.role,
#             "nationality": payment.nationality,
#             "year": year,
#             "date": str(payment.generated_at.date()),
#         }, status=201)





from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from .models import Payment
import random

class GenerateControlNumberView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        role = request.data.get("role")
        nationality = request.data.get("nationality")
        year = request.data.get("year")

        # Basic validation
        if not role or not nationality:
            return Response({"error": "role and nationality are required"}, status=400)

        if nationality not in ["local", "foreign"]:
            return Response({"error": "Invalid nationality"}, status=400)

        if role not in ["student", "institute", "university"]:
            return Response({"error": "Invalid role"}, status=400)

        # Fee mapping
        fee_map = {
            "local": {"student": 100000, "institute": 200000, "university": 300000},
            "foreign": {"student": 10000000, "institute": 20000000, "university": 30000000},
        }
        amount = fee_map[nationality][role]

        # Generate unique control number BEFORE creating Payment
        for _ in range(10):
            control_number = "20007" + ''.join([str(random.randint(0, 9)) for _ in range(7)])
            if not Payment.objects.filter(control_number=control_number).exists():
                break
        else:
            return Response({"error": "Failed to generate unique control number"}, status=500)

        # payment = Payment.objects.create(
        #     user=None,
        #     role=role,
        #     nationality=nationality,
        #     amount=amount,
        #     control_number=control_number,  # <-- Hapa sasa
        # )


        payment = Payment.objects.create(
    user=request.user if request.user.is_authenticated else None,
    role=role,
    nationality=nationality,
    amount=amount,
    control_number=control_number,
)

        return Response({
            "control_number": payment.control_number,
            "amount": payment.amount,
            "role": payment.role,
            "nationality": payment.nationality,
            "year": year,
            "date": str(payment.generated_at.date()),
        }, status=201)

    def get(self, request):
        """
        Return all control numbers generated by the logged-in user,
        with payment status and details for each.
        """
        if not request.user.is_authenticated:
            return Response({"error": "Authentication required to view your control numbers."}, status=401)

        payments = Payment.objects.filter(user=request.user).order_by("-generated_at")
        data = []
        for p in payments:
            data.append({
                "control_number": p.control_number,
                "amount": p.amount,
                "role": p.role,
                "nationality": p.nationality,
                "status": p.status,  # e.g. "paid" or "pending"
                "generated_at": p.generated_at,
                "paid_at": p.paid_at if hasattr(p, "paid_at") else None,
            })
        return Response(data, status=200)


# core/views.py
# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework import status
# from .models import Payment

# class GenerateControlNumberView(APIView):
#     permission_classes = [AllowAny]  # Allow public access (no authentication required)

#     def post(self, request):
#         role = request.data.get("role")
#         nationality = request.data.get("nationality")
#         year = request.data.get("year")

#         # Basic validation
#         if not role or not nationality:
#             return Response({"error": "role and nationality are required"}, status=400)

#         if nationality not in ["local", "foreign"]:
#             return Response({"error": "Invalid nationality"}, status=400)

#         if role not in ["student", "institute", "university"]:
#             return Response({"error": "Invalid role"}, status=400)

#         # Fee mapping
#         fee_map = {
#             "local": {"student": 100000, "institute": 200000, "university": 300000},
#             "foreign": {"student": 10000000, "institute": 20000000, "university": 30000000},
#         }
#         amount = fee_map[nationality][role]

#         # Create Payment and generate control number
#         try:
#             payment = Payment.objects.create(
#                 user=None,
#                 role=role,
#                 nationality=nationality,
#                 amount=amount,
#             )
#             control_number = payment.generate_control_number()
#         except Exception as e:
#             return Response({"error": str(e)}, status=500)

#         return Response({
#             "controlNumber": control_number,
#             "amount": payment.amount,
#             "role": payment.role,
#             "nationality": payment.nationality,
#             "year": year,
#             "date": str(payment.generated_at.date()),
#         }, status=201)





#         return Response({
#     "control_number": control_number,   # <-- use underscore
#     "amount": payment.amount,
#     "role": payment.role,
#     "nationality": payment.nationality,
#     "year": year,
#     "date": str(payment.generated_at.date()),
# }, status=201)



from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

# ----------------------
# Logout View
# ----------------------
class LogoutView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        request.session.flush()
        return Response({"detail": "Logout successful."}, status=200)




# ...existing code...

from rest_framework.permissions import IsAuthenticated

class MyControlNumbersView(APIView):
    permission_classes = [IsAuthenticated]

   # ...existing code...
def my_control_numbers(request):
    user = request.user
    payments = Payment.objects.filter(user=user).order_by('-generated_at')
    data = [
        {
            "control_number": p.control_number,
            "amount": p.amount,
            "role": p.role,
            "nationality": p.nationality,
            "status": p.status,
            "generated_at": p.generated_at,
            "paid_at": p.paid_at,
            "date": p.date,
        }
        for p in payments
    ]
    return JsonResponse(data, safe=False)