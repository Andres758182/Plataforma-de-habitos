#!/usr/bin/env python3
import falcon


class CollectionResource:
    def __init__(self, mongo, col):
        self.mongo = mongo
        self.col = col

    async def on_post(self, req, resp):
        data = await req.get_media()
        resp.media = {"_id": self.mongo.insert(self.col, data)}
        resp.status = falcon.HTTP_201

    async def on_get_item(self, req, resp, id):
        documento = await self.mongo.get_document_by_id(id, self.col)
        if not documento:
            raise falcon.HTTPNotFound()
        resp.media = documento


class UpdatesResource:
    def __init__(self, mongo, cassandra):
        self.mongo = mongo
        self.cassandra = cassandra

    async def on_post(self, req, resp):
        data = await req.get_media()
        self.mongo.insert("activity_logs", data)
        user = await self.mongo.get_document_by_id(data["user_id"], "users")

        if data["type"] == "habit":
            habit = await self.mongo.get_document_by_id(data["external_id"], "habits")
            retos = {r["title"]: r for r in self.mongo.challenges_of_habit(habit["title"])}
            cumplidos = self.cassandra.registrar_entrada(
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

        elif data["type"] == "challenge":
            reto = await self.mongo.get_document_by_id(data["external_id"], "challenge")
            categoria = await self.mongo.get_document_by_id(reto["category_id"], "category")
            self.cassandra.registrar_inscripcion(
                user["name"], data["datetime"], reto["title"], categoria["name"], reto["time"])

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