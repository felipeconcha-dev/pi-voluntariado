from django import forms

from voluntarios.models import VoluntarioHabilidad


class DocumentoForm(forms.Form):
    """
    Permite registrar documentación asociada
    a una habilidad declarada por un voluntario.
    """

    habilidad = forms.ModelChoiceField(
        queryset=VoluntarioHabilidad.objects.all(),
        widget=forms.Select(
            attrs={
                "class": "form-select"
            }
        )
    )

    nombre_archivo = forms.CharField(
        max_length=255,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder":
                "certificado.pdf"
            }
        )
    )

    fecha_vencimiento = forms.DateField(
        required=False,
        widget=forms.DateInput(
            attrs={
                "class": "form-control",
                "type": "date"
            }
        )
    )