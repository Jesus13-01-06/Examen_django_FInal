from django.urls import path
from . import views

urlpatterns = [
   path('', views.lista_ensayos, name='lista_ensayos'),

   path('login/', views.login_usuario, name='login'),
   path('logout/', views.logout_usuario, name='logout'),

   path('registro/investigador/', views.registro_investigador, name='registro_investigador'),
   path('registro/paciente/', views.registro_paciente, name='registro_paciente'),

   path('ensayos/crear/', views.crear_ensayo, name='crear_ensayo'),
   path('ensayos/busqueda/', views.busqueda_avanzada, name='busqueda_avanzada'),
   path('ensayos/<int:ensayo_id>/editar/', views.editar_ensayo, name='editar_ensayo'),
   path('ensayos/<int:ensayo_id>/eliminar/', views.eliminar_ensayo, name='eliminar_ensayo'),
]
