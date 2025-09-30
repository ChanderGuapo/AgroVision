from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from .models import Diagnosis, Disease
from django.db.models import Count
import json


#@staff_member_required
#def admin_dashboard_view(request):
#    # Tarjeta 1: Total de Productores Registrados
#    total_users = User.objects.count()
#
#    # Tarjeta 2: Total de Diagnósticos Realizados
#    total_diagnoses = Diagnosis.objects.count()
#
#    # Gráfico: Las 5 enfermedades más diagnosticadas
#    # Usamos la relación que creamos en el modelo para contar
#    top_diseases_query = Disease.objects.annotate(
#        diagnosis_count=Count('diagnoses')
#    ).order_by('-diagnosis_count')[:5]
#
#    # Preparamos los datos para Chart.js
#    chart_labels = [d.name for d in top_diseases_query]
#    chart_data = [d.diagnosis_count for d in top_diseases_query]
#
#    context = {
#        'total_users': total_users,
#        'total_diagnoses': total_diagnoses,
#        'chart_labels': json.dumps(chart_labels), # Convertimos a JSON para JavaScript
#        'chart_data': json.dumps(chart_data),
#    }
#    return render(request, 'admin/dashboard.html', context)



#@staff_member_required
#def mapa_incidencia_view(request):
#    """
#    Vista que renderiza la plantilla con el mapa de Leaflet.js.
#    """
#    # No necesitamos pasar ningún contexto extra, el JavaScript se encarga de todo.
#    return render(request, 'admin/mapa_incidencia.html')


#def mapa_test_view(request):
#    return render(request, 'admin/mapa_test.html')


