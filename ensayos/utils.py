from django.contrib.auth.models import Group, Permission


def crear_grupos_y_permisos():
   grupo_pacientes, creado = Group.objects.get_or_create(name='Pacientes')
   grupo_investigadores, creado = Group.objects.get_or_create(name='Investigadores')

   permisos_paciente = Permission.objects.filter(
       content_type__app_label='ensayos',
       codename__in=[
           'view_ensayoclinico',
           'view_farmaco',
       ]
   )

   grupo_pacientes.permissions.set(permisos_paciente)

   permisos_investigador = Permission.objects.filter(
       content_type__app_label='ensayos',
       codename__in=[
           'add_ensayoclinico',
           'view_ensayoclinico',
           'change_ensayoclinico',
           'delete_ensayoclinico',
           'view_farmaco',
           'view_paciente',
       ]
   )

   grupo_investigadores.permissions.set(permisos_investigador)
