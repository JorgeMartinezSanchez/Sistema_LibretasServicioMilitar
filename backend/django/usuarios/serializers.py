from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Usuario
from .reglas import validar_cambio_de_usuario


class UsuarioSerializer(serializers.ModelSerializer):
    """Forma del usuario que espera el frontend (docs/admin-panel.md)."""

    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = Usuario
        fields = [
            "id", "username", "first_name", "last_name", "full_name", "email",
            "role", "is_active", "date_joined", "last_login",
        ]
        read_only_fields = ["id", "date_joined", "last_login"]


class CrearUsuarioSerializer(UsuarioSerializer):
    password = serializers.CharField(write_only=True, required=False, allow_blank=True, style={"input_type": "password"})

    class Meta(UsuarioSerializer.Meta):
        fields = UsuarioSerializer.Meta.fields + ["password"]
        extra_kwargs = {
            "first_name": {"required": True, "allow_blank": False},
            "last_name": {"required": True, "allow_blank": False},
        }

    def validate_email(self, value):
        value = value.lower()
        if Usuario.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Ya existe un usuario con ese correo.")
        return value

    def validate(self, attrs):
        password = attrs.get("password")
        if password:
            validate_password(password, Usuario(**{k: v for k, v in attrs.items() if k != "password"}))
        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password", None) or None
        # Sin contraseña inicial la cuenta solo podrá entrar con GitHub/Google.
        return Usuario.objects.create_user(password=password, **validated_data)


class EditarUsuarioSerializer(UsuarioSerializer):
    class Meta(UsuarioSerializer.Meta):
        read_only_fields = UsuarioSerializer.Meta.read_only_fields + ["username", "email"]

    def validate(self, attrs):
        validar_cambio_de_usuario(self.context["request"].user, self.instance, attrs)
        return attrs


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(style={"input_type": "password"}, trim_whitespace=False)

    def validate(self, attrs):
        user = authenticate(self.context["request"], email=attrs["email"].lower(), password=attrs["password"])
        if user is None:
            # authenticate() devuelve None también para cuentas inactivas.
            raise serializers.ValidationError("Correo o contraseña incorrectos.", code="authorization")
        attrs["user"] = user
        return attrs
