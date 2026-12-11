from pathlib import Path
from django import forms
from django.conf import settings
from django.utils import timezone
from solicitudes.models import Categoria
from voluntarios.models import Habilidad
from voluntariado.catalogos import REGIONES, COMUNAS, HORARIOS


class SolicitudForm(forms.Form):
    titulo = forms.CharField(
        max_length=150,
        label='Título de la actividad *',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Apoyo en jornada comunitaria'}),
    )
    categoria = forms.ModelChoiceField(
        queryset=Categoria.objects.select_related('habilidad_sugerida').order_by('nombre'),
        label='Categoría *',
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_categoria'}),
    )
    habilidad_requerida = forms.ModelChoiceField(
        queryset=Habilidad.objects.order_by('nombre'),
        required=False,
        empty_label='Sin habilidad específica (mano de obra general)',
        label='Habilidad principal requerida (opcional)',
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_habilidad_requerida'}),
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
    fecha_actividad = forms.DateField(
        label='Fecha de la actividad *',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
    )
    horario_requerido = forms.ChoiceField(
        choices=HORARIOS,
        label='Horario requerido *',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    cantidad_voluntarios = forms.IntegerField(
        min_value=1,
        label='Cantidad de voluntarios requeridos *',
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
    )
    descripcion = forms.CharField(
        label='Descripción de la necesidad *',
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
    )
    archivo_respaldo = forms.FileField(
        required=False,
        label='Fotografía o archivo de respaldo (opcional · PDF/JPG/PNG máx. 10 MB)',
        widget=forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': '.pdf,.jpg,.jpeg,.png'}),
    )

    def clean_fecha_actividad(self):
        fecha = self.cleaned_data['fecha_actividad']
        if fecha < timezone.localdate():
            raise forms.ValidationError('La fecha de la actividad no puede ser anterior a hoy.')
        return fecha

    def clean_archivo_respaldo(self):
        archivo = self.cleaned_data.get('archivo_respaldo')
        if not archivo:
            return None
        ext = Path(archivo.name).suffix.lower()
        if ext not in settings.ALLOWED_DOCUMENT_EXTENSIONS:
            raise forms.ValidationError('Formato no permitido. Solo PDF, JPG o PNG.')
        if archivo.size > settings.MAX_UPLOAD_SIZE_BYTES:
            raise forms.ValidationError('El archivo supera el máximo permitido de 10 MB (RNF-06).')
        return archivo