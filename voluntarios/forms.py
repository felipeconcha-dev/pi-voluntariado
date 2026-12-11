import re
from django import forms
from django.contrib.auth.password_validation import validate_password
from usuarios.models import Usuario
from voluntarios.models import Habilidad
from voluntariado.catalogos import REGIONES, COMUNAS, DIAS_SEMANA, HORARIOS


def validar_rut_chileno(rut_raw: str) -> str:
    """
    Exige formato sin puntos y con guion (ej: 20146025-5) y verifica el dígito verificador (módulo 11).
    """
    rut = rut_raw.strip().upper()
    if '.' in rut:
        raise forms.ValidationError('Ingresa el RUT sin puntos y con guion (ej: 20146025-5).')

    if not re.match(r'^\d{7,8}-[\dK]$', rut):
        raise forms.ValidationError('Formato inválido. Usa el formato 20146025-5.')

    cuerpo, dv = rut.split('-')
    suma = 0
    multiplo = 2
    for digito in reversed(cuerpo):
        suma += int(digito) * multiplo
        multiplo = 2 if multiplo == 7 else multiplo + 1

    resto = 11 - (suma % 11)
    dv_esperado = '0' if resto == 11 else ('K' if resto == 10 else str(resto))

    if dv != dv_esperado:
        raise forms.ValidationError('El dígito verificador del RUT no es válido.')

    return rut


class RegistroVoluntarioForm(forms.Form):
    nombre_completo = forms.CharField(
        max_length=150,
        label='Nombre completo *',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Juan Pérez González'}),
    )
    rut = forms.CharField(
        max_length=12,
        label='RUT (sin puntos, con guion) *',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '20146025-5'}),
    )
    fecha_nacimiento = forms.DateField(
        label='Fecha de nacimiento *',
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )
    correo = forms.EmailField(
        label='Correo electrónico *',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'correo@ejemplo.cl'}),
    )
    telefono = forms.CharField(
        max_length=20,
        label='Teléfono *',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+56 9 1234 5678'}),
    )
    region = forms.ChoiceField(
        choices=REGIONES,
        label='Región *',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    comuna = forms.ChoiceField(
        choices=COMUNAS,
        label='Comuna *',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    habilidades = forms.ModelMultipleChoiceField(
        queryset=Habilidad.objects.all().order_by('nombre'),
        required=False,
        label='Habilidades declaradas',
        widget=forms.CheckboxSelectMultiple(),
    )
    dias_disponibles = forms.MultipleChoiceField(
        choices=DIAS_SEMANA,
        label='Días disponibles *',
        widget=forms.CheckboxSelectMultiple(),
        error_messages={'required': 'Debes seleccionar al menos un día disponible.'},
    )
    horario_preferencia = forms.ChoiceField(
        choices=HORARIOS,
        label='Horario de preferencia *',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    password1 = forms.CharField(
        label='Contraseña *',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Mínimo 8 caracteres'}),
    )
    password2 = forms.CharField(
        label='Confirmar contraseña *',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Repite tu contraseña'}),
    )
    acepta_condiciones = forms.BooleanField(
        label='Acepto la política de tratamiento de datos personales y documentos.',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input', 'id': 'id_acepta_condiciones'}),
        error_messages={'required': 'Debes aceptar la política de tratamiento de datos para registrarte.'},
    )

    def clean_rut(self):
        rut = validar_rut_chileno(self.cleaned_data['rut'])
        if Usuario.objects.filter(rut=rut).exists():
            raise forms.ValidationError('Ya existe un usuario registrado con este RUT.')
        return rut

    def clean_correo(self):
        correo = self.cleaned_data['correo'].strip().lower()
        if Usuario.objects.filter(email=correo).exists():
            raise forms.ValidationError('Ya existe un usuario registrado con este correo.')
        return correo

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1')
        p2 = cleaned.get('password2')
        if p1 and p2:
            if p1 != p2:
                self.add_error('password2', 'Las contraseñas no coinciden.')
            else:
                validate_password(p1)
        return cleaned