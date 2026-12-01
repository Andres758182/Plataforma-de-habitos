import os

import requests


class Resources:
    def __init__(self, base_url=None):
        self.base_url = (base_url or os.getenv("API_BASE_URL", "http://localhost:8000")).rstrip("/")

    def _get(self, path):
        response = requests.get(f"{self.base_url}{path}", timeout=30)
        response.raise_for_status()
        return response.json()

    def _query(self, name, **params):
        response = requests.post(
            f"{self.base_url}/queries/{name}",
            json=params,
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    def get_catalog(self, name):
        return self._get(f"/catalogs/{name}")["values"]

    def monthly_user_stats(self, user_id, year, month):
        return self._query("monthly_user_stats", user_id=user_id, year=year, month=month)

    def monthly_comparison_by_category(self, user_id, category_id):
        return self._query(
            "monthly_comparison_by_category",
            user_id=user_id,
            category_id=category_id,
        )

    def top_categories_by_user_habits(self, user_id):
        return self._query("top_categories_by_user_habits", user_id=user_id)

    def top_cities_activity_last_month(self):
        return self._query("top_cities_activity_last_month")

    def challenge_friends_recom(self, username):
        return self._query("challenge_friends_recom", username=username)

    def habits_friends(self, username, habit_name):
        return self._query("habits_friends", username=username, habit_name=habit_name)

    def achivement_friends(self, username):
        return self._query("achivement_friends", username=username)

    def users_recom_category(self, username):
        return self._query("users_recom_category", username=username)

    def friends_challenge(self, username):
        return self._query("friends_challenge", username=username)

    def get_retos_cumplidos(self, username, anio):
        return self._query("get_retos_cumplidos", username=username, anio=anio)

    def get_entradas_habito_ultimo_mes(self, username, nombre_habito):
        return self._query(
            "get_entradas_habito_ultimo_mes",
            username=username,
            nombre_habito=nombre_habito,
        )

    def get_rachas_pasadas(self, username, nombre_habito):
        return self._query("get_rachas_pasadas", username=username, nombre_habito=nombre_habito)

    def get_entradas_por_fecha(self, username, fecha):
        return self._query("get_entradas_por_fecha", username=username, fecha=fecha)

    def get_progreso_reto(self, username, nombre_reto):
        return self._query("get_progreso_reto", username=username, nombre_reto=nombre_reto)

    def top_habits_last_month_by_category(self, category_id):
        return self._query("top_habits_last_month_by_category", category_id=category_id)

    def lowest_activity_habits(self, user_id):
        return self._query("lowest_activity_habits", user_id=user_id)

    def top_challenges_completion_rate(self, category_id):
        return self._query("top_challenges_completion_rate", category_id=category_id)

    def get_ultimas_inscripciones(self, username):
        return self._query("get_ultimas_inscripciones", username=username)

    def top_users_streak_by_city(self, city):
        return self._query("top_users_streak_by_city", city=city)

    def users_city(self, username):
        return self._query("users_city", username=username)

    def challenge_city_recom(self, username, category_name):
        return self._query(
            "challenge_city_recom",
            username=username,
            category_name=category_name,
        )

    def get_logros_ultimo_mes(self, username):
        return self._query("get_logros_ultimo_mes", username=username)

    def get_ranking_reto(self, nombre_reto):
        return self._query("get_ranking_reto", nombre_reto=nombre_reto)

    def challenge_habit_category(self, username):
        return self._query("challenge_habit_category", username=username)
