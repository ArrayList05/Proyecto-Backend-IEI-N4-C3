from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group
from django.utils.translation import gettext_lazy as _
from .forms import FormularioGrupo
from .models import User, Veterinario, Duenyo, Mascota, Incidencia, Historial, Tratamiento, Vacuna, Cita, Pago, Receta, Examen, Diagnostico, HistoriaClinica, Consulta, Cirugia, Hospitalizacion, Urgencia

# Register your models here.
class MiUsuarioAdmin(UserAdmin):
    fieldsets = (
        (None, {"fields": ("username", "password")}),
        (_("Informacion personal"), {
            "fields": (
                "first_name", "last_name", "email", "telefono", "rut",
                "fecha_nacimiento", "rol", "biografia",
            ),
        }),
        (_("Permisos"), {
            "fields": (
                "is_active", "is_staff", "is_superuser",
                "groups", "user_permissions",
            ),
        }),
        (_("Fechas importantes"), {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": (
                "username", "first_name", "last_name", "email",
                "telefono", "rut", "fecha_nacimiento", "rol", "biografia",
                "password1", "password2",
            ),
        }),
    )
    list_display = ("username", "email", "first_name", "last_name", "rol", "is_staff")
    list_filter = ("rol", "is_staff", "is_superuser", "is_active")
    search_fields = ("username", "first_name", "last_name", "email", "rut")

admin.site.register(User, MiUsuarioAdmin)


class GrupoAdmin(admin.ModelAdmin):
    form = FormularioGrupo
    list_display = ("name",)
    search_fields = ("name",)


admin.site.unregister(Group)
admin.site.register(Group, GrupoAdmin)
admin.site.register(Veterinario)
admin.site.register(Duenyo)
admin.site.register(Mascota)
admin.site.register(Incidencia)
admin.site.register(Historial)
admin.site.register(Tratamiento)
admin.site.register(Vacuna)
admin.site.register(Cita)
admin.site.register(Pago)
admin.site.register(Receta)
admin.site.register(Examen)
admin.site.register(Diagnostico)
admin.site.register(HistoriaClinica)
admin.site.register(Consulta)
admin.site.register(Cirugia)
admin.site.register(Hospitalizacion)
admin.site.register(Urgencia)