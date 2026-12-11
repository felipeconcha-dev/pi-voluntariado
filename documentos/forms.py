from pathlib import Path
from django import forms
from django.conf import settings
from django.utils import timezone
from documentos.models import Documento
from voluntarios.models import VoluntarioHabilidad


class DocumentoForm(forms.Form):
    habilidad = forms.ModelChoiceField(
        queryset=VoluntarioHabilidad.objects.none(),
        label='Habilidad a respaldar *',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    tipo_documento = forms.ChoiceField(
        choices=Documento.TIPOS,
        label='Tipo de documento *',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    fecha_vencimiento = forms.DateField(
        required=False,
        label='Fecha de vencimiento',
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )
    archivo = forms.FileField(
        label='Documento de respaldo (PDF, JPG, PNG · máx. 10 MB) *',
        widget=forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': '.pdf,.jpg,.jpeg,.png'}),
    )

    def clean_archivo(self):
        archivo = self.cleaned_data['archivo']
        ext = Path(archivo.name).suffix.lower()
        if ext not in settings.ALLOWED_DOCUMENT_EXTENSIONS:
            raise forms.ValidationError('Formato no permitido. Solo se aceptan archivos PDF, JPG o PNG.')
        if archivo.size > settings.MAX_UPLOAD_SIZE_BYTES:
            raise forms.ValidationError('El archivo supera el límite máximo permitido de 10 MB (RNF-06).')
        return archivo

    def clean_fecha_vencimiento(self):
        fecha = self.cleaned_data.get('fecha_vencimiento')
        if fecha and fecha < timezone.localdate():
            raise forms.ValidationError('No puedes subir un documento que ya se encuentra vencido.')
        return fecha