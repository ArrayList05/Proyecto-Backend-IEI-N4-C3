from datetime import date

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import Group, Permission

from .forms import FormularioGrupo
from .models import User


class RolePermissionTests(TestCase):
    def create_role_user(self, username, role):
        return User.objects.create_user(
            username=username,
            password="Secure-Test-Password-482!",
            rol=role,
        )

    def test_role_groups_assign_expected_permissions(self):
        admin = self.create_role_user("role-admin", "admin")
        veterinarian = self.create_role_user("role-vet", "veterinario")
        reception = self.create_role_user("role-reception", "recepcion")

        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.has_perm("incidencias.delete_mascota"))
        self.assertTrue(admin.has_perm("auth.change_group"))
        self.assertTrue(veterinarian.has_perm("incidencias.change_consulta"))
        self.assertTrue(veterinarian.has_perm("incidencias.add_cita"))
        self.assertFalse(veterinarian.has_perm("incidencias.change_cita"))
        self.assertFalse(veterinarian.has_perm("incidencias.change_user"))
        self.assertTrue(reception.has_perm("incidencias.change_pago"))
        self.assertFalse(reception.has_perm("incidencias.view_consulta"))

    def test_create_superuser_defaults_to_admin_role_and_group(self):
        admin = User.objects.create_superuser(
            username="created-superuser",
            password="Secure-Test-Password-482!",
            first_name="Admin",
            last_name="VetCare",
            telefono="123456789",
            fecha_nacimiento=date(1990, 1, 1),
            email="admin@example.test",
        )

        self.assertTrue(admin.is_superuser)
        self.assertTrue(admin.is_staff)
        self.assertEqual(admin.rol, "admin")
        self.assertTrue(admin.groups.filter(name="Administradores").exists())

    def test_home_greets_authenticated_user_by_full_name(self):
        user = self.create_role_user("welcome-user", "veterinario")
        user.first_name = "María"
        user.last_name = "Pérez"
        user.save(update_fields=["first_name", "last_name"])
        self.client.force_login(user)

        response = self.client.get(reverse("bienvenida"))

        self.assertContains(response, "¡Te damos la bienvenida, María Pérez!")

    def test_home_greets_user_by_username_when_name_is_blank(self):
        user = self.create_role_user("welcome-user", "veterinario")
        self.client.force_login(user)

        response = self.client.get(reverse("bienvenida"))

        self.assertContains(response, "¡Te damos la bienvenida, welcome-user!")

    def test_veterinarian_cannot_change_appointments_or_users(self):
        veterinarian = self.create_role_user("vet-web", "veterinario")
        self.client.force_login(veterinarian)

        clinical_list = self.client.get(
            reverse("crud_lista", kwargs={"grupo": "atenciones", "modelo": "consultas"})
        )
        appointment_list = self.client.get(
            reverse("crud_lista", kwargs={"grupo": "operaciones", "modelo": "citas"})
        )
        appointment_edit = self.client.get(
            reverse(
                "crud_editar",
                kwargs={"grupo": "operaciones", "modelo": "citas", "pk": 999},
            )
        )
        appointment_delete = self.client.get(
            reverse(
                "crud_eliminar",
                kwargs={"grupo": "operaciones", "modelo": "citas", "pk": 999},
            )
        )
        user_admin = self.client.get("/admin/incidencias/user/")

        self.assertEqual(clinical_list.status_code, 200)
        self.assertEqual(appointment_list.status_code, 200)
        self.assertContains(appointment_list, "Nuevo registro")
        self.assertNotContains(appointment_list, "Editar")
        self.assertNotContains(appointment_list, "Eliminar")
        self.assertEqual(appointment_edit.status_code, 403)
        self.assertEqual(appointment_delete.status_code, 403)
        self.assertEqual(user_admin.status_code, 302)

    def test_reception_can_manage_payments_but_not_clinical_records(self):
        reception = self.create_role_user("reception-web", "recepcion")
        self.client.force_login(reception)

        payments = self.client.get(
            reverse("crud_lista", kwargs={"grupo": "operaciones", "modelo": "pagos"})
        )
        clinical_records = self.client.get(
            reverse("crud_lista", kwargs={"grupo": "atenciones", "modelo": "incidencias"})
        )

        self.assertEqual(payments.status_code, 200)
        self.assertEqual(clinical_records.status_code, 403)

    def test_api_checks_model_view_and_change_permissions(self):
        veterinarian = self.create_role_user("vet-api", "veterinario")
        self.client.force_login(veterinarian)

        clinical_records = self.client.get("/api/incidencias/")
        payments = self.client.get("/api/pagos/")
        changing_appointment = self.client.patch(
            "/api/citas/999/",
            data={"hora": "12:00:00"},
            content_type="application/json",
        )

        self.assertEqual(clinical_records.status_code, 200)
        self.assertEqual(payments.status_code, 403)
        self.assertEqual(changing_appointment.status_code, 403)

    def test_api_documentation_is_public_without_opening_api_endpoints(self):
        swagger = self.client.get(reverse("schema-swagger-ui"))
        root_swagger = self.client.get(reverse("swagger"))
        root_redoc = self.client.get(reverse("redoc"))
        schema = self.client.get(
            reverse("schema-json", kwargs={"format": "json"})
        )
        anonymous_api = self.client.get("/api/incidencias/")

        self.assertEqual(swagger.status_code, 200)
        self.assertEqual(root_swagger.status_code, 200)
        self.assertEqual(root_redoc.status_code, 200)
        self.assertEqual(schema.status_code, 200)
        self.assertEqual(schema.json()["info"]["title"], "API del Sistema Veterinario")
        self.assertEqual(schema.json()["info"]["version"], "v1.0.0")
        self.assertEqual(schema.json()["basePath"], "/api")
        self.assertIn("/citas/", schema.json()["paths"])
        self.assertEqual(anonymous_api.status_code, 403)

    def test_group_form_saves_permissions_and_users(self):
        veterinarian = self.create_role_user("group-form-vet", "veterinario")
        permission = Permission.objects.get(
            content_type__app_label="incidencias",
            codename="view_cita",
        )
        form = FormularioGrupo(data={
            "name": "Agenda",
            "permissions": [permission.pk],
            "usuarios": [veterinarian.pk],
        })

        self.assertTrue(form.is_valid(), form.errors)
        group = form.save(commit=False)
        group.save()
        form.save_m2m()
        self.assertEqual(list(group.permissions.all()), [permission])
        self.assertTrue(group.user_set.filter(pk=veterinarian.pk).exists())

        veterinarian.last_name = "Actualizado"
        veterinarian.save()
        self.assertTrue(group.user_set.filter(pk=veterinarian.pk).exists())

    def test_group_views_require_permissions_and_save_members(self):
        admin = self.create_role_user("group-page-admin", "admin")
        veterinarian = self.create_role_user("group-page-vet", "veterinario")
        self.client.force_login(admin)

        group_list = self.client.get(reverse("grupo_list"))
        create_page = self.client.get(reverse("grupo_create"))
        self.assertEqual(group_list.status_code, 200)
        self.assertEqual(create_page.status_code, 200)

        response = self.client.post(reverse("grupo_create"), {
            "name": "Equipo temporal",
            "permissions": [],
            "usuarios": [veterinarian.pk],
        })
        self.assertEqual(response.status_code, 302)
        group = Group.objects.get(name="Equipo temporal")
        self.assertTrue(group.user_set.filter(pk=veterinarian.pk).exists())
        delete_url = reverse("grupo_delete", kwargs={"pk": group.pk})
        self.assertEqual(self.client.get(delete_url).status_code, 200)
        self.assertEqual(self.client.post(delete_url).status_code, 302)
        self.assertFalse(Group.objects.filter(pk=group.pk).exists())

        self.client.force_login(veterinarian)
        forbidden = self.client.get(reverse("grupo_list"))
        self.assertEqual(forbidden.status_code, 403)
        self.assertContains(forbidden, "Acceso denegado", status_code=403)
