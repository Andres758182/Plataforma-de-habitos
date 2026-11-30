# Plataforma de Hábitos

## Integrantes
- Andres Alfonso Olvera Gonzalez – Expediente: 758182
- OMARA NICOLE CAMARA LEYVA – Expediente: 757320

## Descripción
Plataforma para registrar hábitos y dar seguimiento al bienestar de los usuarios. Usa MongoDB, Cassandra y Dgraph para guardar y consultar la información.

## Flujo de trabajo
Todo se corre desde la carpeta `src`, con el venv activado y después de `pip install -r requirements.txt`.

1. Levantar los contenedores de MongoDB, Cassandra y Dgraph.
2. Correr `python connect.py` para probar las conexiones.
3. Levantar la API con `uvicorn app:app` y dejarla corriendo.
4. En otra terminal, correr `python populate.py` para insertar los datos de los CSV (con las bases vacías).
5. Correr `python main.py` para ver el menú y elegir una consulta.

Para volver a cargar los datos, primero se vacían las bases:
- MongoDB: `docker exec -it <contenedor> mongosh habitos --eval "db.dropDatabase()"`
- Cassandra: `DROP KEYSPACE habitos;` en cqlsh

## API
Corre en `http://localhost:8000`. Las rutas están en `app.py`:
- `/users`, `/habits`, `/challenges`: GET, POST, PATCH y DELETE
- `/categories` y `/cities`: GET
- `/users/{id}/friends` y `/users/{id}/challenges/{reto_id}`: amigos y salir de un reto
- `/updates`: POST para registrar entradas e inscripciones
- `/mongo/...` y `/cassandra/...`: las consultas de cada base