#!/usr/bin/env python3
import datetime
import random

from cassandra.query import BatchStatement

CREATE_KEYSPACE = """
        CREATE KEYSPACE IF NOT EXISTS {}
        WITH replication = {{ 'class': 'SimpleStrategy', 'replication_factor': {} }}
"""

# Tabla 1 (R1): retos_cumplidos_por_usuario
CREATE_RETOS_CUMPLIDOS_POR_USUARIO_TABLE = """
    CREATE TABLE IF NOT EXISTS retos_cumplidos_por_usuario (
        username TEXT,
        fecha_fin DATE,
        nombre_reto TEXT,
        fecha_inicio DATE,
        duracion_dias INT,
        nombre_habito TEXT,
        descripcion TEXT,
        PRIMARY KEY ((username), fecha_fin, nombre_reto)
    ) WITH CLUSTERING ORDER BY (fecha_fin DESC)
"""

# Tabla 2 (R2): entradas_por_usuario_y_habito
CREATE_ENTRADAS_POR_USUARIO_Y_HABITO_TABLE = """
    CREATE TABLE IF NOT EXISTS entradas_por_usuario_y_habito (
        username TEXT,
        nombre_habito TEXT,
        fecha_hora TIMESTAMP,
        estado TEXT,
        cantidad_actualizada FLOAT,
        PRIMARY KEY ((username), nombre_habito, fecha_hora)
    ) WITH CLUSTERING ORDER BY (nombre_habito ASC, fecha_hora DESC)
"""

# Tabla 3 (R3): inscripciones_por_usuario
CREATE_INSCRIPCIONES_POR_USUARIO_TABLE = """
    CREATE TABLE IF NOT EXISTS inscripciones_por_usuario (
        username TEXT,
        fecha_inscripcion TIMESTAMP,
        nombre_reto TEXT,
        categoria TEXT,
        duracion_dias INT,
        PRIMARY KEY ((username), fecha_inscripcion, nombre_reto)
    ) WITH CLUSTERING ORDER BY (fecha_inscripcion DESC)
"""

# Tabla 4 (R4): logros_por_usuario
CREATE_LOGROS_POR_USUARIO_TABLE = """
    CREATE TABLE IF NOT EXISTS logros_por_usuario (
        username TEXT,
        fecha_hora TIMESTAMP,
        titulo TEXT,
        descripcion TEXT,
        nombre_habito TEXT,
        PRIMARY KEY ((username), fecha_hora, titulo)
    ) WITH CLUSTERING ORDER BY (fecha_hora DESC)
"""

# Tabla 5 (R5): rachas_por_usuario
CREATE_RACHAS_POR_USUARIO_TABLE = """
    CREATE TABLE IF NOT EXISTS rachas_por_usuario (
        username TEXT,
        nombre_habito TEXT,
        fecha_fin DATE,
        fecha_inicio DATE,
        duracion_dias INT,
        PRIMARY KEY ((username), nombre_habito, fecha_fin)
    ) WITH CLUSTERING ORDER BY (nombre_habito ASC, fecha_fin DESC)
"""

# Tabla 6 (R6): entradas_por_usuario_y_fecha
CREATE_ENTRADAS_POR_USUARIO_Y_FECHA_TABLE = """
    CREATE TABLE IF NOT EXISTS entradas_por_usuario_y_fecha (
        username TEXT,
        fecha DATE,
        hora TIME,
        nombre_habito TEXT,
        cantidad_actualizada FLOAT,
        estado TEXT,
        PRIMARY KEY ((username), fecha, hora, nombre_habito)
    ) WITH CLUSTERING ORDER BY (fecha ASC, hora ASC)
"""

# Tabla 7 (R7): progreso_por_reto
CREATE_PROGRESO_POR_RETO_TABLE = """
    CREATE TABLE IF NOT EXISTS progreso_por_reto (
        username TEXT,
        nombre_reto TEXT,
        fecha DATE,
        cantidad_diaria FLOAT,
        porcentaje_cumplimiento FLOAT,
        estado_reto TEXT,
        PRIMARY KEY ((username), nombre_reto, fecha)
    ) WITH CLUSTERING ORDER BY (nombre_reto ASC, fecha ASC)
"""

