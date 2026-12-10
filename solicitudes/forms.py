from django import forms

from solicitudes.models import Categoria


class SolicitudForm(forms.Form):
    """
    Registro de solicitudes de ayuda.

    Permite crear solicitudes que posteriormente
    serán utilizadas para la selección de voluntarios.
    """

    REGIONES = [
        ("Metropolitana", "Metropolitana"),
    ]

    COMUNAS = [
        ("Quilicura", "Quilicura"),
        ("Santiago Centro", "Santiago Centro"),
        ("Maipú", "Maipú"),
        ("Pudahuel", "Pudahuel"),
    ]

    titulo = forms.CharField(
        max_length=150,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder":
                "Ej: Apoyo en jornada comunitaria"
            }
        )
    )

    categoria = forms.ModelChoiceField(
        queryset=Categoria.objects.all(),
        widget=forms.Select(
            attrs={
                "class": "form-select"
            }
        )
    )

    region = forms.ChoiceField(
        choices=REGIONES,
        widget=forms.Select(
            attrs={
                "class": "form-select"
            }
        )
    )

    comuna = forms.ChoiceField(
        choices=COMUNAS,
        widget=forms.Select(
            attrs={
                "class": "form-select"
            }
        )
    )

    fecha_actividad = forms.DateField(
        widget=forms.DateInput(
            attrs={
                "type": "date",
                "class": "form-control",
            }
        )
    )

    cantidad_voluntarios = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(
            attrs={
                "class": "form-control",
            }
        )
    )

    descripcion = forms.CharField(
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "rows": 5,
            }
        )
    )