#!/usr/bin/env python3
import falcon


class CollectionResource:
    unico = None       # campo que no se puede repetir, porque Cassandra lo usa como llave
    obligatorios = []  # campos que tiene que traer el POST
    referencias = {}   # campo -> colección donde tiene que existir ese id

    def __init__(self, mongo, col):
        self.mongo = mongo
        self.col = col

    def validar(self, data):
        faltan = [campo for campo in self.obligatorios if data.get(campo) in (None, "")]
        if faltan:
            raise falcon.HTTPBadRequest(description=f"Faltan campos: {', '.join(faltan)}")
        for campo, col in self.referencias.items():
            if not self.mongo.exists(col, {"_id": data[campo]}):
                raise falcon.HTTPBadRequest(description=f"No existe {campo} = {data[campo]}")
        if self.unico and self.mongo.exists(self.col, {self.unico: data[self.unico]}):
            raise falcon.HTTPConflict(description=f"Ya existe uno con ese {self.unico}")

    def insertar(self, data):
        # Si un número o una fecha vienen mal escritos, se responde 400 en lugar de tronar
        try:
            return self.mongo.insert(self.col, data)
        except (ValueError, TypeError) as error:
            raise falcon.HTTPBadRequest(description=f"Valor incorrecto: {error}")

    async def on_post(self, req, resp):
        data = await req.get_media()
        self.validar(data)
        resp.media = {"_id": self.insertar(data)}
        # Dgraph: crear el nodo (usuario con su ciudad, categoría, o reto con su categoría y hábito)
        resp.status = falcon.HTTP_201

    async def on_get_item(self, req, resp, id):
        documento = await self.mongo.get_document_by_id(id, self.col)
        if not documento:
            raise falcon.HTTPNotFound()
        resp.media = documento

    async def on_get(self, req, resp):
        # Filtros opcionales: ?category_id=c1 y, en hábitos, ?user_id=u1
        resp.media = self.mongo.find_documents(self.col, req.get_param("category_id"), req.get_param("user_id"))


class EditableResource(CollectionResource):
    editables = set()  # campos que se pueden cambiar con PATCH

    async def on_patch_item(self, req, resp, id):
        cambios = await req.get_media()
        if not cambios or set(cambios) - self.editables:
            raise falcon.HTTPBadRequest(description=f"Solo se puede cambiar: {', '.join(sorted(self.editables))}")
        try:
            documento = self.mongo.update_document(self.col, id, cambios)
        except (ValueError, TypeError) as error:
            raise falcon.HTTPBadRequest(description=f"Valor incorrecto: {error}")
        if not documento:
            raise falcon.HTTPNotFound()
        # Dgraph: actualizar el nodo con los mismos cambios (en usuarios, si cambió city, también su relación de ciudad)
        resp.media = documento