# Tabla 8 (R8): ranking_por_reto
CREATE_RANKING_POR_RETO_TABLE = """
    CREATE TABLE IF NOT EXISTS ranking_por_reto (
        nombre_reto TEXT,
        fecha_hora_culminacion TIMESTAMP,
        username TEXT,
        PRIMARY KEY ((nombre_reto), fecha_hora_culminacion, username)
    ) WITH CLUSTERING ORDER BY (fecha_hora_culminacion ASC)
"""

# Consultas
# R1
SELECT_RETOS_CUMPLIDOS_POR_ANIO = """
    SELECT nombre_reto, fecha_inicio, fecha_fin, duracion_dias, nombre_habito, descripcion
    FROM retos_cumplidos_por_usuario
    WHERE username = ? AND fecha_fin >= ? AND fecha_fin <= ?
"""

# R2
SELECT_ENTRADAS_POR_HABITO_ULTIMO_MES = """
    SELECT fecha_hora, nombre_habito, cantidad_actualizada, estado
    FROM entradas_por_usuario_y_habito
    WHERE username = ? AND nombre_habito = ? AND fecha_hora >= ?
"""

# R3
SELECT_ULTIMAS_INSCRIPCIONES = """
    SELECT nombre_reto, categoria, fecha_inscripcion, duracion_dias
    FROM inscripciones_por_usuario
    WHERE username = ?
    LIMIT 5
"""

# R4
SELECT_LOGROS_ULTIMO_MES = """
    SELECT titulo, descripcion, fecha_hora, nombre_habito
    FROM logros_por_usuario
    WHERE username = ? AND fecha_hora >= ?
"""

# R5
SELECT_RACHAS_PASADAS = """
    SELECT fecha_inicio, fecha_fin, duracion_dias
    FROM rachas_por_usuario
    WHERE username = ? AND nombre_habito = ?
    LIMIT 10
"""

# R6
SELECT_ENTRADAS_POR_FECHA = """
    SELECT hora, nombre_habito, cantidad_actualizada, estado
    FROM entradas_por_usuario_y_fecha
    WHERE username = ? AND fecha = ?
"""

# R7
SELECT_PROGRESO_RETO = """
    SELECT fecha, cantidad_diaria, porcentaje_cumplimiento, estado_reto
    FROM progreso_por_reto
    WHERE username = ? AND nombre_reto = ?
"""

# R8
SELECT_RANKING_RETO = """
    SELECT username, fecha_hora_culminacion
    FROM ranking_por_reto
    WHERE nombre_reto = ?
    LIMIT 5
"""

# Datos de ejemplo
USUARIOS = ['andres', 'sofia', 'luis', 'caro', 'diego', 'valeria', 'omara', 'santiago']

# (nombre del hábito, categoría, meta diaria)
HABITOS = [
    ('gimnasio', 'ejercicio', 60),
    ('correr', 'ejercicio', 5),
    ('pasos', 'ejercicio', 10000),
    ('agua', 'bienestar', 8),
    ('dormir', 'bienestar', 8),
    ('fruta', 'bienestar', 3),
    ('lavar dientes', 'higiene', 3),
    ('bañarse', 'higiene', 1),
    ('hacer la cama', 'higiene', 1),
]

# (nombre del reto, hábito, categoría, duración en días, descripción)
RETOS = [
    ('Pasos de noviembre', 'pasos', 'ejercicio', 30, 'Caminar 10,000 pasos diarios por 30 días'),
    ('Corre 5k', 'correr', 'ejercicio', 14, 'Correr 5 km diarios por 14 días'),
    ('Hidratación total', 'agua', 'bienestar', 21, 'Tomar 8 vasos de agua diarios por 21 días'),
    ('Dormir 8 horas', 'dormir', 'bienestar', 21, 'Dormir 8 horas diarias por 21 días'),
    ('Fruta diaria', 'fruta', 'bienestar', 14, 'Comer 3 porciones de fruta diarias por 14 días'),
    ('Cama hecha', 'hacer la cama', 'higiene', 7, 'Hacer la cama todos los días por 7 días'),
]


