from django.apps import apps
from django.conf import settings
from django.contrib.auth.models import Group, Permission
from django.db.models import Q
from django.db.models.signals import post_migrate, post_save, pre_save
from django.dispatch import receiver


ROLE_GROUPS = {
    "admin": "Administradores",
    "veterinario": "Veterinarios",
    "recepcion": "Recepción",
}

VETERINARIAN_MODELS = (
    "duenyo",
    "mascota",
    "incidencia",
    "historial",
    "tratamiento",
    "vacuna",
    "receta",
    "examen",
    "diagnostico",
    "historiaclinica",
    "consulta",
    "cirugia",
    "hospitalizacion",
    "urgencia",
)

RECEPTION_MODELS = (
    "duenyo",
    "mascota",
    "cita",
    "pago",
)


def _permissions_for(model_names, actions):
    permissions = []
    for model_name in model_names:
        for action in actions:
            permission = Permission.objects.filter(
                content_type__app_label="incidencias",
                content_type__model=model_name,
                codename=f"{action}_{model_name}",
            ).first()
            if permission is not None:
                permissions.append(permission)
    return permissions


def _set_role_group_permissions():
    admin_group, _ = Group.objects.get_or_create(name=ROLE_GROUPS["admin"])
    admin_permissions = Permission.objects.filter(
        Q(content_type__app_label="incidencias")
        | Q(content_type__app_label="auth", content_type__model="group")
    )
    admin_group.permissions.set(admin_permissions)

    veterinarian_group, _ = Group.objects.get_or_create(name=ROLE_GROUPS["veterinario"])
    veterinarian_permissions = _permissions_for(
        VETERINARIAN_MODELS,
        ("view", "add", "change"),
    )
    veterinarian_permissions += _permissions_for(("cita",), ("view", "add"))
    veterinarian_permissions += _permissions_for(("veterinario",), ("view",))
    veterinarian_group.permissions.set(veterinarian_permissions)

    reception_group, _ = Group.objects.get_or_create(name=ROLE_GROUPS["recepcion"])
    reception_permissions = _permissions_for(
        RECEPTION_MODELS,
        ("view", "add", "change"),
    )
    reception_permissions += _permissions_for(("veterinario",), ("view",))
    reception_group.permissions.set(reception_permissions)


def _assign_user_role_group(user, replace_roles=False):
    group_name = ROLE_GROUPS.get(user.rol)
    role_groups = Group.objects.filter(name__in=ROLE_GROUPS.values())
    target_group = role_groups.filter(name=group_name).first() if group_name else None

    if replace_roles:
        if target_group is None:
            user.groups.remove(*role_groups)
        else:
            user.groups.remove(*role_groups.exclude(pk=target_group.pk))
            user.groups.add(target_group)
    elif target_group is not None:
        user.groups.add(target_group)

    if user.rol == "admin" and not user.is_staff:
        user.__class__._default_manager.filter(pk=user.pk).update(is_staff=True)
        user.is_staff = True


@receiver(pre_save, sender=settings.AUTH_USER_MODEL)
def capture_previous_role(sender, instance, **kwargs):
    if instance.pk:
        instance._previous_role = sender._default_manager.filter(
            pk=instance.pk
        ).values_list("rol", flat=True).first()
    else:
        instance._previous_role = None


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def assign_role_group(sender, instance, created, **kwargs):
    previous_role = getattr(instance, "_previous_role", None)
    _assign_user_role_group(
        instance,
        replace_roles=created or previous_role != instance.rol,
    )


@receiver(post_migrate)
def create_role_groups(sender, **kwargs):
    if sender.label != "incidencias":
        return

    _set_role_group_permissions()

    user_model = apps.get_model("incidencias", "User")
    admin_users = user_model.objects.filter(rol="admin", is_staff=False)
    admin_users.update(is_staff=True)
    for user in user_model.objects.all().iterator():
        _assign_user_role_group(user)
