#!/usr/bin/env python3
import json
from functools import partial

import falcon.asgi
import falcon.media

from connect import connect_cassandra, connect_mongo, CASSANDRA_KEYSPACE, CASSANDRA_REPLICATION_FACTOR
from Cassandra import modelCassandra
from Mongo import resourcesMongo
from resources import (UsersResource, CategoriesResource, HabitsResource, ChallengesResource,
                       UpdatesResource, CitiesResource, MongoQueries, CassandraQueries)

# Cassandra: conexión, keyspace y tablas
session = connect_cassandra()
cassandra = modelCassandra.ResourcesCassandra(session)
cassandra.create_keyspace(CASSANDRA_KEYSPACE, CASSANDRA_REPLICATION_FACTOR)
session.set_keyspace(CASSANDRA_KEYSPACE)
cassandra.create_schema()

# MongoDB: conexión e índices
mongo = resourcesMongo.ResourcesMongo(connect_mongo())
mongo.create_indexes()


def a_json(valor):
    # Las fechas se mandan como texto (2026-11-29T21:13:00)
    return valor.isoformat() if hasattr(valor, "isoformat") else str(valor)


# cors_enable permite que la página en React (otro puerto) llame a la API
app = falcon.asgi.App(cors_enable=True)
app.resp_options.media_handlers["application/json"] = falcon.media.JSONHandler(dumps=partial(json.dumps, default=a_json))

# Usuarios, hábitos, retos y categorías (GET, POST, PATCH y DELETE)
users = UsersResource(mongo, cassandra)
categories = CategoriesResource(mongo)
habits = HabitsResource(mongo, cassandra)
challenges = ChallengesResource(mongo)

app.add_route("/users", users)
app.add_route("/users/{id}", users, suffix="item")
app.add_route("/users/{id}/friends", users, suffix="friends")
app.add_route("/users/{id}/friends/{friend_id}", users, suffix="friend")
app.add_route("/users/{id}/challenges/{reto_id}", users, suffix="challenge")
app.add_route("/categories", categories)
app.add_route("/categories/{id}", categories, suffix="item")
app.add_route("/habits", habits)
app.add_route("/habits/{id}", habits, suffix="item")
app.add_route("/challenges", challenges)
app.add_route("/challenges/{id}", challenges, suffix="item")
app.add_route("/updates", UpdatesResource(mongo, cassandra))
app.add_route("/cities", CitiesResource(mongo))

# Consultas de MongoDB
consultas_mongo = MongoQueries(mongo)
app.add_route("/mongo/usuarios/{user_id}/estadisticas", consultas_mongo, suffix="estadisticas")
app.add_route("/mongo/categorias/{category_id}/habitos-populares", consultas_mongo, suffix="habitos_populares")
app.add_route("/mongo/usuarios/{user_id}/categorias", consultas_mongo, suffix="categorias")
app.add_route("/mongo/ciudades/{city}/top-rachas", consultas_mongo, suffix="top_rachas")
app.add_route("/mongo/usuarios/{user_id}/comparativa/{category_id}", consultas_mongo, suffix="comparativa")
app.add_route("/mongo/usuarios/{user_id}/menor-actividad", consultas_mongo, suffix="menor_actividad")
app.add_route("/mongo/categorias/{category_id}/retos-cumplimiento", consultas_mongo, suffix="retos_cumplimiento")
app.add_route("/mongo/ciudades/actividad", consultas_mongo, suffix="ciudades_actividad")

# Consultas de Cassandra
consultas_cassandra = CassandraQueries(cassandra)
app.add_route("/cassandra/usuarios/{username}/retos-cumplidos", consultas_cassandra, suffix="retos_cumplidos")
app.add_route("/cassandra/usuarios/{username}/habitos/{habito}/entradas", consultas_cassandra, suffix="entradas_habito")
app.add_route("/cassandra/usuarios/{username}/inscripciones", consultas_cassandra, suffix="inscripciones")
app.add_route("/cassandra/usuarios/{username}/logros", consultas_cassandra, suffix="logros")
app.add_route("/cassandra/usuarios/{username}/habitos/{habito}/rachas", consultas_cassandra, suffix="rachas")
app.add_route("/cassandra/usuarios/{username}/entradas", consultas_cassandra, suffix="entradas_fecha")
app.add_route("/cassandra/usuarios/{username}/retos/{reto}/progreso", consultas_cassandra, suffix="progreso")
app.add_route("/cassandra/retos/{reto}/ranking", consultas_cassandra, suffix="ranking")