def execute_batch(session, stmt, data):
    batch_size = 10
    for i in range(0, len(data), batch_size):
        batch = BatchStatement()
        for item in data[i : i+batch_size]:
            batch.add(stmt, item)
        session.execute(batch)


def bulk_insert(session):
    # Prepare statements
    retos_cumplidos_stmt = session.prepare("INSERT INTO retos_cumplidos_por_usuario (username, fecha_fin, nombre_reto, fecha_inicio, duracion_dias, nombre_habito, descripcion) VALUES (?, ?, ?, ?, ?, ?, ?)")
    entradas_habito_stmt = session.prepare("INSERT INTO entradas_por_usuario_y_habito (username, nombre_habito, fecha_hora, estado, cantidad_actualizada) VALUES (?, ?, ?, ?, ?)")
    inscripciones_stmt = session.prepare("INSERT INTO inscripciones_por_usuario (username, fecha_inscripcion, nombre_reto, categoria, duracion_dias) VALUES (?, ?, ?, ?, ?)")
    logros_stmt = session.prepare("INSERT INTO logros_por_usuario (username, fecha_hora, titulo, descripcion, nombre_habito) VALUES (?, ?, ?, ?, ?)")
    rachas_stmt = session.prepare("INSERT INTO rachas_por_usuario (username, nombre_habito, fecha_fin, fecha_inicio, duracion_dias) VALUES (?, ?, ?, ?, ?)")
    entradas_fecha_stmt = session.prepare("INSERT INTO entradas_por_usuario_y_fecha (username, fecha, hora, nombre_habito, cantidad_actualizada, estado) VALUES (?, ?, ?, ?, ?, ?)")
    progreso_stmt = session.prepare("INSERT INTO progreso_por_reto (username, nombre_reto, fecha, cantidad_diaria, porcentaje_cumplimiento, estado_reto) VALUES (?, ?, ?, ?, ?, ?)")
    ranking_stmt = session.prepare("INSERT INTO ranking_por_reto (nombre_reto, fecha_hora_culminacion, username) VALUES (?, ?, ?)")

    hoy = datetime.date.today()

    retos_cumplidos_data = []
    entradas_habito_data = []
    inscripciones_data = []
    logros_data = []
    rachas_data = []
    entradas_fecha_data = []
    progreso_data = []
    ranking_data = []

    for username in USUARIOS:
        habitos_usuario = random.sample(HABITOS, 4)

        for nombre_habito, categoria, meta in habitos_usuario:
            # Entradas de los últimos 30 días: una en la mañana y otra en la noche
            for dias_atras in range(30):
                fecha = hoy - datetime.timedelta(days=dias_atras)
                cantidad = 0
                for hora in [random.randint(7, 12), random.randint(18, 22)]:
                    cantidad += random.randint(0, meta)
                    estado = 'cumplida' if cantidad >= meta else 'pendiente'
                    hora_entrada = datetime.time(hora, random.randint(0, 59))
                    fecha_hora = datetime.datetime.combine(fecha, hora_entrada)
                    entradas_habito_data.append((username, nombre_habito, fecha_hora, estado, cantidad))
                    entradas_fecha_data.append((username, fecha, hora_entrada, nombre_habito, cantidad, estado))

            # Rachas pasadas de los últimos 6 meses
            inicio = hoy - datetime.timedelta(days=180)
            while inicio < hoy:
                duracion = random.randint(2, 20)
                fin = inicio + datetime.timedelta(days=duracion - 1)
                if fin >= hoy:
                    break
                rachas_data.append((username, nombre_habito, fin, inicio, duracion))

                # Logro por cada racha de 7 o 14 días
                for dias_logro in [7, 14]:
                    if duracion >= dias_logro:
                        dia_logro = inicio + datetime.timedelta(days=dias_logro - 1)
                        fecha_hora = datetime.datetime.combine(dia_logro, datetime.time(21, random.randint(0, 59)))
                        titulo = f"{dias_logro} días de {nombre_habito}"
                        descripcion = f"Cumpliste tu meta de {nombre_habito} {dias_logro} días seguidos"
                        logros_data.append((username, fecha_hora, titulo, descripcion, nombre_habito))

                inicio = fin + datetime.timedelta(days=random.randint(1, 7))

        # Retos: cada usuario se inscribe a todos los retos
        for nombre_reto, nombre_habito, categoria, duracion, descripcion in RETOS:
            meta = [h[2] for h in HABITOS if h[0] == nombre_habito][0]
            fecha_inscripcion = datetime.datetime.combine(
                hoy - datetime.timedelta(days=random.randint(5, 365)),
                datetime.time(random.randint(7, 22), random.randint(0, 59)),
            )
            inscripciones_data.append((username, fecha_inscripcion, nombre_reto, categoria, duracion))

            # Progreso diario: el reto se cumple al juntar la meta total (meta diaria x duración)
            meta_total = meta * duracion
            acumulado = 0
            ritmo = random.uniform(0.8, 1.3)
            for dia in range(duracion):
                fecha = fecha_inscripcion.date() + datetime.timedelta(days=dia)
                if fecha > hoy:
                    break
                cantidad_diaria = round(meta * ritmo * random.uniform(0.8, 1.2))
                acumulado += cantidad_diaria
                porcentaje = round(min(acumulado / meta_total * 100, 100), 1)

                if porcentaje >= 100:
                    estado_reto = 'cumplido'
                elif dia == duracion - 1:
                    estado_reto = 'no cumplido'
                else:
                    estado_reto = 'en curso'
                progreso_data.append((username, nombre_reto, fecha, cantidad_diaria, porcentaje, estado_reto))

                if estado_reto == 'cumplido':
                    fecha_hora_culminacion = datetime.datetime.combine(fecha, datetime.time(random.randint(7, 22), random.randint(0, 59)))
                    retos_cumplidos_data.append((username, fecha, nombre_reto, fecha_inscripcion.date(), duracion, nombre_habito, descripcion))
                    ranking_data.append((nombre_reto, fecha_hora_culminacion, username))
                    break

    # Execute batch inserts
    execute_batch(session, retos_cumplidos_stmt, retos_cumplidos_data)
    execute_batch(session, entradas_habito_stmt, entradas_habito_data)
    execute_batch(session, inscripciones_stmt, inscripciones_data)
    execute_batch(session, logros_stmt, logros_data)
    execute_batch(session, rachas_stmt, rachas_data)
    execute_batch(session, entradas_fecha_stmt, entradas_fecha_data)
    execute_batch(session, progreso_stmt, progreso_data)
    execute_batch(session, ranking_stmt, ranking_data)


