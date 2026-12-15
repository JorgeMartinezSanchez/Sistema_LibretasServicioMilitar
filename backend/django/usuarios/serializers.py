from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from personas.models import Militar, Persona, Rango
from .models import Rol, Usuario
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


class SesionSerializer(UsuarioSerializer):
    rango = serializers.SerializerMethodField()

    class Meta(UsuarioSerializer.Meta):
        fields = UsuarioSerializer.Meta.fields + ["rango"]

    def get_rango(self, obj):
        militar = getattr(obj, "militar", None)
        if militar is None:
            return ""
        return militar.rango.nombre


class CrearUsuarioSerializer(UsuarioSerializer):
    password = serializers.CharField(write_only=True, required=False, allow_blank=True, style={"input_type": "password"})
    militar = serializers.PrimaryKeyRelatedField(queryset=Militar.objects.all(), required=False)
    username = serializers.CharField(required=False, allow_blank=True, max_length=150)
    first_name = serializers.CharField(required=False, allow_blank=True)
    last_name = serializers.CharField(required=False, allow_blank=True)

    class Meta(UsuarioSerializer.Meta):
        fields = UsuarioSerializer.Meta.fields + ["password", "militar"]
        extra_kwargs = {
            "first_name": {"required": False, "allow_blank": True},
            "last_name": {"required": False, "allow_blank": True},
        }

    def validate_militar(self, militar):
        if Usuario.objects.filter(militar=militar).exists():
            raise serializers.ValidationError("Este militar ya tiene un usuario asociado.")
        return militar

    def validate_email(self, value):
        value = value.lower()
        if Usuario.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Ya existe un usuario con ese correo.")
        return value

    def validate(self, attrs):
        if attrs.get("role") == Rol.ADMIN and Usuario.objects.filter(role=Rol.ADMIN).exists():
            raise serializers.ValidationError({"role": "Ya existe un administrador."})
        password = attrs.get("password")
        if password:
            validate_password(password, Usuario(**{k: v for k, v in attrs.items() if k != "password"}))
        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password", None) or None
        militar = validated_data.get("militar")
        if militar:
            persona = militar.persona
            validated_data["first_name"] = " ".join(filter(None, [persona.primer_nombre, persona.segundo_nombre]))
            validated_data["last_name"] = " ".join(filter(None, [persona.apellido_paterno, persona.apellido_materno]))
        username = validated_data.get("username") or validated_data["email"].split("@", 1)[0]
        base = username[:140]
        suffix = 1
        while Usuario.objects.filter(username=username).exists():
            username = f"{base}{suffix}"
            suffix += 1
        validated_data["username"] = username
        # Sin contraseña inicial la cuenta solo podrá entrar con GitHub/Google.
        return Usuario.objects.create_user(password=password, **validated_data)


class RangoOpcionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rango
        fields = ["id", "nombre"]


class MilitarOpcionSerializer(serializers.ModelSerializer):
    persona = serializers.SerializerMethodField()
    rango = serializers.CharField(source="rango.nombre")
    nombre_completo = serializers.SerializerMethodField()

    class Meta:
        model = Militar
        fields = ["id", "rango", "persona", "nombre_completo"]

    def get_persona(self, obj):
        persona = obj.persona
        return {
            "primer_nombre": persona.primer_nombre,
            "segundo_nombre": persona.segundo_nombre,
            "apellido_paterno": persona.apellido_paterno,
            "apellido_materno": persona.apellido_materno,
        }

    def get_nombre_completo(self, obj):
        persona = obj.persona
        return " ".join(filter(None, [
            persona.primer_nombre,
            persona.segundo_nombre,
            persona.apellido_paterno,
            persona.apellido_materno,
        ]))


class CrearMilitarSerializer(serializers.Serializer):
    primer_nombre = serializers.CharField(max_length=50)
    segundo_nombre = serializers.CharField(max_length=50, required=False, allow_blank=True, default="")
    apellido_paterno = serializers.CharField(max_length=50)
    apellido_materno = serializers.CharField(max_length=50)
    rango_id = serializers.PrimaryKeyRelatedField(source="rango", queryset=Rango.objects.all())

    def create(self, validated_data):
        militar = Militar.objects.create(rango=validated_data.pop("rango"))
        Persona.objects.create(militar=militar, **validated_data)
        return militar


class EditarUsuarioSerializer(UsuarioSerializer):
    class Meta(UsuarioSerializer.Meta):
        read_only_fields = UsuarioSerializer.Meta.read_only_fields + ["username", "email"]

    def validate(self, attrs):
        if attrs.get("role") == Rol.ADMIN and self.instance.role != Rol.ADMIN:
            raise serializers.ValidationError({"role": "Ya existe un administrador; no puedes asignar ese rol a otra cuenta."})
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