class UsersResource(EditableResource):
    unico = "name"
    obligatorios = ["name"]
    editables = {"email", "bio", "city"}

    def __init__(self, mongo, cassandra):
        super().__init__(mongo, "users")
        self.cassandra = cassandra

    async def _usuario(self, user_id):
        usuario = await self.mongo.get_document_by_id(user_id, "users")
        if not usuario:
            raise falcon.HTTPNotFound(description=f"No existe el usuario {user_id}")
        return usuario

    # DELETE /users/{id}
    async def on_delete_item(self, req, resp, id):
        usuario = await self._usuario(id)
        self.mongo.delete_user(id)
        self.cassandra.borrar_usuario(usuario["name"])
        # Dgraph: borrar el nodo del usuario y todas sus relaciones
        resp.status = falcon.HTTP_204

    # POST /users/{id}/friends  con {"friend_id": "u5"}
    async def on_post_friends(self, req, resp, id):
        data = await req.get_media()
        friend_id = data.get("friend_id")
        if not friend_id:
            raise falcon.HTTPBadRequest(description="Faltan campos: friend_id")
        await self._usuario(id)
        await self._usuario(friend_id)
        if friend_id == id:
            raise falcon.HTTPBadRequest(description="Un usuario no puede ser su propio amigo")
        resp.media = {"friends": self.mongo.add_friend(id, friend_id)}
        # Dgraph: crear la relación de amistad entre los dos
        resp.status = falcon.HTTP_201

    # DELETE /users/{id}/friends/{friend_id}
    async def on_delete_friend(self, req, resp, id, friend_id):
        await self._usuario(id)
        self.mongo.remove_friend(id, friend_id)
        # Dgraph: borrar la relación de amistad
        resp.status = falcon.HTTP_204

    # DELETE /users/{id}/challenges/{reto_id}  (salirse de un reto)
    async def on_delete_challenge(self, req, resp, id, reto_id):
        usuario = await self._usuario(id)
        reto = await self.mongo.get_document_by_id(reto_id, "challenge")
        if not reto or not self.mongo.exists("activity_logs", {"user_id": id, "type": "challenge", "external_id": reto_id}):
            raise falcon.HTTPNotFound(description="El usuario no está inscrito en ese reto")
        self.mongo.leave_challenge(id, reto_id)
        self.cassandra.salir_de_reto(usuario["name"], reto["title"])
        # Dgraph: borrar la relación de participación en el reto
        resp.status = falcon.HTTP_204

    # Dgraph (Omara): aquí iría on_get_friends para la lista de amigos


class HabitsResource(EditableResource):
    obligatorios = ["title", "category_id", "goal"]
    referencias = {"category_id": "category"}
    editables = {"description", "goal", "frequency_type", "status"}

    def __init__(self, mongo, cassandra):
        super().__init__(mongo, "habits")
        self.cassandra = cassandra

    # POST /habits  (con "user_id" para ligarlo a un usuario)
    async def on_post(self, req, resp):
        data = await req.get_media()
        user_id = data.pop("user_id", None)
        self.validar(data)
        if user_id:
            usuario = await self.mongo.get_document_by_id(user_id, "users")
            if not usuario:
                raise falcon.HTTPBadRequest(description=f"No existe user_id = {user_id}")
            # En Cassandra el título es llave, así que un usuario no puede tener dos hábitos con el mismo
            if self.mongo.exists("habits", {"_id": {"$in": usuario["habits_ids"]}, "title": data["title"]}):
                raise falcon.HTTPConflict(description="El usuario ya tiene un hábito con ese título")

        habit_id = self.insertar(data)
        if user_id:
            self.mongo.add_habit_to_user(user_id, habit_id)
        # Dgraph: crear el nodo del hábito y, si viene user_id, su relación con el usuario (con la fecha de inicio)
        resp.media = {"_id": habit_id}
        resp.status = falcon.HTTP_201

    # DELETE /habits/{id}  (dejar un hábito)
    async def on_delete_item(self, req, resp, id):
        habito = await self.mongo.get_document_by_id(id, "habits")
        if not habito:
            raise falcon.HTTPNotFound()
        duenio = self.mongo.find_habit_owner(id)
        self.mongo.delete_habit(id)
        if duenio:
            self.cassandra.borrar_habito(duenio["name"], habito["title"])
        # Dgraph: borrar la relación del usuario con el hábito
        resp.status = falcon.HTTP_204


class ChallengesResource(EditableResource):
    unico = "title"
    obligatorios = ["title", "habit_id", "category_id", "time"]
    referencias = {"habit_id": "habits", "category_id": "category"}
    editables = {"description", "end_date"}

    def __init__(self, mongo):
        super().__init__(mongo, "challenge")

    # DELETE /challenges/{id}  (solo si nadie se ha inscrito)
    async def on_delete_item(self, req, resp, id):
        if not await self.mongo.get_document_by_id(id, "challenge"):
            raise falcon.HTTPNotFound()
        if self.mongo.exists("activity_logs", {"type": "challenge", "external_id": id}):
            raise falcon.HTTPConflict(description="No se puede borrar un reto que ya tiene inscritos")
        self.mongo.delete_challenge(id)
        # Dgraph: borrar el nodo del reto
        resp.status = falcon.HTTP_204


