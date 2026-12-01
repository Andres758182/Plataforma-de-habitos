#!/usr/bin/env python3
import csv
import os
import asyncio
import datetime
from pathlib import Path

import pydgraph

from connect import (
    connect,
    CASSANDRA_KEYSPACE,
    CASSANDRA_REPLICATION_FACTOR,
)
from Cassandra.modelCassandra import ResourcesCassandra
from Mongo.resourcesMongo import ResourcesMongo
from Dgraph.resourcesDgraph import ResourcesDgraph


DATA_FILES = (
    "users.csv",
    "category.csv",
    "habits.csv",
    "challenge.csv",
    "updates.csv",
    "achievement.csv",
    "city.csv",
)

def leer_csv(csv_path):
    with csv_path.open(encoding="utf-8", newline="") as archivo:
        filas = list(csv.DictReader(archivo))
    if not filas:
        return []
    return filas


def separar_lista(valor):
    return [item for item in valor.split(";") if item]


def convertir_fecha(valor):
    return datetime.datetime.fromisoformat(valor) if valor else None


def limpiar_mongo(db):
    for coleccion in ("users", "habits", "challenge", "category", "activity_logs"):
        db[coleccion].delete_many({})


def cargar_mongo(db, data_dir):
    limpiar_mongo(db)

    colecciones = {
        "users.csv": "users",
        "habits.csv": "habits",
        "challenge.csv": "challenge",
        "category.csv": "category",
        "updates.csv": "activity_logs",
    }

    for nombre_archivo, nombre_coleccion in colecciones.items():
        documentos = leer_csv(data_dir / nombre_archivo)

        for documento in documentos:
            for campo in ("habits_ids", "challenge_ids", "friends"):
                if campo in documento:
                    documento[campo] = separar_lista(documento[campo])

            if "current_streak" in documento:
                documento["current_streak"] = int(documento["current_streak"])
            if "goal" in documento:
                documento["goal"] = int(float(documento["goal"]))
            if "time" in documento:
                documento["time"] = int(documento["time"])
            if "increment" in documento:
                documento["increment"] = documento["increment"]

            for campo in (
                "created_at",
                "last_logs",
                "enrolled_date",
                "last_checked_date",
                "completed_date",
                "start_date",
                "end_date",
                "datetime",
            ):
                if campo in documento:
                    documento[campo] = convertir_fecha(documento[campo])

        if documentos:
            db[nombre_coleccion].insert_many(documentos)

    ResourcesMongo(db).create_indexes()
    print("MongoDB poblada")


def limpiar_cassandra(cassandra):
    for tabla in (
        "retos_cumplidos_por_usuario",
        "entradas_por_usuario_y_habito",
        "inscripciones_por_usuario",
        "logros_por_usuario",
        "rachas_por_usuario",
        "entradas_por_usuario_y_fecha",
        "progreso_por_reto",
        "ranking_por_reto",
    ):
        cassandra.session.execute(f"TRUNCATE {tabla}")


def cargar_cassandra(session, data_dir):
    cassandra = ResourcesCassandra(session)
    cassandra.create_keyspace(CASSANDRA_KEYSPACE, CASSANDRA_REPLICATION_FACTOR)
    session.set_keyspace(CASSANDRA_KEYSPACE)
    cassandra.create_schema()
    limpiar_cassandra(cassandra)

    usuarios = leer_csv(data_dir / "users.csv")
    categorias = leer_csv(data_dir / "category.csv")
    habitos = leer_csv(data_dir / "habits.csv")
    retos = leer_csv(data_dir / "challenge.csv")
    updates = leer_csv(data_dir / "updates.csv")

    usuarios_por_id = {usuario["_id"]: usuario["name"] for usuario in usuarios}
    categorias_por_id = {categoria["_id"]: categoria["name"] for categoria in categorias}
    habitos_por_id = {habito["_id"]: habito for habito in habitos}
    retos_por_id = {reto["_id"]: reto for reto in retos}

    cassandra.bulk_insert(
        usuarios_por_id,
        categorias_por_id,
        habitos_por_id,
        retos_por_id,
        updates,
    )
    print("Cassandra poblada")