def create_keyspace(session, keyspace, replication_factor):
    session.execute(CREATE_KEYSPACE.format(keyspace, replication_factor))


def create_schema(session):
    session.execute(CREATE_RETOS_CUMPLIDOS_POR_USUARIO_TABLE)
    session.execute(CREATE_ENTRADAS_POR_USUARIO_Y_HABITO_TABLE)
    session.execute(CREATE_INSCRIPCIONES_POR_USUARIO_TABLE)
    session.execute(CREATE_LOGROS_POR_USUARIO_TABLE)
    session.execute(CREATE_RACHAS_POR_USUARIO_TABLE)
    session.execute(CREATE_ENTRADAS_POR_USUARIO_Y_FECHA_TABLE)
    session.execute(CREATE_PROGRESO_POR_RETO_TABLE)
    session.execute(CREATE_RANKING_POR_RETO_TABLE)


# R1: Retos cumplidos por un usuario en un año
def get_retos_cumplidos(session, username, anio):
    stmt = session.prepare(SELECT_RETOS_CUMPLIDOS_POR_ANIO)
    rows = session.execute(stmt, [username, datetime.date(anio, 1, 1), datetime.date(anio, 12, 31)])

    print(f"\n=== Retos cumplidos por {username} en {anio} ===")
    for row in rows:
        print(f"Reto: {row.nombre_reto}")
        print(f"  - Hábito: {row.nombre_habito}")
        print(f"  - Inicio: {row.fecha_inicio}")
        print(f"  - Fin: {row.fecha_fin}")
        print(f"  - Duración: {row.duracion_dias} días")
        print(f"  - Descripción: {row.descripcion}")
        print()


