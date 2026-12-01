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
Inicia la API desde otra terminal, después de levantar los contenedores:

```powershell
cd src
py -3.10 -m uvicorn app:app --reload o python -m uvicorn app:app --reload
```

El menú usa esta API para consultar las bases de datos. Cada consulta se envía
como `POST /queries/{nombre_consulta}` con sus parámetros en un objeto JSON.
Los catálogos que alimentan los submenús se obtienen mediante
`GET /catalogs/{users|habits|challenges|categories|cities}`.

Para la interfaz web también están `GET /catalogs/habits?user_id=u1` (los hábitos
de un usuario con su categoría y meta) y `GET /catalogs/challenges?title=Corre 5k`
(los datos de un reto). La API tiene CORS activado para poder llamarla desde el navegador.

La URL base se puede cambiar con la variable de entorno `API_BASE_URL`
(predeterminada: `http://localhost:8000`).

## Interfaz web
Está en la carpeta `public` (HTML, CSS y JavaScript, sin frameworks). Con la API corriendo,
abre `public/index.html` en el navegador, o sírvela desde otra terminal:

```powershell
cd public
py -3.10 -m http.server 5500
```

y entra a `http://localhost:5500`. La app solo consulta: "Ver como" cambia de quién se ven los datos.