async def cargar_nodos_dgraph(client, client_stub, data_dir):
    op = pydgraph.Operation(drop_all=True)
    client.alter(op)
    op = pydgraph.Operation(schema=ResourcesDgraph.schema)
    client.alter(op)

    cargar = (
        ("users.csv", "Users", "username", "name"),
        ("habits.csv", "Habit", "habit_name", "title"),
        ("challenge.csv", "Challenge", "challenge_name", "title"),
        ("category.csv", "Category", "category_name", "name"),
        ("achievement.csv", "Achivement", "title", "title"),
        ("city.csv", "City", "city_name", "city_name"),
    )

    resources = ResourcesDgraph(client, client_stub)
    node_uids = {
        "Users": {},
        "Habit": {},
        "Challenge": {},
        "Category": {},
        "Achivement": {},
        "City": {},
    }

    for nombre_archivo, tipo, campo_nodo, campo_csv in cargar:
        for fila in leer_csv(data_dir / nombre_archivo):
            nodo = {
                "uid": f"_:{tipo}_{fila['_id']}",
                "dgraph.type": [tipo],
                campo_nodo: fila[campo_csv],
            }

            if tipo == "Users":
                nodo["city_name"] = fila["city"]
            elif tipo == "Habit":
                nodo["creation_date"] = fila["enrolled_date"]
                nodo["goal"] = int(float(fila["goal"]))
            elif tipo == "Challenge":
                nodo["goal"] = int(float(fila["time"]))
                nodo["duration"] = int(fila["time"])
                nodo["description"] = fila["description"]
            elif tipo == "Category":
                nodo["category_name"] = fila["name"]
            elif tipo == "Achivement":
                nodo["cuantity"] = int(fila["cuantity"])
                nodo["description"] = fila["description"]
            elif tipo == "City":
                nodo["country"] = fila["country"]

            uids = await resources.load_node(nodo)
            node_key = fila["city_name"] if tipo == "City" else fila["_id"]
            node_uids[tipo][node_key] = next(iter(uids.values()))

    relaciones = (
        ("users.csv", "Users", "Habit", "_id", "habits_ids", "HAS_HABIT"),
        ("users.csv", "Users", "Challenge", "_id", "challenge_ids", "PARTICIPATES_IN"),
        ("users.csv", "Users", "Users", "_id", "friends", "FRIENDS_WITH"),
        ("users.csv", "Users", "City", "_id", "city", "LIVE_IN"),
        ("updates.csv", "Users", "Challenge", "user_id", "external_id", "WINS_A", "type", "challenge_completed"),
        ("challenge.csv", "Challenge", "Users", "_id", "owner_id", "OWN"),
        ("habits.csv", "Habit", "Category", "_id", "category_id", "BELONG"),
        ("challenge.csv", "Challenge", "Category", "_id", "category_id", "PERTAIN"),
        ("achievement.csv", "Habit", "Achivement", "habit_id", "_id", "HAVE"),
    )

    for relacion in relaciones:
        nombre_archivo, tipo_origen, tipo_destino, campo_origen, campo_destino, predicado = relacion[:6]
        filtro = relacion[6:] or (None, None)
        await resources.create_edges(
            data_dir / nombre_archivo,
            node_uids[tipo_origen],
            node_uids[tipo_destino],
            campo_origen,
            campo_destino,
            predicado,
            *filtro,
        )

    print("Dgraph poblada con nodos y todas sus relaciones")


def populate():
    data_dir = Path(__file__).resolve().parent / "data"
    csv_paths = [data_dir / nombre for nombre in DATA_FILES]
    missing_files = [str(path) for path in csv_paths if not path.is_file()]
    if missing_files:
        raise FileNotFoundError(
            "No se encontraron los siguientes archivos CSV:\n"
            + "\n".join(missing_files)
        )

    session, db, client_stub, client = connect()
    try:
        cargar_mongo(db, data_dir)
        cargar_cassandra(session, data_dir)
        asyncio.run(cargar_nodos_dgraph(client, client_stub, data_dir))
        print("Las tres bases quedaron pobladas.")
    finally:
        client_stub.close()

