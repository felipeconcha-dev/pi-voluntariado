from django import forms

from voluntarios.models import Habilidad
from usuarios.models import Usuario

class RegistroVoluntarioForm(forms.Form):
    """
    Formulario de registro de voluntarios.

    Permite captar la información básica
    necesaria para crear:
    - Usuario
    - Voluntario
    - Habilidades declaradas
    """

    nombre_completo = forms.CharField(
        max_length=150,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Ingrese nombre completo"
            }
        )
    )

    rut = forms.CharField(
        max_length=12,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "12.345.678-9"
            }
        )
    )

    fecha_nacimiento = forms.DateField(
        widget=forms.DateInput(
            attrs={
                "class": "form-control",
                "type": "date"
            }
        )
    )

    correo = forms.EmailField(
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
                "placeholder": "correo@ejemplo.cl"
            }
        )
    )

    telefono = forms.CharField(
        max_length=20,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "+56 9 1234 5678"
            }
        )
    )

    zona_geografica = forms.ChoiceField(
        choices=[
            ('Quilicura', 'Quilicura'),
            ('Santiago Centro', 'Santiago Centro'),
            ('Maipú', 'Maipú'),
            ('Pudahuel', 'Pudahuel'),
        ],
        widget=forms.Select(
            attrs={
                "class": "form-select"
            }
        )
    )

    disponibilidad = forms.ChoiceField(
        choices=[
            ('Mañana', 'Mañana'),
            ('Tarde', 'Tarde'),
            ('Noche', 'Noche'),
            ('Fines de semana', 'Fines de semana'),
        ],
        widget=forms.Select(
            attrs={
                "class": "form-select"
            }
        )
    )

    habilidades = forms.ModelMultipleChoiceField(
        queryset=Habilidad.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple()
    )

    acepta_condiciones = forms.BooleanField(
        widget=forms.CheckboxInput(
            attrs={
                "class": "form-check-input"
            }
        )
    )

    def clean_rut(self):
        """
        Verifica que no exista otro usuario
        registrado con el mismo RUT.
        """

        rut = self.cleaned_data["rut"]

        if Usuario.objects.filter(
            rut=rut
        ).exists():

            raise forms.ValidationError(
                "Ya existe un usuario registrado con este RUT."
            )

        return rut


    def clean_correo(self):
        """
        Verifica que el correo electrónico
        no haya sido registrado previamente.
        """

        correo = self.cleaned_data["correo"]

        if Usuario.objects.filter(
            email=correo
        ).exists():

            raise forms.ValidationError(
                "Ya existe un usuario registrado con este correo."
            )

        return correo