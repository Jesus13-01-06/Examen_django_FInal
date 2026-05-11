from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group
from datetime import date

from .models import (
   Usuario,
   Investigador,
   Paciente,
   Farmaco,
   EnsayoClinico,
)

from .utils import crear_grupos_y_permisos


class RegistroInvestigadorForm(UserCreationForm):
   class Meta:
       model = Usuario
       fields = [
           'username',
           'first_name',
           'last_name',
           'email',
           'password1',
           'password2',
       ]

   def save(self, commit=True):
       usuario = super().save(commit=False)
       usuario.rol = Usuario.INVESTIGADOR

       if commit:
           usuario.save()

           Investigador.objects.create(usuario=usuario)

           crear_grupos_y_permisos()
           grupo = Group.objects.get(name='Investigadores')
           usuario.groups.add(grupo)

       return usuario


class RegistroPacienteForm(UserCreationForm):
   edad = forms.IntegerField(
       min_value=0,
       label='Edad'
   )

   class Meta:
       model = Usuario
       fields = [
           'username',
           'first_name',
           'last_name',
           'email',
           'edad',
           'password1',
           'password2',
       ]

   def save(self, commit=True):
       usuario = super().save(commit=False)
       usuario.rol = Usuario.PACIENTE

       if commit:
           usuario.save()

           Paciente.objects.create(
               usuario=usuario,
               edad=self.cleaned_data['edad']
           )

           crear_grupos_y_permisos()
           grupo = Group.objects.get(name='Pacientes')
           usuario.groups.add(grupo)

       return usuario


class EnsayoClinicoForm(forms.ModelForm):
   class Meta:
       model = EnsayoClinico
       fields = [
           'nombre',
           'descripcion',
           'farmaco',
           'pacientes',
           'nivel_seguimiento',
           'fecha_inicio',
           'fecha_fin',
           'activo',
       ]

       widgets = {
           'descripcion': forms.Textarea(attrs={
               'rows': 5,
               'placeholder': 'Introduce una descripción de al menos 100 caracteres'
           }),
           'fecha_inicio': forms.DateInput(attrs={
               'type': 'date'
           }),
           'fecha_fin': forms.DateInput(attrs={
               'type': 'date'
           }),
           'pacientes': forms.SelectMultiple(),
       }

   def __init__(self, *args, **kwargs):
       self.es_edicion = kwargs.pop('es_edicion', False)
       super().__init__(*args, **kwargs)

   def clean(self):
       cleaned_data = super().clean()

       nombre = cleaned_data.get('nombre')
       descripcion = cleaned_data.get('descripcion')
       farmaco = cleaned_data.get('farmaco')
       pacientes = cleaned_data.get('pacientes')
       nivel_seguimiento = cleaned_data.get('nivel_seguimiento')
       fecha_inicio = cleaned_data.get('fecha_inicio')
       fecha_fin = cleaned_data.get('fecha_fin')

       # 1. Nombre único.
       if nombre:
           ensayos_mismo_nombre = EnsayoClinico.objects.filter(nombre__iexact=nombre)

           if self.instance.pk:
               ensayos_mismo_nombre = ensayos_mismo_nombre.exclude(pk=self.instance.pk)

           if ensayos_mismo_nombre.exists():
               self.add_error('nombre', 'Ya existe un ensayo clínico con ese nombre.')

       # 2. Descripción mínimo 100 caracteres.
       if descripcion and len(descripcion) < 100:
           self.add_error('descripcion', 'La descripción debe tener al menos 100 caracteres.')

       # 3. Fármaco apto.
       if farmaco and not farmaco.apto_para_ensayos:
           self.add_error('farmaco', 'El fármaco seleccionado no es apto para ensayos.')

       # 4. Pacientes mayores de edad.
       if pacientes:
           for paciente in pacientes:
               if paciente.edad < 18:
                   self.add_error(
                       'pacientes',
                       f'El paciente {paciente} no es mayor de edad.'
                   )

       # 5. Nivel de seguimiento entre 0 y 10.
       if nivel_seguimiento is not None:
           if nivel_seguimiento < 0 or nivel_seguimiento > 10:
               self.add_error(
                   'nivel_seguimiento',
                   'El nivel de seguimiento debe estar entre 0 y 10.'
               )

       # 6. Fecha inicio menor que fecha fin.
       if fecha_inicio and fecha_fin:
           if fecha_inicio >= fecha_fin:
               self.add_error(
                   'fecha_inicio',
                   'La fecha de inicio debe ser anterior a la fecha de fin.'
               )

       # 7. Fecha fin mayor o igual a hoy.
       # Esta validación se aplica al crear, pero NO al editar.
       if not self.es_edicion:
           if fecha_fin and fecha_fin < date.today():
               self.add_error(
                   'fecha_fin',
                   'La fecha de fin debe ser igual o posterior a hoy.'
               )

       return cleaned_data


class BusquedaEnsayoForm(forms.Form):
   texto = forms.CharField(
       required=False,
       label='Texto en nombre o descripción'
   )

   fecha_desde = forms.DateField(
       required=False,
       label='Fecha inicio desde',
       widget=forms.DateInput(attrs={'type': 'date'})
   )

   fecha_hasta = forms.DateField(
       required=False,
       label='Fecha inicio hasta',
       widget=forms.DateInput(attrs={'type': 'date'})
   )

   nivel_mayor = forms.IntegerField(
       required=False,
       label='Nivel de seguimiento mayor que'
   )

   pacientes = forms.ModelMultipleChoiceField(
       queryset=Paciente.objects.all(),
       required=False,
       label='Pacientes',
       widget=forms.SelectMultiple()
   )

   solo_activos = forms.BooleanField(
       required=False,
       label='Mostrar solo ensayos activos'
   )
