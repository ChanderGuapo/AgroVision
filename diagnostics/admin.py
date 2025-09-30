from django.contrib import admin
from .models import Disease, Diagnosis

@admin.register(Disease)
class DiseaseAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)

@admin.register(Diagnosis)
class DiagnosisAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_disease_name', 'created_at')
    list_filter = ('created_at', 'disease')
    search_fields = ('user__username', 'disease__name')
    readonly_fields = ('user', 'image', 'result', 'created_at')

    def get_disease_name(self, obj):
        # Muestra el nombre de la enfermedad desde el campo JSON para referencia
        if obj.result and 'enfermedad_o_plaga' in obj.result:
            return obj.result['enfermedad_o_plaga']
        return "N/A"
    get_disease_name.short_description = 'Enfermedad (IA)'

    def has_add_permission(self, request):
        return False

# Register your models here.
