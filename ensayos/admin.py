from django.contrib import admin

# Register your models here.
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, Investigador, Paciente, Farmaco, EnsayoClinico


class UsuarioAdmin(UserAdmin):
   fieldsets = UserAdmin.fieldsets + (
       ('Rol de la aplicación', {'fields': ('rol',)}),
   )

   add_fieldsets = UserAdmin.add_fieldsets + (
       ('Rol de la aplicación', {'fields': ('rol',)}),
   )


@admin.register(EnsayoClinico)
class EnsayoClinicoAdmin(admin.ModelAdmin):
   list_display = (
       'nombre',
       'farmaco',
       'nivel_seguimiento',
       'fecha_inicio',
       'fecha_fin',
       'activo',
       'creado_por',
   )
   filter_horizontal = ('pacientes',)


admin.site.register(Usuario, UsuarioAdmin)
admin.site.register(Investigador)
admin.site.register(Paciente)
admin.site.register(Farmaco)