class CategoriesResource(CollectionResource):
    unico = "name"
    obligatorios = ["name"]

    def __init__(self, mongo):
        super().__init__(mongo, "category")


class CitiesResource:
    def __init__(self, mongo):
        self.mongo = mongo

    async def on_get(self, req, resp):
        resp.media = self.mongo.get_cities()


class UpdatesResource:
    def __init__(self, mongo, cassandra):
        self.mongo = mongo
        self.cassandra = cassandra

    async def on_post(self, req, resp):
        data = await req.get_media()

        # Se valida todo antes de guardar, para no dejar Mongo y Cassandra disparejos
        faltan = [campo for campo in ["user_id", "type", "external_id"] if not data.get(campo)]
        if data.get("type") == "habit" and data.get("increment") in (None, ""):
            faltan.append("increment")
        if faltan:
            raise falcon.HTTPBadRequest(description=f"Faltan campos: {', '.join(faltan)}")

        user = await self.mongo.get_document_by_id(data["user_id"], "users")
        if not user:
            raise falcon.HTTPBadRequest(description=f"No existe user_id = {data['user_id']}")
        try:
            self.mongo.prepare("activity_logs", data)
        except (ValueError, TypeError) as error:
            raise falcon.HTTPBadRequest(description=f"Valor incorrecto: {error}")

        if data["type"] == "habit":
            habit = await self.mongo.get_document_by_id(data["external_id"], "habits")
            if not habit or data["external_id"] not in user["habits_ids"]:
                raise falcon.HTTPBadRequest(description="Ese hábito no existe o no es del usuario")
            # Cassandra calcula rachas y progreso en orden, así que no se aceptan entradas más viejas que la última
            ultima = self.cassandra.ultima_entrada(user["name"], habit["title"])
            if ultima and data["datetime"] < ultima:
                raise falcon.HTTPBadRequest(description="No se puede registrar una entrada anterior a la última de ese hábito")
        elif data["type"] == "challenge":
            reto = await self.mongo.get_document_by_id(data["external_id"], "challenge")
            if not reto:
                raise falcon.HTTPBadRequest(description=f"No existe el reto {data['external_id']}")
            if self.mongo.exists("activity_logs", {"user_id": data["user_id"], "type": "challenge", "external_id": data["external_id"]}):
                raise falcon.HTTPConflict(description="El usuario ya está inscrito en ese reto")
        else:
            raise falcon.HTTPBadRequest(description="type tiene que ser habit o challenge")

        self.mongo.insert("activity_logs", data)

        if data["type"] == "habit":
            retos = {r["title"]: r for r in self.mongo.challenges_of_habit(habit["title"])}
            cumplidos, racha = self.cassandra.registrar_entrada(
                user["name"], habit["title"], habit["goal"], data["datetime"], data["increment"], retos)

            # Si con esta entrada se cumplió un reto, también se guarda en Mongo
            for reto in cumplidos:
                self.mongo.insert("activity_logs", {
                    "user_id": data["user_id"],
                    "type": "challenge_completed",
                    "external_id": reto["_id"],
                    "increment": "",
                    "notes": "",
                    "datetime": data["datetime"].isoformat(),
                })
            # Fechas de última actividad y, si es su entrada más nueva, su racha actual
            es_la_mas_nueva = data["datetime"].isoformat() >= (user.get("last_logs") or "")
            self.mongo.register_activity(data["user_id"], data["datetime"], habit["_id"], racha if es_la_mas_nueva else None)
            # Dgraph: si guarda algo de cada entrada (por ejemplo, el status del hábito), va aquí

        else:
            categoria = await self.mongo.get_document_by_id(reto["category_id"], "category")
            self.cassandra.registrar_inscripcion(
                user["name"], data["datetime"], reto["title"], categoria["name"], reto["time"])
            self.mongo.add_challenge_to_user(data["user_id"], data["external_id"])
            self.mongo.register_activity(data["user_id"], data["datetime"])
            # Dgraph: crear la relación de participación en el reto (con la fecha de inscripción)

        resp.status = falcon.HTTP_201


