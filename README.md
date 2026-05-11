# Examen Django - CRUD y sesiones

## Instalación

```bash
python3 -m venv myvenv
source myvenv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata ensayos/fixtures/datos.json
python manage.py runserver
En Windows:
py -m venv myvenv
.\myvenv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata ensayos/fixtures/datos.json
python manage.py runserver
Usuarios de prueba
Investigador
Usuario: investigador1
Contraseña: 1234
Pacientes
Usuario: paciente1
Contraseña: 1234
Usuario: paciente2
Contraseña: 1234
URLs principales
/login/
/logout/
/registro/investigador/
/registro/paciente/
/ensayos/crear/
/ensayos/busqueda/
/
Funcionalidades
Registro de investigadores.
Registro de pacientes con edad.
Login y logout.
CRUD de ensayos clínicos.
Validaciones en servidor.
Búsqueda avanzada.
Restricción por usuario logueado.
Fixtures con grupos, permisos y datos de prueba.
Debugger configurado con .vscode/launch.json.

---

# 22. Comandos finales de Git

Primero comprueba estado:

```bash
git status
