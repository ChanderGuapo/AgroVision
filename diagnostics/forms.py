from django import forms
from .models import Diagnosis, PlagaReportada # <-- Añadir PlagaReportada


class DiagnosisForm(forms.ModelForm):
    class Meta:
        model = Diagnosis
        fields = ['image']
        labels = {
            'image': 'Sube una foto de la hoja afectada (JPG, PNG)'
        }


# --- NUEVO FORMULARIO ---
class PlagaReportadaForm(forms.ModelForm):
    # Hacemos que latitud y longitud sean campos ocultos (hidden)
    # porque los rellenaremos con JavaScript.
    latitud = forms.FloatField(widget=forms.HiddenInput())
    longitud = forms.FloatField(widget=forms.HiddenInput())

    class Meta:
        model = PlagaReportada
        # Excluimos los campos que se rellenarán automáticamente
        exclude = ['reportado_por', 'fecha_reporte']
        labels = {
            'nombre_plaga': 'Nombre de la Plaga o Enfermedad',
            'descripcion': 'Describe los síntomas que observas',
            'tratamiento': '¿Qué tratamiento estás aplicando o sugieres?',
            'foto': 'Sube una foto clara del problema'
        }