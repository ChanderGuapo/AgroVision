import os
import google.generativeai as genai
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseServerError, HttpResponse
from .forms import DiagnosisForm, PlagaReportadaForm
from .models import Diagnosis, Disease, PlagaReportada
import json
from django.http import JsonResponse # ¡Nueva importación!
from .utils import MUNICIPIO_COORDINATES # Importamos nuestro nuevo diccionario
from django.contrib.admin.views.decorators import staff_member_required # Para proteger la vista
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Count

# --- INICIO DE LA SOLUCIÓN: DEFINE LA FUNCIÓN DE AYUDA AQUÍ ---
def is_staff_user(user):
    """
    Función de prueba que devuelve True si el usuario es miembro del staff,
    y False en caso contrario.
    """
    return user.is_staff
# --- FIN DE LA SOLUCIÓN ---



try:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("La variable de entorno GEMINI_API_KEY no está configurada.")
    genai.configure(api_key=api_key)
except Exception as e:
    print(f"ERROR CRÍTICO: No se pudo configurar la API de Gemini. Causa: {e}")


@login_required
def create_diagnosis(request):
    if request.method == 'POST':
        form = DiagnosisForm(request.POST, request.FILES)
        if form.is_valid():
            diagnosis = form.save(commit=False)
            diagnosis.user = request.user
            diagnosis.save()  # Guardamos para obtener un ID

            try:
                # Corregimos el nombre del modelo de IA
                model = genai.GenerativeModel('gemini-2.5-flash')

                image_file = diagnosis.image
                image_file.seek(0)
                image_bytes = image_file.read()
                image_parts = [{"mime_type": "image/jpeg", "data": image_bytes}]

                # MANTENEMOS EL PROMPT QUE PIDE TODA LA INFORMACIÓN
                prompt = """
                Actúa como un experto fitosanitario. Analiza la imagen.
                Proporciona una respuesta en formato JSON con estas claves:
                - "enfermedad_o_plaga": (string) Nombre común de la enfermedad o plaga. Si no estás seguro, indica "No identificado".
                - "descripcion": (string) Una breve descripción de lo que observas en la imagen y los síntomas.
                - "tratamiento_sugerido": (string) Un plan de acción claro y conciso para un agricultor.
                - "confianza": (string) Tu nivel de confianza en el diagnóstico (Alta, Media, Baja).
                La respuesta debe ser únicamente el objeto JSON, sin texto adicional ni formato markdown.
                """

                response = model.generate_content([prompt, *image_parts])

                cleaned_response_text = response.text.strip().replace('```json', '').replace('```', '')

                if not cleaned_response_text:
                    raise ValueError("La API de Gemini devolvió una respuesta vacía.")

                diagnosis_result = json.loads(cleaned_response_text)

                # --- LÓGICA HÍBRIDA DE GUARDADO ---

                # 1. Guardamos el JSON completo para asegurar que el usuario siempre vea un resultado.
                diagnosis.result = diagnosis_result

                # 2. Intentamos enlazar con el modelo Disease para las métricas.
                disease_name_from_ia = diagnosis_result.get('enfermedad_o_plaga')

                if disease_name_from_ia and disease_name_from_ia.lower() != "no identificado":
                    try:
                        # Buscamos o creamos la enfermedad en nuestra base de datos.
                        # 'name__iexact' ignora mayúsculas/minúsculas.
                        disease_obj, created = Disease.objects.get_or_create(
                            name__iexact=disease_name_from_ia,
                            defaults={'name': disease_name_from_ia.capitalize()}  # Guardamos el nombre capitalizado
                        )
                        # Creamos el enlace ForeignKey
                        diagnosis.disease = disease_obj
                    except Exception as e:
                        print(f"Error al enlazar la enfermedad: {e}")

                # 3. Guardamos el objeto Diagnosis actualizado con ambos campos.
                diagnosis.save()

                # --- FIN DE LA LÓGICA HÍBRIDA ---

                http_response = HttpResponse()
                http_response['HX-Redirect'] = f'/resultado/{diagnosis.pk}/'
                return http_response

            except (json.JSONDecodeError, ValueError) as e:
                error_message = f"La IA no pudo procesar la imagen o devolvió un formato inválido. Causa: {e}."
                print(f"ERROR DE PROCESAMIENTO: {error_message}")
                return render(request, 'diagnostics/partials/error_message.html', {'error_message': error_message})

            except Exception as e:
                error_message = f"Ocurrió un error inesperado al contactar con el servicio de IA. Causa: {e}."
                print(f"ERROR INESPERADO: {error_message}")
                return render(request, 'diagnostics/partials/error_message.html', {'error_message': error_message})

    else:
        form = DiagnosisForm()

    return render(request, 'diagnostics/create_diagnosis.html', {'form': form})

@login_required
def diagnosis_result(request, pk):
    diagnosis = Diagnosis.objects.get(pk=pk, user=request.user)

    # --- INICIO DE LA LÓGICA DE SOLUCIÓN ---
    # Verificamos si la URL que activó esta vista contiene la palabra 'reporte'.
    # Si es así, significa que el usuario viene del historial.
    is_from_history = 'reporte' in request.path
    # --- FIN DE LA LÓGICA DE SOLUCIÓN ---

    context = {
        'diagnosis': diagnosis,
        'is_from_history': is_from_history  # Pasamos la nueva variable a la plantilla
    }
    return render(request, 'diagnostics/diagnosis_result.html', context)

