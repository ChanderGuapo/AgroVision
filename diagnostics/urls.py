from django.urls import path
from . import views

urlpatterns = [
    path('diagnosticar/', views.create_diagnosis, name='create_diagnosis'),
    path('resultado/<int:pk>/', views.diagnosis_result, name='diagnosis_result'),
    path('historial/', views.diagnosis_history, name='diagnosis_history'),
    # Reutilizamos la vista diagnosis_result para la página de detalle desde el historial
    path('dashboard/reporte/<int:pk>/', views.diagnosis_result, name='diagnosis_detail'),
    # --- FIN DE NUEVAS URLs PARA SPRINT 2 ---
    path('ingresar-plaga/', views.ingresar_plaga_view, name='ingresar_plaga'),

    # --- NUEVAS URLS DEL PORTAL DE ADMIN ---
    path('metricas/', views.metricas_view, name='metricas'),
    path('metricas/mapa/', views.mapa_view, name='mapa'),
    path('api/diagnoses/geojson/', views.diagnosis_geojson_api, name='diagnosis_geojson_api'),
]