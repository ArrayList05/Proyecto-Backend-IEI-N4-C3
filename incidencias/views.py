from django.http import Http404
from django.shortcuts import redirect, render
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.models import Group
from django.contrib import messages
from rest_framework.authentication import SessionAuthentication
from rest_framework import viewsets
from rest_framework.permissions import DjangoModelPermissions
from django.urls import reverse, reverse_lazy
from .forms import CambiarVetForm, FormularioGrupo, RegistroUserForm, VeterinarioForm, build_crud_form
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView, TemplateView

from .models import Veterinario, Duenyo, Mascota, Incidencia, Historial, Tratamiento, Vacuna, Cita, Pago, Receta, Examen, Diagnostico, HistoriaClinica, Consulta, Cirugia, Hospitalizacion, Urgencia
from .serializer import (
    VeterinarioSerializer,
    DuenyoSerializer,
    MascotaSerializer,
    IncidenciaSerializer,
    HistorialSerializer,
    TratamientoSerializer,
    VacunaSerializer,
    CitaSerializer,
    PagoSerializer,
    RecetaSerializer,
    ExamenSerializer,
    DiagnosticoSerializer,
    HistoriaClinicaSerializer,
    ConsultaSerializer,
    CirugiaSerializer,
    HospitalizacionSerializer,
    UrgenciaSerializer
)

CRUD_MODULES = {
    "pacientes": {
        "label": "Dueños y mascotas",
        "description": "Administra a los responsables y sus pacientes.",
        "items": [
            {"slug": "duenos", "label": "Dueños", "model": Duenyo},
            {"slug": "mascotas", "label": "Mascotas", "model": Mascota},
        ],
    },
    "atenciones": {
        "label": "Atenciones e incidencias",
        "description": "Registra consultas, diagnósticos e historial clínico.",
        "items": [
            {"slug": "incidencias", "label": "Incidencias", "model": Incidencia},
            {"slug": "historiales", "label": "Historiales", "model": Historial},
            {"slug": "consultas", "label": "Consultas", "model": Consulta},
            {"slug": "diagnosticos", "label": "Diagnósticos", "model": Diagnostico},
        ],
    },
    "tratamientos": {
        "label": "Tratamientos y prevención",
        "description": "Gestiona tratamientos, vacunas, recetas y exámenes.",
        "items": [
            {"slug": "tratamientos", "label": "Tratamientos", "model": Tratamiento},
            {"slug": "vacunas", "label": "Vacunas", "model": Vacuna},
            {"slug": "recetas", "label": "Recetas", "model": Receta},
            {"slug": "examenes", "label": "Exámenes", "model": Examen},
        ],
    },
    "operaciones": {
        "label": "Operaciones",
        "description": "Organiza citas, pagos y procedimientos veterinarios.",
        "items": [
            {"slug": "citas", "label": "Citas", "model": Cita},
            {"slug": "pagos", "label": "Pagos", "model": Pago},
            {"slug": "cirugias", "label": "Cirugías", "model": Cirugia},
            {"slug": "hospitalizaciones", "label": "Hospitalizaciones", "model": Hospitalizacion},
            {"slug": "urgencias", "label": "Urgencias", "model": Urgencia},
        ],
    },
}


def get_crud_module(slug):
    module = CRUD_MODULES.get(slug)
    if module is None:
        raise Http404("Sección no encontrada.")
    return module


def get_crud_item(module_slug, item_slug):
    module = get_crud_module(module_slug)
    for item in module["items"]:
        if item["slug"] == item_slug:
            return module, item
    raise Http404("Módulo no encontrado.")


class VetCareModelPermissions(DjangoModelPermissions):
    perms_map = {
        **DjangoModelPermissions.perms_map,
        "GET": ["%(app_label)s.view_%(model_name)s"],
        "HEAD": ["%(app_label)s.view_%(model_name)s"],
        "OPTIONS": [],
    }


class BaseViewSet(viewsets.ModelViewSet):
    authentication_classes = [SessionAuthentication]
    permission_classes = [VetCareModelPermissions]


class ModelPermissionRequiredMixin(LoginRequiredMixin, PermissionRequiredMixin):
    permission_action = "view"

    def get_permission_required(self):
        opts = self.model._meta
        return (f"{opts.app_label}.{self.permission_action}_{opts.model_name}",)

class VeterinarioViewSet(BaseViewSet):
    queryset = Veterinario.objects.all()
    serializer_class = VeterinarioSerializer

class DuenyoViewSet(BaseViewSet):
    queryset = Duenyo.objects.all()
    serializer_class = DuenyoSerializer

class MascotaViewSet(BaseViewSet):
    queryset = Mascota.objects.all()
    serializer_class = MascotaSerializer

