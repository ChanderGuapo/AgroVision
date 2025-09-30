from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegisterForm, MUNICIPALITIES, UserUpdateForm, ProfileUpdateForm
from diagnostics.models import Diagnosis
from datetime import datetime
from django.utils import timezone
import json
from diagnostics.utils import MUNICIPIO_COORDINATES



#Landing Page View
def home(request):
    return render(request, 'users/home.html')

#Register View
def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserRegisterForm()

    return render(request, 'users/register.html', {'form': form})

#Dashboard View
@login_required
def dashboard(request):
    # --- Lógica para "Último Diagnóstico" ---
    # Busca el diagnóstico más reciente del usuario. Si no hay, será None.
    latest_diagnosis = Diagnosis.objects.filter(user=request.user).order_by('-created_at').first()

    # --- Lógica para "Diagnósticos este Mes" ---
    # Cuenta los diagnósticos del usuario en el año y mes actual.
    now = datetime.now()
    monthly_count = Diagnosis.objects.filter(
        user=request.user,
        created_at__year=now.year,
        created_at__month=now.month
    ).count()

    # --- INICIO DE LA NUEVA LÓGICA DEL MAPA ---
    # Replicamos la lógica de la API aquí para generar el GeoJSON para el dashboard
    features = []
    # Obtenemos TODOS los diagnósticos para el mapa del dashboard
    all_diagnoses = Diagnosis.objects.select_related('user__profile', 'disease').filter(
        user__profile__municipality__isnull=False
    ).exclude(user__profile__municipality='')

    for diagnosis in all_diagnoses:
        municipality_slug = diagnosis.user.profile.municipality
        coordinates = MUNICIPIO_COORDINATES.get(municipality_slug)
        if coordinates:
            features.append({
                'type': 'Feature',
                'geometry': {
                    'type': 'Point',
                    'coordinates': [coordinates[1], coordinates[0]]  # [Lon, Lat]
                },
                'properties': {
                    'disease_name': diagnosis.disease.name if diagnosis.disease else "IA: No Identificado",
                    'date': diagnosis.created_at.strftime('%d/%m/%Y'),
                }
            })

    geojson_data = {
        'type': 'FeatureCollection',
        'features': features
    }
    # --- FIN DE LA NUEVA LÓGICA DEL MAPA ---


    # --- Preparamos el contexto para enviarlo a la plantilla ---
    context = {
        'latest_diagnosis': latest_diagnosis,
        'monthly_count': monthly_count,
        'geojson_data': json.dumps(geojson_data)
    }

    return render(request, 'users/dashboard.html', context)

#Load_municipalities View
def load_municipalities(request):
    state_id = request.GET.get('state')
    municipalities = MUNICIPALITIES.get(state_id, [])
    return render(request, 'users/partials/municipality_options.html', {'municipalities': municipalities})


# --- INICIO DE NUEVO CÓDIGO PARA GESTIÓN DE PERFIL ---

@login_required
def profile_update(request):
    if request.method == 'POST':
        # Si el formulario se envía, lo procesamos con los datos de la petición
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, instance=request.user.profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            # Añadimos un mensaje de éxito
            messages.success(request, '¡Tu perfil ha sido actualizado exitosamente!')
            return redirect('profile_update') # Redirigimos a la misma página
    else:
        # Si es la primera vez que se carga la página (GET), mostramos los datos actuales
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=request.user.profile)

    context = {
        'user_form': user_form,
        'profile_form': profile_form
    }
    return render(request, 'users/profile_update.html', context)

# --- FIN DE NUEVO CÓDIGO ---