@login_required
def diagnosis_history(request):
    """
    Vista para mostrar la lista cronológica de diagnósticos
    realizados por el usuario autenticado.
    """
    diagnoses = Diagnosis.objects.filter(user=request.user).order_by('-created_at')
    context = {
        'diagnoses': diagnoses
    }
    return render(request, 'diagnostics/diagnosis_history.html', context)



# La API no necesita cambiar, pero podemos protegerla con el mismo decorador
@user_passes_test(is_staff_user)
def diagnosis_geojson_api(request):
    features = []

    # 1. Obtenemos los diagnósticos de la IA
    diagnoses_ia = Diagnosis.objects.select_related('user__profile', 'disease').filter(
        user__profile__municipality__isnull=False
    ).exclude(user__profile__municipality='')

    for diagnosis in diagnoses_ia:
        municipality_slug = diagnosis.user.profile.municipality
        coordinates = MUNICIPIO_COORDINATES.get(municipality_slug)
        if coordinates:
            features.append({
                'type': 'Feature',
                'geometry': {'type': 'Point', 'coordinates': [coordinates[1], coordinates[0]]},
                'properties': {
                    'tipo': 'IA', # <-- Marcamos el tipo de punto
                    'nombre': diagnosis.disease.name if diagnosis.disease else "No Identificado",
                    'fecha': diagnosis.created_at.strftime('%d/%m/%Y'),
                    'usuario': diagnosis.user.username
                }
            })

    # 2. Obtenemos las plagas reportadas por usuarios
    plagas_reportadas = PlagaReportada.objects.all()

    for reporte in plagas_reportadas:
        features.append({
            'type': 'Feature',
            'geometry': {'type': 'Point', 'coordinates': [reporte.longitud, reporte.latitud]},
            'properties': {
                'tipo': 'Usuario', # <-- Marcamos el tipo de punto
                'nombre': reporte.nombre_plaga,
                'fecha': reporte.fecha_reporte.strftime('%d/%m/%Y'),
                'usuario': reporte.reportado_por.username,
                'descripcion': reporte.descripcion # Añadimos más datos para el pop-up
            }
        })

    geojson_data = {'type': 'FeatureCollection', 'features': features}
    return JsonResponse(geojson_data)


@login_required
def ingresar_plaga_view(request):
    # Protección de Acceso: Solo los roles permitidos pueden ver esta página.
    allowed_roles = ['productor', 'tecnico', 'agricola']
    if request.user.profile.role not in allowed_roles:
        # Si el usuario no tiene el rol permitido, le mostramos un error.
        messages.error(request, 'No tienes permiso para acceder a esta sección.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = PlagaReportadaForm(request.POST, request.FILES)
        if form.is_valid():
            nuevo_reporte = form.save(commit=False)
            nuevo_reporte.reportado_por = request.user
            nuevo_reporte.save()
            messages.success(request, '¡Gracias por tu contribución! Tu reporte ha sido añadido al mapa.')
            return redirect('dashboard')
    else:
        form = PlagaReportadaForm()

    return render(request, 'diagnostics/ingresar_plaga.html', {'form': form})




# Esta función comprueba si un usuario es 'staff'
def is_staff_user(user):
    return user.is_staff

# La vista 'metricas_view' ahora vivirá aquí y usará nuestro propio diseño
@user_passes_test(is_staff_user)
def metricas_view(request):
    total_users = User.objects.count()
    total_diagnoses = Diagnosis.objects.count()

    # --- INICIO DE LA LÓGICA REFORMADA PARA EL GRÁFICO ---

    # El objetivo es contar cuántos 'Diagnosis' están enlazados a cada 'Disease'.
    # Usamos el 'related_name="diagnoses"' que definimos en el modelo.
    top_diseases_query = Disease.objects.annotate(
        diagnosis_count=Count('diagnoses')  # Cuenta los diagnósticos relacionados
    ).filter(
        diagnosis_count__gt=0  # Solo incluimos enfermedades que tengan al menos 1 diagnóstico
    ).order_by(
        '-diagnosis_count'  # Ordenamos de la más común a la menos común
    )[:5]  # Tomamos solo las 5 primeras

    # Preparamos los datos para Chart.js
    chart_labels = [disease.name for disease in top_diseases_query]
    chart_data = [disease.diagnosis_count for disease in top_diseases_query]

    # --- FIN DE LA LÓGICA REFORMADA ---

    context = {
        'total_users': total_users,
        'total_diagnoses': total_diagnoses,
        'chart_labels': json.dumps(chart_labels),
        'chart_data': json.dumps(chart_data),
    }
    return render(request, 'diagnostics/metricas.html', context)


# La vista del mapa ahora también es parte de la app principal
@user_passes_test(is_staff_user)
def mapa_view(request):
    all_diseases = Disease.objects.all().order_by('name')
    context = {
        'all_diseases': all_diseases
    }
    return render(request, 'diagnostics/mapa.html', context)


