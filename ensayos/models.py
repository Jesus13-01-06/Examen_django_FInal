from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import AbstractUser


class Usuario(AbstractUser):
   INVESTIGADOR = 1
   PACIENTE = 2

   ROLES = (
       (INVESTIGADOR, 'Investigador'),
       (PACIENTE, 'Paciente'),
   )

   rol = models.PositiveSmallIntegerField(
       choices=ROLES,
       null=True,
       blank=True
   )

   def es_investigador(self):
       return self.rol == self.INVESTIGADOR

   def es_paciente(self):
       return self.rol == self.PACIENTE


class Investigador(models.Model):
   usuario = models.OneToOneField(
       Usuario,
       on_delete=models.CASCADE,
       related_name='investigador'
   )

   def __str__(self):
       return self.usuario.username


class Paciente(models.Model):
   usuario = models.OneToOneField(
       Usuario,
       on_delete=models.CASCADE,
       related_name='paciente'
   )
   edad = models.IntegerField()

   def __str__(self):
       return self.usuario.username


class Farmaco(models.Model):
   nombre = models.CharField(max_length=100)
   apto_para_ensayos = models.BooleanField()

   def __str__(self):
       return self.nombre


class EnsayoClinico(models.Model):
   nombre = models.CharField(max_length=100)
   descripcion = models.TextField()
   farmaco = models.ForeignKey(Farmaco, on_delete=models.CASCADE)
   pacientes = models.ManyToManyField(Paciente, related_name='ensayos')
   nivel_seguimiento = models.IntegerField()
   fecha_inicio = models.DateField()
   fecha_fin = models.DateField()
   activo = models.BooleanField(default=True)
   creado_por = models.ForeignKey(Investigador, on_delete=models.CASCADE)

   def __str__(self):
       return self.nombre