class MongoQueries:
    def __init__(self, mongo):
        self.mongo = mongo

    # R1 - Estadísticas mensuales de un usuario
    async def on_get_estadisticas(self, req, resp, user_id):
        anio = req.get_param_as_int("anio", required=True)
        mes = req.get_param_as_int("mes", required=True)
        resp.media = await self.mongo.monthly_user_stats(user_id, anio, mes)

    # R2 - Hábitos populares del mes pasado por categoría
    async def on_get_habitos_populares(self, req, resp, category_id):
        resp.media = await self.mongo.top_habits_last_month_by_category(category_id)

    # R3 - Categorías con más hábitos de un usuario
    async def on_get_categorias(self, req, resp, user_id):
        resp.media = await self.mongo.top_categories_by_user_habits(user_id)

    # R4 - Top 10 usuarios con mayor racha de una ciudad
    async def on_get_top_rachas(self, req, resp, city):
        resp.media = await self.mongo.top_users_streak_by_city(city)

    # R5 - Comparativa del mes actual contra el pasado en una categoría
    async def on_get_comparativa(self, req, resp, user_id, category_id):
        resp.media = await self.mongo.monthly_comparison_by_category(user_id, category_id)

    # R6 - Hábitos con menor actividad de un usuario
    async def on_get_menor_actividad(self, req, resp, user_id):
        resp.media = await self.mongo.lowest_activity_habits(user_id)

    # R7 - Retos con mayor tasa de cumplimiento de una categoría
    async def on_get_retos_cumplimiento(self, req, resp, category_id):
        resp.media = await self.mongo.top_challenges_completion_rate(category_id)

    # R8 - Ciudades con más actividad del mes pasado
    async def on_get_ciudades_actividad(self, req, resp):
        resp.media = await self.mongo.top_cities_activity_last_month()


class CassandraQueries:
    def __init__(self, cassandra):
        self.cassandra = cassandra

    # R1 - Retos cumplidos en un año
    async def on_get_retos_cumplidos(self, req, resp, username):
        anio = req.get_param_as_int("anio", required=True)
        resp.media = self.cassandra.get_retos_cumplidos(username, anio)

    # R2 - Entradas de un hábito en el último mes
    async def on_get_entradas_habito(self, req, resp, username, habito):
        resp.media = self.cassandra.get_entradas_habito_ultimo_mes(username, habito)

    # R3 - Últimos 5 retos inscritos
    async def on_get_inscripciones(self, req, resp, username):
        resp.media = self.cassandra.get_ultimas_inscripciones(username)

    # R4 - Logros del último mes
    async def on_get_logros(self, req, resp, username):
        resp.media = self.cassandra.get_logros_ultimo_mes(username)

    # R5 - Rachas pasadas de un hábito
    async def on_get_rachas(self, req, resp, username, habito):
        resp.media = self.cassandra.get_rachas_pasadas(username, habito)

    # R6 - Entradas de un día
    async def on_get_entradas_fecha(self, req, resp, username):
        fecha = req.get_param("fecha", required=True)
        resp.media = self.cassandra.get_entradas_por_fecha(username, fecha)

    # R7 - Progreso en un reto
    async def on_get_progreso(self, req, resp, username, reto):
        resp.media = self.cassandra.get_progreso_reto(username, reto)

    # R8 - Primeros 5 en cumplir un reto
    async def on_get_ranking(self, req, resp, reto):
        resp.media = self.cassandra.get_ranking_reto(reto)