class IncidenciaViewSet(BaseViewSet):
    queryset = Incidencia.objects.all()
    serializer_class = IncidenciaSerializer

class HistorialViewSet(BaseViewSet):
    queryset = Historial.objects.all()
    serializer_class = HistorialSerializer

class TratamientoViewSet(BaseViewSet):
    queryset = Tratamiento.objects.all()
    serializer_class = TratamientoSerializer

class VacunaViewSet(BaseViewSet):
    queryset = Vacuna.objects.all()
    serializer_class = VacunaSerializer

class CitaViewSet(BaseViewSet):
    queryset = Cita.objects.all()
    serializer_class = CitaSerializer

class PagoViewSet(BaseViewSet):
    queryset = Pago.objects.all()
    serializer_class = PagoSerializer

class RecetaViewSet(BaseViewSet):
    queryset = Receta.objects.all()
    serializer_class = RecetaSerializer

class ExamenViewSet(BaseViewSet):
    queryset = Examen.objects.all()
    serializer_class = ExamenSerializer

class DiagnosticoViewSet(BaseViewSet):
    queryset = Diagnostico.objects.all()
    serializer_class = DiagnosticoSerializer

class HistoriaClinicaViewSet(BaseViewSet):
    queryset = HistoriaClinica.objects.all()
    serializer_class = HistoriaClinicaSerializer

class ConsultaViewSet(BaseViewSet):
    queryset = Consulta.objects.all()
    serializer_class = ConsultaSerializer

class CirugiaViewSet(BaseViewSet):
    queryset = Cirugia.objects.all()
    serializer_class = CirugiaSerializer

class HospitalizacionViewSet(BaseViewSet):
    queryset = Hospitalizacion.objects.all()
    serializer_class = HospitalizacionSerializer

class UrgenciaViewSet(BaseViewSet):
    queryset = Urgencia.objects.all()
    serializer_class = UrgenciaSerializer

class VeterinarioListView(ModelPermissionRequiredMixin, ListView):
    model = Veterinario
    permission_action = "view"
    template_name = 'incidencias/veterinario_list.html'
    context_object_name = 'veterinarios'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["can_add"] = self.request.user.has_perm("incidencias.add_veterinario")
        context["can_change"] = self.request.user.has_perm("incidencias.change_veterinario")
        context["can_delete"] = self.request.user.has_perm("incidencias.delete_veterinario")
        return context

class VeterinarioCreateView(ModelPermissionRequiredMixin, CreateView):
    model = Veterinario
    permission_action = "add"
    form_class = VeterinarioForm
    template_name = 'incidencias/veterinario_form.html'
    success_url = reverse_lazy('veterinario_list')

class VeterinarioUpdateView(ModelPermissionRequiredMixin, UpdateView):
    model = Veterinario
    permission_action = "change"
    form_class = VeterinarioForm
    template_name = 'incidencias/veterinario_form.html'
    success_url = reverse_lazy('veterinario_list')

class VeterinarioDeleteView(ModelPermissionRequiredMixin, DeleteView):
    model = Veterinario
    permission_action = "delete"
    template_name = 'incidencias/veterinario_confirm_delete.html'
    success_url = reverse_lazy('veterinario_list')

class VeterinarioEstadoView(ModelPermissionRequiredMixin, UpdateView):
    model = Veterinario
    permission_action = "change"
    form_class = CambiarVetForm
    template_name = 'incidencias/veterinario_estado.html'
    success_url = reverse_lazy('veterinario_list')

    def form_valid(self, form):
        form.save()
        return redirect('veterinario_list')

class VeterinarioDetailView(ModelPermissionRequiredMixin, DetailView):
    model = Veterinario
    permission_action = "view"
    template_name = 'incidencias/veterinario_detail.html'
    context_object_name = 'veterinario'

class GrupoBaseMixin(LoginRequiredMixin, PermissionRequiredMixin):
    model = Group

class GrupoListView(GrupoBaseMixin, ListView):
    permission_required = "auth.view_group"
    template_name = "incidencias/grupo_list.html"
    context_object_name = "grupos"

    def get_queryset(self):
        return Group.objects.prefetch_related("user_set", "permissions").order_by("name")

class GrupoCreateView(GrupoBaseMixin, CreateView):
    permission_required = "auth.add_group"
    form_class = FormularioGrupo
    template_name = "incidencias/grupo_form.html"
    success_url = reverse_lazy("grupo_list")

class GrupoUpdateView(GrupoBaseMixin, UpdateView):
    permission_required = "auth.change_group"
    form_class = FormularioGrupo
    template_name = "incidencias/grupo_form.html"
    success_url = reverse_lazy("grupo_list")

class GrupoDeleteView(GrupoBaseMixin, DeleteView):
    permission_required = "auth.delete_group"
    template_name = "incidencias/grupo_confirm_delete.html"
    success_url = reverse_lazy("grupo_list")

