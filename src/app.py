import inspect
import json

import falcon
import falcon.asgi

from Cassandra.modelCassandra import ResourcesCassandra
from Dgraph.resourcesDgraph import ResourcesDgraph
from Mongo.resourcesMongo import ResourcesMongo
from connect import (
    CASSANDRA_KEYSPACE,
    CASSANDRA_REPLICATION_FACTOR,
    connect,
)


class CatalogResource:
    def __init__(self, db):
        self.db = db

    async def on_get(self, req, resp, collection):
        if collection == "users":
            values = [
                {"id": str(user["_id"]), "name": user["name"]}
                for user in self.db["users"].find({}, {"_id": 1, "name": 1})
            ]
        elif collection == "categories":
            values = [
                {"id": str(category["_id"]), "name": category["name"]}
                for category in self.db["category"].find({}, {"_id": 1, "name": 1})
            ]
        elif collection == "habits":
            values = sorted(self.db["habits"].distinct("title"))
        elif collection == "challenges":
            values = sorted(self.db["challenge"].distinct("title"))
        elif collection == "cities":
            values = sorted(self.db["users"].distinct("city"))
        else:
            raise falcon.HTTPNotFound(description=f"Unknown catalog: {collection}")

        resp.text = json.dumps({"values": values}, ensure_ascii=False, default=str)
        resp.content_type = falcon.MEDIA_JSON


class QueryResource:
    def __init__(self, mongo, cassandra, dgraph):
        self.queries = {
            "monthly_user_stats": mongo.monthly_user_stats,
            "monthly_comparison_by_category": mongo.monthly_comparison_by_category,
            "top_categories_by_user_habits": mongo.top_categories_by_user_habits,
            "top_cities_activity_last_month": mongo.top_cities_activity_last_month,
            "top_habits_last_month_by_category": mongo.top_habits_last_month_by_category,
            "lowest_activity_habits": mongo.lowest_activity_habits,
            "top_challenges_completion_rate": mongo.top_challenges_completion_rate,
            "top_users_streak_by_city": mongo.top_users_streak_by_city,
            "challenge_friends_recom": dgraph.challenge_friends_recom,
            "habits_friends": dgraph.habits_friends,
            "achivement_friends": dgraph.achivement_friends,
            "users_recom_category": dgraph.users_recom_category,
            "challenge_habit_category": dgraph.challenge_habit_category,
            "users_city": dgraph.users_city,
            "challenge_city_recom": dgraph.challenge_city_recom,
            "friends_challenge": dgraph.friends_challenge,
            "get_retos_cumplidos": cassandra.get_retos_cumplidos,
            "get_entradas_habito_ultimo_mes": cassandra.get_entradas_habito_ultimo_mes,
            "get_ultimas_inscripciones": cassandra.get_ultimas_inscripciones,
            "get_logros_ultimo_mes": cassandra.get_logros_ultimo_mes,
            "get_rachas_pasadas": cassandra.get_rachas_pasadas,
            "get_entradas_por_fecha": cassandra.get_entradas_por_fecha,
            "get_progreso_reto": cassandra.get_progreso_reto,
            "get_ranking_reto": cassandra.get_ranking_reto,
        }

    async def on_post(self, req, resp, query):
        handler = self.queries.get(query)
        if handler is None:
            raise falcon.HTTPNotFound(description=f"Unknown query: {query}")

        params = await req.get_media()
        if not isinstance(params, dict):
            raise falcon.HTTPBadRequest(description="The request body must be a JSON object.")

        signature = inspect.signature(handler)
        expected = set(signature.parameters)
        required = {
            name
            for name, parameter in signature.parameters.items()
            if parameter.default is inspect.Parameter.empty
        }
        provided = set(params)
        missing = required - provided
        unexpected = provided - expected
        if missing or unexpected:
            details = []
            if missing:
                details.append(f"Missing parameters: {', '.join(sorted(missing))}.")
            if unexpected:
                details.append(f"Unexpected parameters: {', '.join(sorted(unexpected))}.")
            raise falcon.HTTPBadRequest(description=" ".join(details))

        result = handler(**params)
        if inspect.isawaitable(result):
            result = await result

        resp.text = json.dumps(result, ensure_ascii=False, default=str)
        resp.content_type = falcon.MEDIA_JSON


def create_app():
    session, db, client_stub, client = connect()

    cassandra = ResourcesCassandra(session)
    cassandra.create_keyspace(CASSANDRA_KEYSPACE, CASSANDRA_REPLICATION_FACTOR)
    session.set_keyspace(CASSANDRA_KEYSPACE)
    cassandra.create_schema()

    mongo = ResourcesMongo(db)
    mongo.create_indexes()
    dgraph = ResourcesDgraph(client, client_stub)

    application = falcon.asgi.App()
    application.add_route("/catalogs/{collection}", CatalogResource(db))
    application.add_route("/queries/{query}", QueryResource(mongo, cassandra, dgraph))
    return application


app = create_app()