from django.urls import path, include
from rest_framework import routers
from incidencias import views

router = routers.DefaultRouter()
router.register(r'veterinarios', views.VeterinarioViewSet)
router.register(r'duenyos', views.DuenyoViewSet)
router.register(r'mascotas', views.MascotaViewSet)
router.register(r'incidencias', views.IncidenciaViewSet)
router.register(r'historiales', views.HistorialViewSet)
router.register(r'tratamientos', views.TratamientoViewSet)
router.register(r'vacunas', views.VacunaViewSet)
router.register(r'citas', views.CitaViewSet)
router.register(r'pagos', views.PagoViewSet)
router.register(r'recetas', views.RecetaViewSet)
router.register(r'exámenes', views.ExamenViewSet)
router.register(r'diagnósticos', views.DiagnosticoViewSet)
router.register(r'histórias-clínicas', views.HistoriaClinicaViewSet)
router.register(r'consultas', views.ConsultaViewSet)
router.register(r'cirugías', views.CirugiaViewSet)
router.register(r'hospitalizaciones', views.HospitalizacionViewSet)
router.register(r'urgencias', views.UrgenciaViewSet)

urlpatterns = [
    path('grupos/', views.GrupoListView.as_view(), name='grupo_list'),
    path('grupos/crear/', views.GrupoCreateView.as_view(), name='grupo_create'),
    path('grupos/<int:pk>/editar/', views.GrupoUpdateView.as_view(), name='grupo_update'),
    path('grupos/<int:pk>/eliminar/', views.GrupoDeleteView.as_view(), name='grupo_delete'),
    path('gestion/<slug:grupo>/', views.CrudModuleView.as_view(), name='gestion_modulo'),
    path('gestion/<slug:grupo>/<slug:modelo>/', views.CrudListView.as_view(), name='crud_lista'),
    path('gestion/<slug:grupo>/<slug:modelo>/crear/', views.CrudCreateView.as_view(), name='crud_crear'),
    path('gestion/<slug:grupo>/<slug:modelo>/<int:pk>/editar/', views.CrudUpdateView.as_view(), name='crud_editar'),
    path('gestion/<slug:grupo>/<slug:modelo>/<int:pk>/eliminar/', views.CrudDeleteView.as_view(), name='crud_eliminar'),
    path('veterinarios/', views.VeterinarioListView.as_view(), name='veterinario_list'),
    path('veterinarios/crear/', views.VeterinarioCreateView.as_view(), name='veterinario_create'),
    path('veterinarios/<int:pk>/editar/', views.VeterinarioUpdateView.as_view(), name='veterinario_update'),
    path('veterinarios/<int:pk>/estado/', views.VeterinarioEstadoView.as_view(), name='veterinario_estado'),
    path('veterinarios/<int:pk>/', views.VeterinarioDetailView.as_view(), name='veterinario_detail'),
    path('veterinarios/<int:pk>/eliminar/', views.VeterinarioDeleteView.as_view(), name='veterinario_delete'),
    path('api/', include(router.urls)),
]