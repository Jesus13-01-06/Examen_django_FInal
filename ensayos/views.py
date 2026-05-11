from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required, permission_required
from django.http import HttpResponseForbidden
from django.db.models import Q

from .models import Usuario, Investigador, Paciente, EnsayoClinico
from .forms import (
   RegistroInvestigadorForm,
   RegistroPacienteForm,
   EnsayoClinicoForm,
   BusquedaEnsayoForm,
)


def login_usuario(request):
   if request.method == 'POST':
       formulario = AuthenticationForm(request, data=request.POST)

       if formulario.is_valid():
           usuario = formulario.get_user()
           login(request, usuario)
           return redirect('lista_ensayos')
   else:
       formulario = AuthenticationForm()

   return render(request, 'ensayos/login.html', {
       'formulario': formulario
   })


@login_required
def logout_usuario(request):
   logout(request)
   return redirect('login')


def registro_investigador(request):
   if request.method == 'POST':
       formulario = RegistroInvestigadorForm(request.POST)

       if formulario.is_valid():
           formulario.save()
           return redirect('login')
   else:
       formulario = RegistroInvestigadorForm()

   return render(request, 'ensayos/registro.html', {
       'formulario': formulario,
       'titulo': 'Registro de investigador'
   })


def registro_paciente(request):
   if request.method == 'POST':
       formulario = RegistroPacienteForm(request.POST)

       if formulario.is_valid():
           formulario.save()
           return redirect('login')
   else:
       formulario = RegistroPacienteForm()

   return render(request, 'ensayos/registro.html', {
       'formulario': formulario,
       'titulo': 'Registro de paciente'
   })


@login_required
def lista_ensayos(request):
   ensayos = EnsayoClinico.objects.select_related(
       'farmaco',
       'creado_por',
       'creado_por__usuario'
   ).prefetch_related(
       'pacientes',
       'pacientes__usuario'
   )

   if request.user.rol == Usuario.INVESTIGADOR:
       investigador = get_object_or_404(Investigador, usuario=request.user)
       ensayos = ensayos.filter(creado_por=investigador)

   elif request.user.rol == Usuario.PACIENTE:
       paciente = get_object_or_404(Paciente, usuario=request.user)
       ensayos = ensayos.filter(pacientes=paciente)

   else:
       ensayos = EnsayoClinico.objects.none()

   return render(request, 'ensayos/lista_ensayos.html', {
       'ensayos': ensayos.distinct()
   })


@login_required
@permission_required('ensayos.add_ensayoclinico', login_url='login')
def crear_ensayo(request):
   if not hasattr(request.user, 'investigador'):
       return HttpResponseForbidden('Solo los investigadores pueden crear ensayos.')

   investigador = request.user.investigador

   if request.method == 'POST':
       formulario = EnsayoClinicoForm(request.POST)

       if formulario.is_valid():
           ensayo = formulario.save(commit=False)
           ensayo.creado_por = investigador
           ensayo.save()
           formulario.save_m2m()
           return redirect('lista_ensayos')
   else:
       formulario = EnsayoClinicoForm()

   return render(request, 'ensayos/ensayo_form.html', {
       'formulario': formulario,
       'titulo': 'Crear ensayo clínico'
   })


@login_required
def busqueda_avanzada(request):
   ensayos = EnsayoClinico.objects.select_related(
       'farmaco',
       'creado_por',
       'creado_por__usuario'
   ).prefetch_related(
       'pacientes',
       'pacientes__usuario'
   )

   # Restricción por usuario logueado.
   if request.user.rol == Usuario.INVESTIGADOR:
       investigador = get_object_or_404(Investigador, usuario=request.user)
       ensayos = ensayos.filter(creado_por=investigador)

   elif request.user.rol == Usuario.PACIENTE:
       paciente = get_object_or_404(Paciente, usuario=request.user)
       ensayos = ensayos.filter(pacientes=paciente)

   else:
       ensayos = EnsayoClinico.objects.none()

   formulario = BusquedaEnsayoForm(request.GET or None)

   if formulario.is_valid():
       texto = formulario.cleaned_data.get('texto')
       fecha_desde = formulario.cleaned_data.get('fecha_desde')
       fecha_hasta = formulario.cleaned_data.get('fecha_hasta')
       nivel_mayor = formulario.cleaned_data.get('nivel_mayor')
       pacientes = formulario.cleaned_data.get('pacientes')
       solo_activos = formulario.cleaned_data.get('solo_activos')

       if texto:
           ensayos = ensayos.filter(
               Q(nombre__icontains=texto) |
               Q(descripcion__icontains=texto)
           )

       if fecha_desde:
           ensayos = ensayos.filter(fecha_inicio__gte=fecha_desde)

       if fecha_hasta:
           ensayos = ensayos.filter(fecha_inicio__lte=fecha_hasta)

       if nivel_mayor is not None:
           ensayos = ensayos.filter(nivel_seguimiento__gt=nivel_mayor)

       if pacientes:
           ensayos = ensayos.filter(pacientes__in=pacientes)

       if solo_activos:
           ensayos = ensayos.filter(activo=True)

   return render(request, 'ensayos/busqueda_avanzada.html', {
       'formulario': formulario,
       'ensayos': ensayos.distinct()
   })


@login_required
@permission_required('ensayos.change_ensayoclinico', login_url='login')
def editar_ensayo(request, ensayo_id):
   ensayo = get_object_or_404(EnsayoClinico, id=ensayo_id)

   if not hasattr(request.user, 'investigador'):
       return HttpResponseForbidden('Solo los investigadores pueden editar ensayos.')

   if ensayo.creado_por != request.user.investigador:
       return HttpResponseForbidden('No puedes editar un ensayo que no has creado.')

   if request.method == 'POST':
       formulario = EnsayoClinicoForm(
           request.POST,
           instance=ensayo,
           es_edicion=True
       )

       if formulario.is_valid():
           formulario.save()
           return redirect('lista_ensayos')
   else:
       formulario = EnsayoClinicoForm(
           instance=ensayo,
           es_edicion=True
       )

   return render(request, 'ensayos/ensayo_form.html', {
       'formulario': formulario,
       'titulo': 'Editar ensayo clínico'
   })


@login_required
@permission_required('ensayos.delete_ensayoclinico', login_url='login')
def eliminar_ensayo(request, ensayo_id):
   ensayo = get_object_or_404(EnsayoClinico, id=ensayo_id)

   if not hasattr(request.user, 'investigador'):
       return HttpResponseForbidden('Solo los investigadores pueden eliminar ensayos.')

   if ensayo.creado_por != request.user.investigador:
       return HttpResponseForbidden('No puedes eliminar un ensayo que no has creado.')

   if request.method == 'POST':
       ensayo.delete()
       return redirect('lista_ensayos')

   return render(request, 'ensayos/confirmar_eliminar.html', {
       'ensayo': ensayo
   })
