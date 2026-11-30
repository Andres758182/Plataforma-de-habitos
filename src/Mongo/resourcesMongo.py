import falcon;
from bson.objectid import ObjectId
from datetime import datetime, timedelta
from calendar import monthrange
import csv
import json
import asyncio
import os
import uuid

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')


def leer_csv(nombre):
    with open(os.path.join(DATA_DIR, nombre), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


class ResourcesMongo:
    users_types = {
        "name": str,
        "email": str,
        "city": str,
        "bio": str,
        "current_streak": int,
        "created_at": str,
        "last_logs": str,
        "habits_ids": list,
        "challenge_ids": list,
        "friends": list
    }

    habits_types = {
        "title": str,
        "description": str,
        "category_id": str,
        "frequency_type": str,
        "status": str,
        "enrolled_date": str,
        "last_checked_date": str,
        "completed_date": str,
    }

    challenge_types = {
        "title": str,
        "description": str,
        "habit_id": str,
        "category_id": str,
        "start_date": str,
        "end_date": str,
        "time": int,
        "created_at": str
    }

    category_types = {
        "name": str,
        "description": str,
        "icon": str,
        "created_at": str
    }

    activity_logs_types = {
        "user_id": str,
        "type": str,
        "external_id": str,
        "increment": str,
        "notes": str,
        "datetime": str,
    }

    def __init__(self, db):
        self.db = db

    def create_indexes(self):
        self.db["users"].create_index([("city", 1)])
        self.db["habits"].create_index([("category_id", 1)])
        self.db["challenge"].create_index([("category_id", 1)])
        self.db["activity_logs"].create_index([("user_id", 1)])
        self.db["activity_logs"].create_index([("external_id", 1)])
        self.db["activity_logs"].create_index([("datetime", -1)])

    @staticmethod
    def _fecha(texto):
        if isinstance(texto, datetime):
            return texto
        return datetime.fromisoformat(texto) if texto else None

    @staticmethod
    def _lista(valor):
        if isinstance(valor, list):
            return valor
        return valor.split(";") if valor else []

    def prepare(self, col, data):
        # Convierte los textos a su tipo y llena lo que no venga (por ejemplo, cuando se registra desde la página)
        # Ids de texto que no parecen ObjectId, para que los busque igual que los del CSV (u1, h3...)
        data.setdefault("_id", uuid.uuid4().hex)
        ahora = datetime.now().replace(microsecond=0)
        if col == "users":
            data["current_streak"] = int(data.get("current_streak") or 0)
            data["created_at"] = self._fecha(data.get("created_at")) or ahora
            data["habits_ids"] = self._lista(data.get("habits_ids"))
            data["challenge_ids"] = self._lista(data.get("challenge_ids"))
            data["friends"] = self._lista(data.get("friends"))
        elif col == "category":
            data["created_at"] = self._fecha(data.get("created_at")) or ahora
        elif col == "habits":
            data["goal"] = float(data["goal"])
            data["status"] = data.get("status") or "activo"
            data["enrolled_date"] = self._fecha(data.get("enrolled_date")) or ahora
            data["last_checked_date"] = self._fecha(data.get("last_checked_date"))
            data["completed_date"] = self._fecha(data.get("completed_date"))
        elif col == "challenge":
            data["time"] = int(data["time"])
            data["start_date"] = self._fecha(data.get("start_date")) or ahora
            data["end_date"] = self._fecha(data.get("end_date"))
            data["created_at"] = self._fecha(data.get("created_at")) or ahora
        elif col == "activity_logs":
            data["increment"] = float(data["increment"]) if data.get("increment") else None
            data["datetime"] = self._fecha(data.get("datetime")) or ahora
        return data

    def insert(self, col, data):
        self.db[col].insert_one(self.prepare(col, data))
        return str(data["_id"])

    def bulk_insert(self):
        archivos = {"users": "users.csv", "category": "category.csv", "habits": "habits.csv",
                    "challenge": "challenge.csv", "activity_logs": "updates.csv"}
        for col, archivo in archivos.items():
            self.db[col].delete_many({})  # borrar lo anterior para no duplicar
            self.db[col].insert_many([self.prepare(col, row) for row in leer_csv(archivo)])

    def challenges_of_habit(self, title):
        # Retos de un hábito (el hábito del reto es el de quien lo creó, por eso se busca por título)
        habits_ids = [h["_id"] for h in self.db["habits"].find({"title": title}, {"_id": 1})]
        return list(self.db["challenge"].find({"habit_id": {"$in": habits_ids}}))

    def find_documents(self, col, category_id=None, user_id=None):
        filtro = {}
        if category_id:
            filtro["category_id"] = category_id
        if user_id and col == "habits":
            # Los hábitos de un usuario son los que tiene en habits_ids
            usuario = self.db["users"].find_one({"_id": user_id})
            filtro["_id"] = {"$in": usuario["habits_ids"] if usuario else []}

        documentos = list(self.db[col].find(filtro))
        for documento in documentos:
            documento["_id"] = str(documento["_id"])
        return documentos

    def get_cities(self):
        return sorted(self.db["users"].distinct("city"))

    # ------------------------
    # Ediciones y borrados de la API
    # ------------------------
    def exists(self, col, filtro):
        return self.db[col].count_documents(filtro) > 0

    def update_document(self, col, _id, cambios):
        if "goal" in cambios:
            cambios["goal"] = float(cambios["goal"])
        if "end_date" in cambios:
            cambios["end_date"] = self._fecha(cambios["end_date"])
        if "status" in cambios:
            if cambios["status"] not in ["activo", "cumplido"]:
                raise ValueError("status debe ser activo o cumplido")
            # Al marcar un hábito como cumplido se guarda la fecha (la usan R1 y R5)
            cambios["completed_date"] = datetime.now().replace(microsecond=0) if cambios["status"] == "cumplido" else None

        resultado = self.db[col].update_one({"_id": _id}, {"$set": cambios})
        if resultado.matched_count == 0:
            return None
        return self.db[col].find_one({"_id": _id})

    def add_habit_to_user(self, user_id, habit_id):
        self.db["users"].update_one({"_id": user_id}, {"$addToSet": {"habits_ids": habit_id}})

    def add_challenge_to_user(self, user_id, challenge_id):
        self.db["users"].update_one({"_id": user_id}, {"$addToSet": {"challenge_ids": challenge_id}})

    def register_activity(self, user_id, fecha_hora, habit_id=None, racha=None):
        # $max para que una entrada vieja no regrese las fechas hacia atrás
        cambios = {"$max": {"last_logs": fecha_hora.isoformat()}}
        if racha is not None:
            cambios["$set"] = {"current_streak": racha}
        self.db["users"].update_one({"_id": user_id}, cambios)
        if habit_id:
            self.db["habits"].update_one({"_id": habit_id}, {"$max": {"last_checked_date": fecha_hora}})

    def find_habit_owner(self, habit_id):
        return self.db["users"].find_one({"habits_ids": habit_id})

    def _delete_habits(self, habits_ids):
        # Los hábitos que usa un reto no se borran, porque el reto apunta a ellos
        usados = self.db["challenge"].distinct("habit_id")
        self.db["habits"].delete_many({"_id": {"$in": [h for h in habits_ids if h not in usados]}})

    def delete_habit(self, habit_id):
        self.db["users"].update_many({"habits_ids": habit_id}, {"$pull": {"habits_ids": habit_id}})
        self.db["activity_logs"].delete_many({"external_id": habit_id})
        self._delete_habits([habit_id])

    def delete_user(self, user_id):
        usuario = self.db["users"].find_one({"_id": user_id})
        self.db["users"].delete_one({"_id": user_id})
        self.db["users"].update_many({"friends": user_id}, {"$pull": {"friends": user_id}})
        self.db["activity_logs"].delete_many({"user_id": user_id})
        self._delete_habits(usuario.get("habits_ids", []))

    def add_friend(self, user_id, friend_id):
        self.db["users"].update_one({"_id": user_id}, {"$addToSet": {"friends": friend_id}})
        self.db["users"].update_one({"_id": friend_id}, {"$addToSet": {"friends": user_id}})
        return self.db["users"].find_one({"_id": user_id})["friends"]

    def remove_friend(self, user_id, friend_id):
        self.db["users"].update_one({"_id": user_id}, {"$pull": {"friends": friend_id}})
        self.db["users"].update_one({"_id": friend_id}, {"$pull": {"friends": user_id}})

    def leave_challenge(self, user_id, challenge_id):
        self.db["users"].update_one({"_id": user_id}, {"$pull": {"challenge_ids": challenge_id}})
        # Borra su inscripción y, si lo había cumplido, también el cumplimiento
        self.db["activity_logs"].delete_many({"user_id": user_id, "external_id": challenge_id})

    def delete_challenge(self, challenge_id):
        self.db["challenge"].delete_one({"_id": challenge_id})

    async def insert_document(self, data, type, col):
        data = self.validate_data(data, type)
        result = self.db[col].insert_one(data)
        data['_id'] = str(result.inserted_id)
        return data

    async def insert_documents(self, data, type, col):
            data = json.loads(data)
            self.db[col].insert_many(data)

    async def get_document_by_id(self, _id, col):
        document = self.db[col].find_one({'_id': ObjectId(_id) if ObjectId.is_valid(_id) else _id})
        if document:
            document['_id'] = str(document['_id'])
            return document
        else:
            pass

    @staticmethod
    def validate_data(data, type):
        for property in type:
            if property not in data:
                raise falcon.HTTPBadRequest(f"Invalid data: {property} is required.")
            if type[property] != str:
                try:
                    data[property] = type[property](data[property])
                except ValueError:
                    raise falcon.HTTPBadRequest(f"Invalid data: {property} must be {type[property]}.")
        return data

    @staticmethod
    def _month_bounds(year: int, month: int):
        last_day = monthrange(year, month)[1]
        start = datetime(year, month, 1)
        end = datetime(year, month, last_day, 23, 59, 59)
        return start, end

    @staticmethod
    def _previous_month(year: int, month: int):
        if month == 1:
            return year - 1, 12
        return year, month - 1

    # Requerimiento 1 - Estadísticas Mensuales Generales de un Usuario
    async def monthly_user_stats(self, user_id: str, year: int, month: int):
        start, end = self._month_bounds(year, month)
        fechas = {"$gte": start, "$lte": end}
        user_doc = self.db["users"].find_one({"_id": user_id})
        if not user_doc:
            return {}

        habits_ids = user_doc.get("habits_ids", [])
        return {
            "usuario": user_doc["name"],
            "periodo": f"{year:04d}-{month:02d}",
            "racha_actual": user_doc.get("current_streak", 0),
            "habitos_empezados": self.db["habits"].count_documents({"_id": {"$in": habits_ids}, "enrolled_date": fechas}),
            "habitos_cumplidos": self.db["habits"].count_documents({"_id": {"$in": habits_ids}, "completed_date": fechas}),
            "retos_empezados": self.db["activity_logs"].count_documents({"user_id": user_id, "type": "challenge", "datetime": fechas}),
            "retos_cumplidos": self.db["activity_logs"].count_documents({"user_id": user_id, "type": "challenge_completed", "datetime": fechas}),
            "actividades_realizadas": self.db["activity_logs"].count_documents({"user_id": user_id, "datetime": fechas}),
        }

    # Requerimiento 2 - Hábitos Populares del Mes Pasado por Categoría
    async def top_habits_last_month_by_category(self, category_id: str):
        now = datetime.now()
        start, end = self._month_bounds(*self._previous_month(now.year, now.month))
        habits_ids = [h["_id"] for h in self.db["habits"].find({"category_id": category_id}, {"_id": 1})]

        pipeline = [
            {"$match": {"type": "habit", "external_id": {"$in": habits_ids}, "datetime": {"$gte": start, "$lte": end}}},
            {"$lookup": {"from": "habits", "localField": "external_id", "foreignField": "_id", "as": "habito"}},
            {"$unwind": "$habito"},
            {"$group": {"_id": "$habito.title", "interacciones": {"$sum": 1}}},
            {"$sort": {"interacciones": -1}},
            {"$limit": 5},
            {"$project": {"_id": 0, "habito": "$_id", "interacciones": "$interacciones"}},
        ]
        return list(self.db["activity_logs"].aggregate(pipeline))

    # Requerimiento 3 - Categorías con Mayor Inscripción de Hábitos
    async def top_categories_by_user_habits(self, user_id: str):
        user_oid = ObjectId(user_id) if ObjectId.is_valid(user_id) else None
        user_doc = self.db["users"].find_one({"_id": user_oid}) if user_oid else self.db["users"].find_one({"_id": user_id})
        if not user_doc:
            return []

        raw_ids = user_doc.get("habits_ids", [])
        habit_oids = [ObjectId(x) for x in raw_ids if ObjectId.is_valid(str(x))]
        habit_strs = [str(x) for x in raw_ids]

        pipeline = [
            {
                "$match": {
                    "$or": [{"_id": {"$in": habit_oids}}, {"_id": {"$in": habit_strs}}]
                }
            },
            {
                "$group": {
                    "_id": "$category_id",
                    "total_habitos": {"$sum": 1},
                }
            },
            {"$sort": {"total_habitos": -1}},
        ]

        categories_map = {str(c["_id"]): c for c in self.db["category"].find()}
        output = []
        for row in self.db["habits"].aggregate(pipeline):
            cat_key = str(row["_id"])
            cat_doc = categories_map.get(cat_key, {})
            output.append({
                "category_id": cat_key,
                "name": cat_doc.get("name"),
                "total_habitos": row["total_habitos"],
            })
        return output

    # Requerimiento 4 - Top de Usuarios con Mayor Racha por Ciudad
    async def top_users_streak_by_city(self, city: str, limit: int = 10):
        pipeline = [
            {"$match": {"city": city}},
            {"$sort": {"current_streak": -1}},
            {"$limit": limit},
            {
                "$project": {
                    "_id": {"$toString": "$_id"},
                    "name": 1,
                    "email": 1,
                    "city": 1,
                    "current_streak": 1,
                }
            },
        ]
        return list(self.db["users"].aggregate(pipeline))

    # Requerimiento 5 - Comparativa Mensual de Estadísticas por Categoría
    def _category_stats(self, user_doc, category_id, start, end):
        fechas = {"$gte": start, "$lte": end}
        habits_ids = [h["_id"] for h in self.db["habits"].find({"category_id": category_id, "_id": {"$in": user_doc.get("habits_ids", [])}}, {"_id": 1})]
        challenge_ids = [c["_id"] for c in self.db["challenge"].find({"category_id": category_id}, {"_id": 1})]
        return {
            "habitos_empezados": self.db["habits"].count_documents({"_id": {"$in": habits_ids}, "enrolled_date": fechas}),
            "habitos_cumplidos": self.db["habits"].count_documents({"_id": {"$in": habits_ids}, "completed_date": fechas}),
            "retos_empezados": self.db["activity_logs"].count_documents({"user_id": user_doc["_id"], "type": "challenge", "external_id": {"$in": challenge_ids}, "datetime": fechas}),
            "retos_cumplidos": self.db["activity_logs"].count_documents({"user_id": user_doc["_id"], "type": "challenge_completed", "external_id": {"$in": challenge_ids}, "datetime": fechas}),
            "actividades_realizadas": self.db["activity_logs"].count_documents({"user_id": user_doc["_id"], "external_id": {"$in": habits_ids + challenge_ids}, "datetime": fechas}),
        }

    async def monthly_comparison_by_category(self, user_id: str, category_id: str):
        user_doc = self.db["users"].find_one({"_id": user_id})
        if not user_doc:
            return []

        now = datetime.now()
        actual = self._category_stats(user_doc, category_id, *self._month_bounds(now.year, now.month))
        pasado = self._category_stats(user_doc, category_id, *self._month_bounds(*self._previous_month(now.year, now.month)))
        return [
            {"dato": dato, "mes_actual": actual[dato], "mes_pasado": pasado[dato], "diferencia": actual[dato] - pasado[dato]}
            for dato in actual
        ]

    # Requerimiento 6 - Hábitos con Menor Rendimiento o Actividad
    async def lowest_activity_habits(self, user_id: str):
        hace_un_mes = datetime.now() - timedelta(days=30)
        pipeline = [
            {"$match": {"user_id": user_id, "type": "habit", "datetime": {"$gte": hace_un_mes}}},
            {"$group": {"_id": "$external_id", "entradas": {"$sum": 1}}},
            {"$sort": {"entradas": 1}},
            {"$limit": 3},
            {"$lookup": {"from": "habits", "localField": "_id", "foreignField": "_id", "as": "habito"}},
            {"$project": {"_id": 0, "habito": {"$arrayElemAt": ["$habito.title", 0]}, "entradas": "$entradas"}},
        ]
        return list(self.db["activity_logs"].aggregate(pipeline))

    # Requerimiento 7 – Retos con Mayor Tasa de Cumplimiento
    async def top_challenges_completion_rate(self, category_id: str):
        challenge_ids = [c["_id"] for c in self.db["challenge"].find({"category_id": category_id}, {"_id": 1})]
        pipeline = [
            {"$match": {"type": {"$in": ["challenge", "challenge_completed"]}, "external_id": {"$in": challenge_ids}}},
            {"$group": {
                "_id": "$external_id",
                "inscritos": {"$sum": {"$cond": [{"$eq": ["$type", "challenge"]}, 1, 0]}},
                "cumplidos": {"$sum": {"$cond": [{"$eq": ["$type", "challenge_completed"]}, 1, 0]}},
            }},
            {"$project": {
                "inscritos": 1,
                "cumplidos": 1,
                "tasa_cumplimiento": {"$round": [{"$multiply": [{"$divide": ["$cumplidos", "$inscritos"]}, 100]}, 1]},
            }},
            {"$sort": {"tasa_cumplimiento": -1}},
            {"$limit": 5},
            {"$lookup": {"from": "challenge", "localField": "_id", "foreignField": "_id", "as": "reto"}},
            {"$project": {"_id": 0, "titulo": {"$arrayElemAt": ["$reto.title", 0]}, "inscritos": "$inscritos", "cumplidos": "$cumplidos", "tasa_cumplimiento": "$tasa_cumplimiento"}},
        ]
        return list(self.db["activity_logs"].aggregate(pipeline))

    # Requerimiento 8 - Ciudades con Mayor Actividad Global
    async def top_cities_activity_last_month(self):
        now = datetime.now()
        start, end = self._month_bounds(*self._previous_month(now.year, now.month))
        pipeline = [
            {"$match": {"datetime": {"$gte": start, "$lte": end}}},
            {"$group": {"_id": "$user_id", "actividad": {"$sum": 1}}},
            {"$lookup": {"from": "users", "localField": "_id", "foreignField": "_id", "as": "usuario"}},
            {"$unwind": "$usuario"},
            {"$group": {"_id": "$usuario.city", "actividad": {"$sum": "$actividad"}}},
            {"$sort": {"actividad": -1}},
            {"$project": {"_id": 0, "ciudad": "$_id", "actividad": "$actividad"}},
        ]
        return list(self.db["activity_logs"].aggregate(pipeline))