# R2: Entradas de un usuario en un hábito durante el último mes
def get_entradas_habito_ultimo_mes(session, username, nombre_habito):
    hace_un_mes = datetime.datetime.now() - datetime.timedelta(days=30)
    stmt = session.prepare(SELECT_ENTRADAS_POR_HABITO_ULTIMO_MES)
    rows = session.execute(stmt, [username, nombre_habito, hace_un_mes])

    print(f"\n=== Entradas de {username} en {nombre_habito} (último mes) ===")
    for row in rows:
        print(f"{row.fecha_hora:%Y-%m-%d %H:%M}  |  cantidad: {row.cantidad_actualizada:g}  |  {row.estado}")


# R3: Últimos 5 retos a los que se inscribió un usuario
def get_ultimas_inscripciones(session, username):
    stmt = session.prepare(SELECT_ULTIMAS_INSCRIPCIONES)
    rows = session.execute(stmt, [username])

    print(f"\n=== Últimos retos inscritos por {username} ===")
    for row in rows:
        print(f"Reto: {row.nombre_reto}")
        print(f"  - Categoría: {row.categoria}")
        print(f"  - Fecha de inscripción: {row.fecha_inscripcion:%Y-%m-%d %H:%M}")
        print(f"  - Duración: {row.duracion_dias} días")
        print()


# R4: Logros ganados por un usuario en el último mes
def get_logros_ultimo_mes(session, username):
    hace_un_mes = datetime.datetime.now() - datetime.timedelta(days=30)
    stmt = session.prepare(SELECT_LOGROS_ULTIMO_MES)
    rows = session.execute(stmt, [username, hace_un_mes])

    print(f"\n=== Logros de {username} (último mes) ===")
    for row in rows:
        print(f"Logro: {row.titulo}")
        print(f"  - Descripción: {row.descripcion}")
        print(f"  - Hábito: {row.nombre_habito}")
        print(f"  - Fecha: {row.fecha_hora:%Y-%m-%d %H:%M}")
        print()


# R5: Últimas 10 rachas de un usuario en un hábito
def get_rachas_pasadas(session, username, nombre_habito):
    stmt = session.prepare(SELECT_RACHAS_PASADAS)
    rows = session.execute(stmt, [username, nombre_habito])

    print(f"\n=== Rachas pasadas de {username} en {nombre_habito} ===")
    for row in rows:
        print(f"{row.fecha_inicio} a {row.fecha_fin}  |  {row.duracion_dias} días")


# R6: Entradas de un usuario en una fecha
def get_entradas_por_fecha(session, username, fecha):
    fecha = datetime.datetime.strptime(fecha, "%Y-%m-%d").date()
    stmt = session.prepare(SELECT_ENTRADAS_POR_FECHA)
    rows = session.execute(stmt, [username, fecha])

    print(f"\n=== Entradas de {username} el {fecha} ===")
    for row in rows:
        print(f"{row.hora.hour:02d}:{row.hora.minute:02d}  |  {row.nombre_habito}  |  cantidad: {row.cantidad_actualizada:g}  |  {row.estado}")


# R7: Progreso diario de un usuario en un reto
def get_progreso_reto(session, username, nombre_reto):
    stmt = session.prepare(SELECT_PROGRESO_RETO)
    rows = session.execute(stmt, [username, nombre_reto])

    print(f"\n=== Progreso de {username} en {nombre_reto} ===")
    for row in rows:
        print(f"{row.fecha}  |  cantidad: {row.cantidad_diaria:g}  |  {row.porcentaje_cumplimiento:g}%  |  {row.estado_reto}")


# R8: Primeros 5 usuarios en cumplir un reto
def get_ranking_reto(session, nombre_reto):
    stmt = session.prepare(SELECT_RANKING_RETO)
    rows = session.execute(stmt, [nombre_reto])

    print(f"\n=== Primeros en cumplir {nombre_reto} ===")
    for posicion, row in enumerate(rows, start=1):
        print(f"{posicion}. {row.username}  |  {row.fecha_hora_culminacion:%Y-%m-%d %H:%M}")