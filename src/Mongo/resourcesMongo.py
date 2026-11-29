import falcon;
from bson.objectid import ObjectId
from datetime import datetime
from calendar import monthrange
import json
import asyncio
import os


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
        "satatus": str,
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

    async def insert_document(self, data, type, col):
        data = self.validate_data(data, type)
        result = self.db[col].insert_one(data)
        data['_id'] = str(result.inserted_id)
        return data

    async def insert_documents(self, data, type, col):
            data = json.loads(data)
            self.db[col].insert_many(data)

    async def get_document_by_id(self, _id, col):
        document = self.db[col].find_one({'_id': ObjectId(_id)})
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
        start_str = f"{year:04d}-{month:02d}-01"
        end_str = f"{year:04d}-{month:02d}-{last_day:02d}T23:59:59"
        return start_str, end_str

    @staticmethod
    def _previous_month(year: int, month: int):
        if month == 1:
            return year - 1, 12
        return year, month - 1

    # Requerimiento 1 - Estadísticas Mensuales Generales de un Usuario
    async def monthly_user_stats(self, user_id: str, year: int, month: int):
        start_str, end_str = self._month_bounds(year, month)
        user_oid = ObjectId(user_id) if ObjectId.is_valid(user_id) else None

        user_doc = self.db["users"].find_one({"_id": user_oid}) if user_oid else self.db["users"].find_one({"_id": user_id})
        current_streak = user_doc.get("current_streak", 0) if user_doc else 0

        habit_ids_str = [str(x) for x in (user_doc.get("habits_ids", []) if user_doc else [])]
        habit_oids = [ObjectId(x) for x in habit_ids_str if ObjectId.is_valid(x)]

        challenge_ids_str = [str(x) for x in (user_doc.get("challenge_ids", []) if user_doc else [])]
        challenge_oids = [ObjectId(x) for x in challenge_ids_str if ObjectId.is_valid(x)]

        habits_started = self.db["habits"].count_documents({
            "$or": [{"_id": {"$in": habit_oids}}, {"_id": {"$in": habit_ids_str}}],
            "enrolled_date": {"$gte": start_str, "$lte": end_str},
        })
        habits_completed = self.db["habits"].count_documents({
            "$or": [{"_id": {"$in": habit_oids}}, {"_id": {"$in": habit_ids_str}}],
            "completed_date": {"$gte": start_str, "$lte": end_str},
        })

        challenges_started = self.db["challenge"].count_documents({
            "$or": [{"_id": {"$in": challenge_oids}}, {"_id": {"$in": challenge_ids_str}}],
            "start_date": {"$gte": start_str, "$lte": end_str},
        })
        challenges_completed = self.db["challenge"].count_documents({
            "$or": [{"_id": {"$in": challenge_oids}}, {"_id": {"$in": challenge_ids_str}}],
            "end_date": {"$gte": start_str, "$lte": end_str},
        })

        total_activities = self.db["activity_logs"].count_documents({
            "user_id": str(user_id),
            "datetime": {"$gte": start_str, "$lte": end_str},
        })

        return {
            "user_id": str(user_id),
            "periodo": f"{year:04d}-{month:02d}",
            "racha_actual": current_streak,
            "habitos_empezados": habits_started,
            "habitos_cumplidos": habits_completed,
            "retos_empezados": challenges_started,
            "retos_cumplidos": challenges_completed,
            "total_actividades": total_activities,
            "total_realizados_general": habits_completed + challenges_completed + total_activities,
        }

    # Requerimiento 2 - Hábitos Populares del Mes Pasado por Categoría
    async def top_habits_last_month_by_category(self, category_id: str, ref_year: int = None, ref_month: int = None):
        now = datetime.now()
        y, m = self._previous_month(ref_year or now.year, ref_month or now.month)
        start_str, end_str = self._month_bounds(y, m)

        cat_id_str = str(category_id)
        habits_in_cat = list(self.db["habits"].find({"category_id": cat_id_str}))
        habit_id_map = {str(h["_id"]): h for h in habits_in_cat}
        habit_keys = list(habit_id_map.keys())

        pipeline = [
            {
                "$match": {
                    "type": "habit",
                    "external_id": {"$in": habit_keys},
                    "datetime": {"$gte": start_str, "$lte": end_str},
                }
            },
            {
                "$group": {
                    "_id": "$external_id",
                    "interacciones": {"$sum": 1},
                }
            },
            {"$sort": {"interacciones": -1}},
            {"$limit": 5},
        ]

        results = []
        for row in self.db["activity_logs"].aggregate(pipeline):
            h = habit_id_map.get(row["_id"], {})
            results.append({
                "habit_id": row["_id"],
                "title": h.get("title"),
                "description": h.get("description"),
                "interacciones": row["interacciones"],
            })
        return results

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
    
    # Requerimiento 6 - Hábitos con Menor Rendimiento o Actividad
   

    # Requerimiento 7 – Retos con Mayor Tasa de Cumplimiento
   

    # Requerimiento 8 - Ciudades con Mayor Actividad Global

