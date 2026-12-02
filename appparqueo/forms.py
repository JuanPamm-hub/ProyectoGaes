from django import forms
from .models import Cliente

from django.core.validators import RegexValidator

# Acepta letras, incluidas las vocales con tilde, la ü y la ñ.
solo_letras = RegexValidator(
    regex=r"\A[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+\Z",
    message="Usa solo letras, sin números, espacios ni símbolos.",
)


solo_digitos = RegexValidator(
    regex=r"\A[0-9]+\Z",
    message="Usa solo digitos del 0  al 9.",
)

class LoginClienteForm(forms.Form):
    correo = forms.CharField(
        max_length=50,
        label="Correo electrónico",
        widget=forms.TextInput(
            attrs={
                "id": "correo",
                "class": "form-input",
                "placeholder": "tu-correo@ejemplo.com",
            }
        ),
    )
    contrasena = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput(
            attrs={
                "id": "contrasena",
                "class": "form-input",
                "placeholder": "Ingresa tu contraseña",
            }
        ),
    )
    recordar = forms.BooleanField(required=False)


class RegistroClienteForm(forms.Form):
    nombre = forms.CharField(
        label="Nombre",
        min_length=3,
        max_length=20,
        validators=[solo_letras],  # Django valida el dato al enviar el formulario.
        widget=forms.TextInput(attrs={
            "id": "nombre",
            "placeholder": "Tu nombre",
            "autocomplete": "given-name",
            # Filtra los caracteres inválidos al escribir o pegar.
            "oninput": "this.value = this.value.replace(/[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ]/g, '')",
        }),
    )

    apellido = forms.CharField(
        label="Apellido",
        min_length=3,
        max_length=20,
        validators=[solo_letras],
        widget=forms.TextInput(attrs={
            "id": "apellido",
            "placeholder": "Tu apellido",
            "autocomplete": "family-name",
            "oninput": "this.value = this.value.replace(/[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ]/g, '')",
        }),
    )
    documento = forms.CharField(
        label="Documento de identidad",
        max_length=20,
        validators=[solo_digitos],
        widget=forms.TextInput(
            attrs={
                "inputmode": "numeric",
                "id": "documento",
                "placeholder": "Número de documento",
                "required": True,
                
            }
        ),
    )
    correo = forms.EmailField(
        label="Correo electrónico",
        max_length=50,
        widget=forms.EmailInput(
            attrs={
                "id": "correo",
                "placeholder": "correo@ejemplo.com",
                "required": True,
            }
        ),
    )
    telefono = forms.CharField(
        label="Teléfono / Celular",
        max_length=20,
        validators=[solo_digitos],
        required=False,
        widget=forms.TextInput(
            attrs={
                "id": "telefono",
                "placeholder": "300 000 0000",
            }
        ),
    )
    password = forms.CharField(
        label="Contraseña",
        min_length=8,
        max_length=20,
        strip=False,
        error_messages={"min_length":"La contraseña debe tener almenos 8 caracteres",
                         "max_length": "La contraseña no puede superar los 20 caracteres."},
        widget=forms.PasswordInput(
            attrs={
                "id": "password",
                "placeholder": "Crea una contraseña",
                "required": True,
            }
        ),
    )
    password_confirm = forms.CharField(
        label="Confirmar contraseña",
        widget=forms.PasswordInput(
            attrs={
                "id": "password_confirm",
                "placeholder": "Repite la contraseña",
                "required": True,
            }
        ),
    )

    def clean_documento(self):
        documento = self.cleaned_data["documento"].strip()
        if Cliente.objects.filter(documento=documento).exists():
            raise forms.ValidationError("Ya existe un cliente registrado con este documento.")
        return documento

    def clean_correo(self):
        correo = self.cleaned_data["correo"].strip().lower()
        if Cliente.objects.filter(correo__iexact=correo).exists():
            raise forms.ValidationError("Ya existe una cuenta registrada con este correo electrónico.")
        return correo

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")

        if password and password_confirm and password != password_confirm:
            self.add_error("password_confirm", "Las contraseñas no coinciden.")

        return cleaned_data

class PerfilClienteForm(forms.Form):

    nombre = forms.CharField(
        label="Nombre",
        min_length=3,
        max_length=20,
        validators=[solo_letras],
    )

    apellido = forms.CharField(
        label="Apellido",
        min_length=3,
        max_length=20,
        validators=[solo_letras],
    )

    telefono = forms.CharField(
        label="Teléfono",
        max_length=20,
        validators=[solo_digitos],
        required=False,
    )

    correo = forms.EmailField(
        label="Correo electrónico",
        max_length=50,
    )

    nueva_contrasena = forms.CharField(
        label="Nueva contraseña",
        min_length=8,
        max_length=20,
        required=False,
        strip=False,
        widget=forms.PasswordInput(),
        error_messages={
            "min_length": "La contraseña debe tener mínimo 8 caracteres.",
            "max_length": "La contraseña no puede superar los 20 caracteres.",
        },
    )

    def __init__(self, *args, cliente=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.cliente = cliente

    def clean_correo(self):
        correo = self.cleaned_data["correo"].strip().lower()

        if Cliente.objects.filter(
            correo__iexact=correo
        ).exclude(id=self.cliente.id).exists():

            raise forms.ValidationError(
                "Este correo ya está registrado en otra cuenta."
            )

        return correo