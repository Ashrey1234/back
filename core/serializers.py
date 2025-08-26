from rest_framework import serializers
from .models import (
    User,
    FeeStructure,
    Payment,
    Application,
    Document,
    Certificate,
    PDFTemplate,
)

# ======================
# User Serializer
# ======================
class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'role', 'category']

    def create(self, validated_data):
        user = User(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            role=validated_data.get('role', 'student'),
            category=validated_data.get('category', 'local'),
        )
        user.set_password(validated_data['password'])
        user.save()
        return user


class UserReadSerializer(serializers.ModelSerializer):
    """Read-only user serializer (no password exposure)"""
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role', 'category']


# ======================
# Fee Structure
# ======================
class FeeStructureSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeeStructure
        fields = '__all__'


# ======================
# Payment
# ======================
class PaymentSerializer(serializers.ModelSerializer):
    user = UserReadSerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), source="user", write_only=True
    )

    class Meta:
        model = Payment
        fields = [
            'id',
            'control_number',
            'role',
            'nationality',
            'amount',
            'status',
            'generated_at',
            'user',
            'user_id',
        ]
        read_only_fields = ['control_number', 'generated_at', 'status', 'user']


# ======================
# Application
# ======================
class ApplicationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = '__all__'


# ======================
# Document
# ======================
# class DocumentSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Document
#         fields = '__all__'


class DocumentSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = ['id', 'application', 'file', 'file_url', 'uploaded_at']

    def get_file_url(self, obj):
        request = self.context.get('request')
        return request.build_absolute_uri(obj.file.url)



# ======================
# Certificate
# ======================
class CertificateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Certificate
        fields = '__all__'


# ======================
# PDF Template
# ======================
class PDFTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = PDFTemplate
        fields = ['id', 'name', 'file', 'badge']
