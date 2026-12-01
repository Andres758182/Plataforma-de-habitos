#!/usr/bin/env python3
import datetime

from cassandra.query import BatchStatement
from cassandra.util import Date, Time

class ResourcesCassandra:
    def __init__(self, session):
        self.session = session

    CREATE_KEYSPACE = """
            CREATE KEYSPACE IF NOT EXISTS {}
            WITH replication = {{ 'class': 'SimpleStrategy', 'replication_factor': {} }}
    """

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

    CREATE_RANKING_POR_RETO_TABLE = """
        CREATE TABLE IF NOT EXISTS ranking_por_reto (
            nombre_reto TEXT,
            fecha_hora_culminacion TIMESTAMP,
            username TEXT,
            PRIMARY KEY ((nombre_reto), fecha_hora_culminacion, username)
        ) WITH CLUSTERING ORDER BY (fecha_hora_culminacion ASC)
    """

    SELECT_RETOS_CUMPLIDOS_POR_ANIO = """
        SELECT nombre_reto, fecha_inicio, fecha_fin, duracion_dias, nombre_habito, descripcion
        FROM retos_cumplidos_por_usuario
        WHERE username = ? AND fecha_fin >= ? AND fecha_fin <= ?
    """

    SELECT_ENTRADAS_POR_HABITO_ULTIMO_MES = """
        SELECT fecha_hora, nombre_habito, cantidad_actualizada, estado
        FROM entradas_por_usuario_y_habito
        WHERE username = ? AND nombre_habito = ? AND fecha_hora >= ?
    """

    SELECT_ULTIMAS_INSCRIPCIONES = """
        SELECT nombre_reto, categoria, fecha_inscripcion, duracion_dias
        FROM inscripciones_por_usuario
        WHERE username = ?
        LIMIT 5
    """

    SELECT_LOGROS_ULTIMO_MES = """
        SELECT titulo, descripcion, fecha_hora, nombre_habito
        FROM logros_por_usuario
        WHERE username = ? AND fecha_hora >= ?
    """

    SELECT_RACHAS_PASADAS = """
        SELECT fecha_inicio, fecha_fin, duracion_dias
        FROM rachas_por_usuario
        WHERE username = ? AND nombre_habito = ?
        LIMIT 10
    """

    SELECT_ENTRADAS_POR_FECHA = """
        SELECT hora, nombre_habito, cantidad_actualizada, estado
        FROM entradas_por_usuario_y_fecha
        WHERE username = ? AND fecha = ?
    """

    SELECT_PROGRESO_RETO = """
        SELECT fecha, cantidad_diaria, porcentaje_cumplimiento, estado_reto
        FROM progreso_por_reto
        WHERE username = ? AND nombre_reto = ?
    """

    SELECT_RANKING_RETO = """
        SELECT username, fecha_hora_culminacion
        FROM ranking_por_reto
        WHERE nombre_reto = ?
        LIMIT 5
    """

    def execute_batch(self, stmt, data):
        batch_size = 10
        for i in range(0, len(data), batch_size):
            batch = BatchStatement()
            for item in data[i : i+batch_size]:
                batch.add(stmt, item)
            self.session.execute(batch)

    def bulk_insert(self, usuarios, categorias, habitos, retos, updates):
        # Prepare statements
        retos_cumplidos_stmt = self.session.prepare("INSERT INTO retos_cumplidos_por_usuario (username, fecha_fin, nombre_reto, fecha_inicio, duracion_dias, nombre_habito, descripcion) VALUES (?, ?, ?, ?, ?, ?, ?)")
        entradas_habito_stmt = self.session.prepare("INSERT INTO entradas_por_usuario_y_habito (username, nombre_habito, fecha_hora, estado, cantidad_actualizada) VALUES (?, ?, ?, ?, ?)")
        inscripciones_stmt = self.session.prepare("INSERT INTO inscripciones_por_usuario (username, fecha_inscripcion, nombre_reto, categoria, duracion_dias) VALUES (?, ?, ?, ?, ?)")
        logros_stmt = self.session.prepare("INSERT INTO logros_por_usuario (username, fecha_hora, titulo, descripcion, nombre_habito) VALUES (?, ?, ?, ?, ?)")
        rachas_stmt = self.session.prepare("INSERT INTO rachas_por_usuario (username, nombre_habito, fecha_fin, fecha_inicio, duracion_dias) VALUES (?, ?, ?, ?, ?)")
        entradas_fecha_stmt = self.session.prepare("INSERT INTO entradas_por_usuario_y_fecha (username, fecha, hora, nombre_habito, cantidad_actualizada, estado) VALUES (?, ?, ?, ?, ?, ?)")
        progreso_stmt = self.session.prepare("INSERT INTO progreso_por_reto (username, nombre_reto, fecha, cantidad_diaria, porcentaje_cumplimiento, estado_reto) VALUES (?, ?, ?, ?, ?, ?)")
        ranking_stmt = self.session.prepare("INSERT INTO ranking_por_reto (nombre_reto, fecha_hora_culminacion, username) VALUES (?, ?, ?)")


        metas = {h['title']: float(h['goal']) for h in habitos.values()}

        retos_cumplidos_data = []
        entradas_habito_data = []
        inscripciones_data = []
        logros_data = []
        rachas_data = []
        entradas_fecha_data = []
        progreso_data = []
        ranking_data = []

        totales = {}         # (username, hábito, fecha) -> cantidad acumulada del día
        ultima_entrada = {}  # (username, hábito, fecha) -> fecha_hora de la última entrada del día
        inscripciones = []   # (username, fecha_inscripcion, reto)

        # Entradas de hábitos e inscripciones a retos
        for u in updates:
            username = usuarios[u['user_id']]
            fecha_hora = datetime.datetime.fromisoformat(u['datetime'])

            if u['type'] == 'habit':
                nombre_habito = habitos[u['external_id']]['title']
                clave = (username, nombre_habito, fecha_hora.date())
                totales[clave] = totales.get(clave, 0) + float(u['increment'])
                ultima_entrada[clave] = fecha_hora
                cantidad = totales[clave]
                estado = 'cumplida' if cantidad >= metas[nombre_habito] else 'pendiente'
                entradas_habito_data.append((username, nombre_habito, fecha_hora, estado, cantidad))
                entradas_fecha_data.append((username, fecha_hora.date(), fecha_hora.time(), nombre_habito, cantidad, estado))

            elif u['type'] == 'challenge':
                reto = retos[u['external_id']]
                inscripciones.append((username, fecha_hora, reto))
                inscripciones_data.append((username, fecha_hora, reto['title'], categorias[reto['category_id']], int(reto['time'])))

        # Rachas: días seguidos en los que se cumplió la meta del hábito
        dias_cumplidos = {}
        for (username, nombre_habito, fecha), cantidad in totales.items():
            if cantidad >= metas[nombre_habito]:
                dias_cumplidos.setdefault((username, nombre_habito), []).append(fecha)

        for (username, nombre_habito), dias in dias_cumplidos.items():
            inicio = dias[0]
            for i in range(1, len(dias) + 1):
                # Si el siguiente día también se cumplió, la racha sigue
                if i < len(dias) and dias[i] == dias[i - 1] + datetime.timedelta(days=1):
                    continue

                fin = dias[i - 1]
                duracion = (fin - inicio).days + 1
                if duracion >= 2:
                    rachas_data.append((username, nombre_habito, fin, inicio, duracion))

                # Logro por cada racha de 7 o 14 días
                for dias_logro in [7, 14]:
                    if duracion >= dias_logro:
                        dia_logro = inicio + datetime.timedelta(days=dias_logro - 1)
                        fecha_hora = ultima_entrada[(username, nombre_habito, dia_logro)]
                        titulo = f"{dias_logro} días de {nombre_habito}"
                        descripcion = f"Cumpliste tu meta de {nombre_habito} {dias_logro} días seguidos"
                        logros_data.append((username, fecha_hora, titulo, descripcion, nombre_habito))

                if i < len(dias):
                    inicio = dias[i]

        # Progreso diario de cada reto: se cumple al juntar la meta total (meta diaria x duración)
        hoy = datetime.date.today()
        for username, fecha_inscripcion, reto in inscripciones:
            nombre_reto = reto['title']
            nombre_habito = habitos[reto['habit_id']]['title']
            duracion = int(reto['time'])
            meta_total = metas[nombre_habito] * duracion
            acumulado = 0

            for dia in range(duracion):
                fecha = fecha_inscripcion.date() + datetime.timedelta(days=dia)
                if fecha > hoy:
                    break
                cantidad_diaria = totales.get((username, nombre_habito, fecha), 0)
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
                    fecha_hora_culminacion = ultima_entrada[(username, nombre_habito, fecha)]
                    retos_cumplidos_data.append((username, fecha, nombre_reto, fecha_inscripcion.date(), duracion, nombre_habito, reto['description']))
                    ranking_data.append((nombre_reto, fecha_hora_culminacion, username))
                    break

        # Execute batch inserts
        self.execute_batch(retos_cumplidos_stmt, retos_cumplidos_data)
        self.execute_batch(entradas_habito_stmt, entradas_habito_data)
        self.execute_batch(inscripciones_stmt, inscripciones_data)
        self.execute_batch(logros_stmt, logros_data)
        self.execute_batch(rachas_stmt, rachas_data)
        self.execute_batch(entradas_fecha_stmt, entradas_fecha_data)
        self.execute_batch(progreso_stmt, progreso_data)
        self.execute_batch(ranking_stmt, ranking_data)

   

    def racha_actual(self, username, dia, cumplida_hoy):
        # La racha actual del usuario es la más larga de sus hábitos que siguen vivos (terminan hoy o ayer)
        ayer = dia - datetime.timedelta(days=1)
        racha = 1 if cumplida_hoy else 0
        vistos = set()
        for fila in self.session.execute(
                "SELECT nombre_habito, fecha_fin, duracion_dias FROM rachas_por_usuario WHERE username = %s", [username]):
            # Las filas vienen por hábito y de la racha más nueva a la más vieja: solo cuenta la primera de cada hábito
            if fila.nombre_habito in vistos:
                continue
            vistos.add(fila.nombre_habito)
            if fila.fecha_fin.date() >= ayer:
                racha = max(racha, fila.duracion_dias)
        return racha

    def create_keyspace(self, keyspace, replication_factor):
        self.session.execute(self.CREATE_KEYSPACE.format(keyspace, replication_factor))

    def create_schema(self):
        self.session.execute(self.CREATE_RETOS_CUMPLIDOS_POR_USUARIO_TABLE)
        self.session.execute(self.CREATE_ENTRADAS_POR_USUARIO_Y_HABITO_TABLE)
        self.session.execute(self.CREATE_INSCRIPCIONES_POR_USUARIO_TABLE)
        self.session.execute(self.CREATE_LOGROS_POR_USUARIO_TABLE)
        self.session.execute(self.CREATE_RACHAS_POR_USUARIO_TABLE)
        self.session.execute(self.CREATE_ENTRADAS_POR_USUARIO_Y_FECHA_TABLE)
        self.session.execute(self.CREATE_PROGRESO_POR_RETO_TABLE)
        self.session.execute(self.CREATE_RANKING_POR_RETO_TABLE)

    @staticmethod
    def _filas(rows):
        # Convierte las filas a diccionarios con fechas normales de Python
        filas = []
        for row in rows:
            fila = row._asdict()
            for campo, valor in fila.items():
                if isinstance(valor, Date):
                    fila[campo] = valor.date()
                elif isinstance(valor, Time):
                    fila[campo] = valor.time()
                elif isinstance(valor, float):
                    fila[campo] = round(valor, 2)
            filas.append(fila)
        return filas

    def get_retos_cumplidos(self, username, anio):
        stmt = self.session.prepare(self.SELECT_RETOS_CUMPLIDOS_POR_ANIO)
        rows = self.session.execute(stmt, [username, datetime.date(anio, 1, 1), datetime.date(anio, 12, 31)])
        return self._filas(rows)

    def get_entradas_habito_ultimo_mes(self, username, nombre_habito):
        hace_un_mes = datetime.datetime.now() - datetime.timedelta(days=30)
        stmt = self.session.prepare(self.SELECT_ENTRADAS_POR_HABITO_ULTIMO_MES)
        rows = self.session.execute(stmt, [username, nombre_habito, hace_un_mes])
        return self._filas(rows)

    def get_ultimas_inscripciones(self, username):
        stmt = self.session.prepare(self.SELECT_ULTIMAS_INSCRIPCIONES)
        rows = self.session.execute(stmt, [username])
        return self._filas(rows)

    def get_logros_ultimo_mes(self, username):
        hace_un_mes = datetime.datetime.now() - datetime.timedelta(days=30)
        stmt = self.session.prepare(self.SELECT_LOGROS_ULTIMO_MES)
        rows = self.session.execute(stmt, [username, hace_un_mes])
        return self._filas(rows)

    def get_rachas_pasadas(self, username, nombre_habito):
        stmt = self.session.prepare(self.SELECT_RACHAS_PASADAS)
        rows = self.session.execute(stmt, [username, nombre_habito])
        return self._filas(rows)

    def get_entradas_por_fecha(self, username, fecha):
        fecha = datetime.datetime.strptime(fecha, "%Y-%m-%d").date()
        stmt = self.session.prepare(self.SELECT_ENTRADAS_POR_FECHA)
        rows = self.session.execute(stmt, [username, fecha])
        return self._filas(rows)

    def get_progreso_reto(self, username, nombre_reto):
        stmt = self.session.prepare(self.SELECT_PROGRESO_RETO)
        rows = self.session.execute(stmt, [username, nombre_reto])
        return self._filas(rows)

    def get_ranking_reto(self, nombre_reto):
        stmt = self.session.prepare(self.SELECT_RANKING_RETO)
        rows = self.session.execute(stmt, [nombre_reto])
        return [{"posicion": i, **fila} for i, fila in enumerate(self._filas(rows), start=1)]