class CrudModuleView(LoginRequiredMixin, TemplateView):
    template_name = "incidencias/crud_module.html"

    def dispatch(self, request, *args, **kwargs):
        self.module = get_crud_module(kwargs["grupo"])
        self.module_slug = kwargs["grupo"]
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["module"] = self.module
        context["module_slug"] = self.module_slug
        context["items"] = [
            {
                **item,
                "count": item["model"].objects.count(),
                "list_url": reverse(
                    "crud_lista",
                    kwargs={"grupo": self.module_slug, "modelo": item["slug"]},
                ),
            }
            for item in self.module["items"]
            if self.request.user.has_perm(
                f"incidencias.view_{item['model']._meta.model_name}"
            )
        ]
        return context

class CrudContextMixin(ModelPermissionRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        self.module, self.item = get_crud_item(kwargs["grupo"], kwargs["modelo"])
        self.model = self.item["model"]
        self.module_slug = kwargs["grupo"]
        self.item_slug = kwargs["modelo"]
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            "module": self.module,
            "module_slug": self.module_slug,
            "item": self.item,
            "item_slug": self.item_slug,
            "list_url": reverse(
                "crud_lista",
                kwargs={"grupo": self.module_slug, "modelo": self.item_slug},
            ),
            "can_add": self.request.user.has_perm(
                f"incidencias.add_{self.model._meta.model_name}"
            ),
            "can_change": self.request.user.has_perm(
                f"incidencias.change_{self.model._meta.model_name}"
            ),
            "can_delete": self.request.user.has_perm(
                f"incidencias.delete_{self.model._meta.model_name}"
            ),
        })
        context["missing_relationships"] = []
        relationship_links = {
            "duenyo": ("pacientes", "duenos", "Crear un dueño"),
            "mascota": ("pacientes", "mascotas", "Crear una mascota"),
            "veterinario": (None, None, "Administrar veterinarios"),
        }
        model_field_names = {field.name for field in self.model._meta.concrete_fields}
        for field_name, (group_slug, model_slug, label) in relationship_links.items():
            if field_name not in model_field_names:
                continue
            related_model = self.model._meta.get_field(field_name).remote_field.model
            if not related_model.objects.exists():
                url = (
                    reverse("veterinario_list")
                    if group_slug is None
                    else reverse("crud_lista", kwargs={"grupo": group_slug, "modelo": model_slug})
                )
                context["missing_relationships"].append({"label": label, "url": url})
        return context

class CrudListView(CrudContextMixin, ListView):
    template_name = "incidencias/crud_list.html"
    context_object_name = "filas"
    permission_action = "view"

    def get_queryset(self):
        return self.model.objects.all().order_by("-pk")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        columns = [
            field for field in self.model._meta.concrete_fields
            if not field.primary_key
        ]
        context["columnas"] = [field.verbose_name.capitalize() for field in columns]
        context["filas"] = [
            {
                "object": obj,
                "values": [getattr(obj, field.name) for field in columns],
            }
            for obj in context["filas"]
        ]
        return context

class CrudFormMixin(CrudContextMixin):
    template_name = "incidencias/crud_form.html"

    def get_form_class(self):
        return build_crud_form(self.model)

    def get_success_url(self):
        return reverse(
            "crud_lista",
            kwargs={"grupo": self.module_slug, "modelo": self.item_slug},
        )

class CrudCreateView(CrudFormMixin, CreateView):
    permission_action = "add"

class CrudUpdateView(CrudFormMixin, UpdateView):
    permission_action = "change"

class CrudDeleteView(CrudContextMixin, DeleteView):
    template_name = "incidencias/crud_confirm_delete.html"
    permission_action = "delete"

    def get_success_url(self):
        return reverse(
            "crud_lista",
            kwargs={"grupo": self.module_slug, "modelo": self.item_slug},
        )

# Renderizado de página de bienvenida
@login_required
def bienvenida(request):
    mensaje_bienvenida = request.session.pop("mensaje_bienvenida", None)
    return render(request, 'bienvenida.html', {
        "mensaje_bienvenida": mensaje_bienvenida,
    })

@login_required
def vista_protegida(request):
    if not request.user.is_authenticated:
        return redirect("login")
    return render(request, "vista_protegida.html")

def registro(request):
    if request.method == "POST":
        form = RegistroUserForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            request.session["mensaje_bienvenida"] = "Registro exitoso. ¡Bienvenido!"
            messages.success(request, "Registro exitoso. ¡Bienvenido!")
            return redirect("bienvenida")
        messages.error(request, "No fue posible registrarte. Por favor revisa el formulario.")
    else:
        form = RegistroUserForm()

    return render(request, "registro.html", {"form": form})