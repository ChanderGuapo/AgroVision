from django.db import models
from django.contrib.auth.models import User

class Disease(models.Model):
    # Campo para el nombre legible por humanos (ej. "Mildiu Polvoroso").
    # Lo ve el usuario en la página de resultados y el admin en el gráfico.
    name = models.CharField(max_length=200, unique=True, verbose_name="Nombre de la Enfermedad")

    # CAMPO AÑADIDO:
    # El identificador único y consistente para el código.
    # No cambia aunque el nombre se traduzca o se escriba diferente.
    slug = models.SlugField(
        max_length=100,
        unique=True,
        help_text="Identificador para la IA, ej: mildiu-polvoroso"
    )

    # El resto de la información validada que mostraremos al usuario.
    description = models.TextField(verbose_name="Descripción y Síntomas")
    treatment = models.TextField(verbose_name="Tratamiento Sugerido")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Enfermedad"
        verbose_name_plural = "Enfermedades"

class Diagnosis(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='diagnoses_images/')
    # Usamos JSONField para guardar la respuesta estructurada de Gemini
    result = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    disease = models.ForeignKey(Disease, on_delete=models.SET_NULL, null=True, blank=True, related_name="diagnoses")

    def __str__(self):
        return f'Diagnóstico para {self.user.username} en {self.created_at.strftime("%Y-%m-%d")}'



# diagnostics/models.py
class PlagaReportada(models.Model):
    reportado_por = models.ForeignKey(User, on_delete=models.CASCADE)
    nombre_plaga = models.CharField(max_length=200)
    descripcion = models.TextField()
    tratamiento = models.TextField()
    foto = models.ImageField(upload_to='plagas_reportadas/')
    # Para el mapa, guardaremos latitud y longitud
    latitud = models.FloatField()
    longitud = models.FloatField()
    fecha_reporte = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre_plaga} reportada por {self.reportado_por.username}"