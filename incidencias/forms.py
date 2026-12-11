from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group, Permission
from django.forms import modelform_factory
from .models import User, Veterinario


class RegistroUserForm(UserCreationForm):
    class Meta:
        model = User
        fields = [
            "username", "first_name", "last_name", "rut", "telefono",
            "fecha_nacimiento", "email", "biografia",
        ]
        labels = {
            "username": "Nombre de usuario",
            "first_name": "Nombre",
            "last_name": "Apellido",
            "rut": "RUT",
            "telefono": "Teléfono",
            "fecha_nacimiento": "Fecha de nacimiento",
            "email": "Correo electrónico",
            "rol": "Perfil",
            "biografia": "Sobre ti",
        }
        widgets = {
            "fecha_nacimiento": forms.DateInput(attrs={
                "type": "date",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        placeholders = {
            "username": "Elige un nombre de usuario",
            "first_name": "Tu nombre",
            "last_name": "Tu apellido",
            "rut": "Ej: 12345678-9",
            "telefono": "Ej: +56912345678",
            "email": "nombre@correo.cl",
            "biografia": "Cuéntanos un poco sobre ti (opcional)",
            "password1": "Crea una contraseña segura",
            "password2": "Escribe nuevamente tu contraseña",
        }
        for name, field in self.fields.items():
            css_class = "form-select" if isinstance(field.widget, forms.Select) else "form-control"
            field.widget.attrs["class"] = css_class
            if name in placeholders:
                field.widget.attrs["placeholder"] = placeholders[name]
        self.fields["username"].help_text = ""
        self.fields["password1"].help_text = "Usa una contraseña segura que no hayas utilizado en otro sitio."
        self.fields["password2"].help_text = "Confirma la contraseña que ingresaste arriba."


class VeterinarioForm(forms.ModelForm):
    class Meta:
        model = Veterinario
        fields = ["rut", "nombre", "apellido", "telefono", "especialidad"]
        widgets = {
            "rut": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ej: 12345678-9",
            }),
            "nombre": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ingrese el nombre",
            }),
            "apellido": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ingrese el apellido",
            }),
            "telefono": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ej: +56912345678",
            }),
            "especialidad": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ej: Medicina interna",
            }),
        }

    def clean_rut(self):
        rut = self.cleaned_data["rut"].strip()
        if Veterinario.objects.filter(rut=rut).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Ya existe un veterinario con este RUT.")
        return rut

    def clean_nombre(self):
        return self.cleaned_data["nombre"].strip()

    def clean_apellido(self):
        return self.cleaned_data["apellido"].strip()

    def clean_telefono(self):
        return self.cleaned_data["telefono"].strip()

    def clean_especialidad(self):
        return self.cleaned_data["especialidad"].strip()


class CambiarVetForm(forms.ModelForm):
    class Meta:
        model = Veterinario
        fields = ["habilitado"]
        labels = {
            "habilitado": "Veterinario habilitado",
        }
        widgets = {
            "habilitado": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
        }


class FormularioGrupo(forms.ModelForm):
    permissions = forms.ModelMultipleChoiceField(
        queryset=Permission.objects.select_related("content_type").order_by(
            "content_type__app_label",
            "content_type__model",
            "codename",
        ),
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={"class": "form-check-input"}),
        label="Permisos",
    )
    usuarios = forms.ModelMultipleChoiceField(
        queryset=User.objects.order_by("username"),
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={"class": "form-check-input"}),
        label="Usuarios del grupo",
    )

    class Meta:
        model = Group
        fields = ["name", "permissions"]
        labels = {"name": "Nombre del grupo"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["usuarios"].initial = self.instance.user_set.all()

    def save(self, commit=True):
        group = super().save(commit=False)
        selected_users = self.cleaned_data["usuarios"]
        if commit:
            group.save()
            self.save_m2m()
            group.user_set.set(selected_users)
        else:
            save_model_m2m = self.save_m2m

            def save_m2m():
                save_model_m2m()
                group.user_set.set(selected_users)

            self.save_m2m = save_m2m
        return group


class CrudModelForm(forms.ModelForm):
    def clean(self):
        cleaned_data = super().clean()
        fecha_inicio = cleaned_data.get("fecha_inicio")
        fecha_fin = cleaned_data.get("fecha_fin")
        if fecha_inicio and fecha_fin and fecha_fin < fecha_inicio:
            self.add_error("fecha_fin", "La fecha de término no puede ser anterior a la fecha de inicio.")
        return cleaned_data


CRUD_FIELD_LABELS = {
    "rut": "RUT",
    "nombre": "Nombre",
    "apellido": "Apellido",
    "telefono": "Teléfono",
    "direccion": "Dirección",
    "email": "Correo electrónico",
    "duenyo": "Dueño",
    "edad": "Edad",
    "especie": "Especie",
    "raza": "Raza",
    "fecha": "Fecha",
    "fecha_inicio": "Fecha de inicio",
    "fecha_fin": "Fecha de término",
    "fecha_aplicacion": "Fecha de aplicación",
    "hora": "Hora",
    "descripcion": "Descripción",
    "veterinario": "Veterinario",
    "mascota": "Mascota",
    "monto": "Monto",
    "metodo_pago": "Método de pago",
    "motivo_diagnostico": "Motivo del diagnóstico",
    "motivo_consulta": "Motivo de la consulta",
    "motivo_cirugia": "Motivo de la cirugía",
    "motivo_hospitalizacion": "Motivo de hospitalización",
    "motivo_urgencia": "Motivo de urgencia",
}


def build_crud_form(model):
    form_class = modelform_factory(model, form=CrudModelForm, fields="__all__")
    for field_name, field in form_class.base_fields.items():
        field.label = CRUD_FIELD_LABELS.get(field_name, field.label.capitalize())
        field.widget.attrs["class"] = (
            "form-select" if isinstance(field.widget, forms.Select) else "form-control"
        )
        if isinstance(field, forms.DateField):
            field.widget = forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date", "class": "form-control"},
            )
        elif isinstance(field, forms.TimeField):
            field.widget = forms.TimeInput(
                format="%H:%M",
                attrs={"type": "time", "class": "form-control"},
            )
        elif isinstance(field, forms.CharField) and isinstance(field.widget, forms.Textarea):
            field.widget.attrs["rows"] = 4
    return form_class