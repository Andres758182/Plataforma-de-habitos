# Plataforma de Hábitos

## Integrantes
- Andres Alfonso Olvera Gonzalez – Expediente: 758182
- OMARA NICOLE CAMARA LEYVA – Expediente: 757320

## Descripción
Plataforma para registrar hábitos y dar seguimiento al bienestar de los usuarios. Usa MongoDB, Cassandra y Dgraph para guardar y consultar la información.

## Flujo de trabajo
Todo se corre desde la carpeta `src`, con el venv activado y después de `pip install -r requirements.txt`.

# Install and activate virtual env (Windows)
py -3.10 -m pip install virtualenv
py -3.10 -m venv ./venv
.\venv\Scripts\Activate.ps1

# Install project python requirements
py -3.10 -m pip install -r requirements.txt

### Contenedore
docker run --name cassandradb -p 9042:9042 -d cassandra
docker run --name dgraph -d -p 8080:8080 -p 9080:9080 dgraph/standalone
docker run --name mongodb -d -p 27017:27017 mongo

### Comandos
cd src
py -3.10 main.py


## API
Corre en `http://localhost:8000`. Las rutas están en `app.py`:
- `/users`, `/habits`, `/challenges`: GET, POST, PATCH y DELETE
- `/categories` y `/cities`: GET
- `/users/{id}/friends` y `/users/{id}/challenges/{reto_id}`: amigos y salir de un reto
- `/updates`: POST para registrar entradas e inscripciones
- `/mongo/...` y `/cassandra/...`: las consultas de cada base