import asyncio
import os

import pydgraph
import csv
import json
from collections import Counter

class ResourcesDgraph:
    def __init__(self, client, client_stub):
        self.client = client
        self.client_stub = client_stub

    schema = """
    username: string @index(hash) .
    age: int .
    gender: string .
    city_name: string @index(hash) .
    country: string .
    habit_name: string @index(hash) .
    creation_date: string .
    type: string .
    goal: string .
    category_name: string .
    challenge_name: string @index(hash) .
    goal: int .
    description: string .
    duration: int .
    cuantity: int .
    title: string .
    description: string .

    HAS_HABIT: [uid] @reverse .
    PARTICIPATES_IN: [uid] @reverse .
    FRIENDS_WITH: [uid] .
    WINS_A: [uid] .
    LIVE_IN: [uid] @reverse .
    BELONG: [uid] @reverse .
    OWN: [uid] .
    PERTAIN: [uid] @reverse .
    HAVE: [uid] .

    type Users {
        username
        age
        gender
        HAS_HABIT
        PARTICIPATES_IN
        FRIENDS_WITH
        WINS_A
        LIVE_IN
    }

    type City {
        city_name
        country
    }

    type Habit {
        habit_name
        creation_date
        type
        goal
        BELONG
        HAVE
    }

    type Category {
        category_name
    }

    type Challenge {
        challenge_name
        goal
        description
        duration
        OWN
        PERTAIN
    }

    type Achivement {
        cuantity
        title
        description
    }
    
    """

    async def create_schema(self, schema):
        try:
            self.client.alter(pydgraph.Operation(schema=schema))
            op = pydgraph.Operation(schema=schema)
            self.client.alter(op)
        finally:
            self.client_stub.close()

    async def drop_all(self):
        op = pydgraph.Operation(drop_all=True)
        self.client.alter(op)

    async def parse_location(self, location_str):
        lon, lat = location_str.split(",")
        return {"type": "Point", "coordinates": [float(lon), float(lat)]}

    async def load_node(self, node):
        txn = self.client.txn()
        try:
            res = txn.mutate(set_obj=node)
            txn.commit()
            return res.uids
        finally:
            txn.discard()

    async def create_edges(self, csvtxt, node1_uids, node2_uids, col1_name, col2_name, relation):
        txn = self.client.txn()
        try:
            with open(csvtxt) as f:
                reader = csv.DictReader(f)
                for row in reader:
                    txn.mutate(set_obj={
                        "uid": node1_uids[row[col1_name]],
                        relation: {
                            "uid": node2_uids[row[col2_name]]
                        }
                    })

            txn.commit()
        finally:
            txn.discard()

    async def challenge_friends_recom(self, username):
        top_cat_query = """
        query top_user_category($username: string) {
          user(func: eq(username, $username)) {
            PARTICIPATES_IN {
              user_ch_uid as uid
            }
          }

          top_category(func: type(Category), orderdesc: val(cat_count), first: 1) @cascade {
            category_name
            cat_count as count(~PERTAIN @filter(uid(user_ch_uid)))
          }
        }
        """

        cat_res = self.client.txn(read_only=True).query(top_cat_query, variables={"$username": username})
        cat_data = json.loads(cat_res.json)

        top_cats = cat_data.get("top_category", [])
        if not top_cats or top_cats[0].get("cat_count", 0) == 0:
            print(json.dumps([], indent=2, ensure_ascii=False))
            return

        top_category = top_cats[0]["category_name"]

        friends_query = """
        query friends_challenges_by_category($username: string, $category: string) {
          user(func: eq(username, $username)) {
            FRIENDS_WITH {
              PARTICIPATES_IN @cascade {
                challenge_name
                description
                duration
                PERTAIN @filter(eq(category_name, $category)) {
                  category_name
                }
              }
            }
          }
        }
        """

        friends_res = self.client.txn(read_only=True).query(
            friends_query,
            variables={"$username": username, "$category": top_category},
        )
        friends_data = json.loads(friends_res.json)

        challenges = []
        seen = set()

        for u in friends_data.get("user", []):
            for friend in u.get("FRIENDS_WITH", []):
                for ch in friend.get("PARTICIPATES_IN", []):
                    item = {
                        "titulo": ch.get("challenge_name"),
                        "descripcion": ch.get("description"),
                        "duracion": ch.get("duration"),
                    }
                    key = (item["titulo"], item["descripcion"], item["duracion"])
                    if key not in seen:
                        seen.add(key)
                        challenges.append(item)

        print(json.dumps(challenges, indent=2, ensure_ascii=False))

    async def habits_friends(self, username, habit_name):
        query = """
        query habits_friends($username: string, $habit_name: string) {
          user(func: eq(username, $username)) {
            FRIENDS_WITH @cascade {
              username
              HAS_HABIT @filter(eq(habit_name, $habit_name)) {
                habit_name
              }
            }
          }
        }
        """
        res = self.client.txn(read_only=True).query(query, variables={"$username": username, "$habit_name": habit_name})
        data = json.loads(res.json)

        friends = []
        for u in data.get("user", []):
            for f in u.get("FRIENDS_WITH", []):
                friends.append({
                    "username": f.get("username"),
                    "habito": habit_name,
                })

        print(json.dumps(friends, indent=2, ensure_ascii=False))

    async def achivement_friends(self, username):
        query = """
        query achivement_friends($username: string) {
          user(func: eq(username, $username)) {
            FRIENDS_WITH {
              username
              HAS_HABIT {
                habit_name
                HAVE {
                  title
                  description
                  cuantity
                }
              }
            }
          }
        }
        """
        res = self.client.txn(read_only=True).query(query, variables={"$username": username})
        data = json.loads(res.json)

        result = []
        for u in data.get("user", []):
            for f in u.get("FRIENDS_WITH", []):
                for h in f.get("HAS_HABIT", []):
                    logros = [
                        {
                            "titulo": ach.get("title"),
                            "descripcion": ach.get("description"),
                        }
                        for ach in h.get("HAVE", [])
                    ]
                    result.append({
                        "amigo": f.get("username"),
                        "habito": h.get("habit_name"),
                        "logros": logros,
                    })

        print(json.dumps(result, indent=2, ensure_ascii=False))

    async def users_recom_category(self, username):
        top_cat_query = """
        query top_user_category($username: string) {
          user(func: eq(username, $username)) {
            HAS_HABIT {
              user_h_uid as uid
            }
          }

          top_category(func: type(Category), orderdesc: val(cat_count), first: 1) @cascade {
            category_name
            cat_count as count(~BELONG @filter(uid(user_h_uid)))
          }
        }
        """

        cat_res = self.client.txn(read_only=True).query(top_cat_query, variables={"$username": username})
        cat_data = json.loads(cat_res.json)

        top_cats = cat_data.get("top_category", [])
        if not top_cats or top_cats[0].get("cat_count", 0) == 0:
            print(json.dumps([], indent=2, ensure_ascii=False))
            return

        top_category = top_cats[0]["category_name"]

        query = """
        query users_by_top_category($username: string, $category: string) {
          users(func: type(Users)) @filter(not(eq(username, $username))) @cascade {
            username
            HAS_HABIT @cascade {
              BELONG @filter(eq(category_name, $category)) {
                coincidencias as count(category_name)
              }
            }
            total_coincidencias as sum(val(coincidencias))
          }
        }
        """
        res = self.client.txn(read_only=True).query(query, variables={"$username": username, "$category": top_category})
        data = json.loads(res.json)

        users = []
        for u in data.get("users", []):
            count_val = 0
            for h in u.get("HAS_HABIT", []):
                for b in h.get("BELONG", []):
                    count_val += b.get("coincidencias", 0)
            users.append({
                "username": u.get("username"),
                "coincidencias": count_val,
            })

        users.sort(key=lambda x: x["coincidencias"], reverse=True)
        print(json.dumps(users, indent=2, ensure_ascii=False))

    async def challenge_habit_category(self, username):
        last_habit_query = """
        query last_user_habit_category($username: string) {
          user(func: eq(username, $username)) {
            HAS_HABIT(orderdesc: creation_date, first: 1) {
              BELONG {
                cat_uid as uid
              }
            }
          }

          challenges(func: type(Challenge)) @cascade {
            challenge_name
            goal
            description
            PERTAIN @filter(uid(cat_uid)) {
              category_name
            }
          }
        }
        """
        res = self.client.txn(read_only=True).query(last_habit_query, variables={"$username": username})
        data = json.loads(res.json)

        challenges = []
        seen = set()
        for ch in data.get("challenges", []):
            item = {
                "titulo": ch.get("challenge_name"),
                "objetivo": ch.get("goal"),
                "descripcion": ch.get("description"),
            }
            key = (item["titulo"], item["objetivo"], item["descripcion"])
            if key not in seen:
                seen.add(key)
                challenges.append(item)

        print(json.dumps(challenges, indent=2, ensure_ascii=False))

    async def users_city(self, username):
        query = """
        query users_in_same_city($username: string) {
          ref_user as var(func: eq(username, $username)) {
            LIVE_IN {
              city_uid as uid
            }
          }

          users(func: type(Users)) @filter(not(eq(username, $username))) @cascade {
            username
            age
            gender
            LIVE_IN @filter(uid(city_uid)) {
              city_name
            }
          }
        }
        """
        res = self.client.txn(read_only=True).query(query, variables={"$username": username})
        data = json.loads(res.json)

        users = [
            {
                "username": u.get("username"),
                "age": u.get("age"),
                "gender": u.get("gender"),
            }
            for u in data.get("users", [])
        ]

        print(json.dumps(users, indent=2, ensure_ascii=False))

    async def challenge_city_recom(self, username, category_name):
        query = """
        query challenges_by_city_and_category($username: string, $category_name: string) {
          ref_user as var(func: eq(username, $username)) {
            LIVE_IN {
              city_uid as uid
            }
          }

          city_users as var(func: type(Users)) @cascade {
            LIVE_IN @filter(uid(city_uid)) {
              uid
            }
          }

          challenges(func: type(Challenge)) @cascade {
            challenge_name
            goal
            description
            duration
            PERTAIN @filter(eq(category_name, $category_name)) {
              category_name
            }
            ~PARTICIPATES_IN @filter(uid(city_users)) {
              uid
            }
          }
        }
        """
        res = self.client.txn(
            read_only=True
        ).query(query, variables={"$username": username, "$category_name": category_name})
        data = json.loads(res.json)

        challenges = [
            {
                "titulo": ch.get("challenge_name"),
                "objetivo": ch.get("goal"),
                "descripcion": ch.get("description"),
                "duracion": ch.get("duration"),
            }
            for ch in data.get("challenges", [])
        ]

        print(json.dumps(challenges, indent=2, ensure_ascii=False))

    async def friends_challenge(self, username):
        query = """
        query friends_of_friends_common_challenges($username: string) {
          user(func: eq(username, $username)) {
            uid
            my_challenges as PARTICIPATES_IN {
              uid
            }
            direct_friends as FRIENDS_WITH {
              uid
            }
          }

          fof(func: type(Users)) @filter(not(uid(user)) AND not(uid(direct_friends))) @cascade {
            username
            ~FRIENDS_WITH @filter(uid(direct_friends)) {
              uid
            }
            PARTICIPATES_IN @filter(uid(my_challenges)) {
              challenge_name
            }
          }
        }
        """
        res = self.client.txn(read_only=True).query(query, variables={"$username": username})
        data = json.loads(res.json)

        result = [
            {
                "username": f.get("username"),
                "retos_en_comun": [ch.get("challenge_name") for ch in f.get("PARTICIPATES_IN", [])],
            }
            for f in data.get("fof", [])
        ]

        print(json.dumps(result, indent=2, ensure_ascii=False))


async def menu_dgraph(resources):
    while True:
        print(
            "\n--- Menú de pruebas Dgraph ---\n"
            "1. Crear/actualizar esquema\n"
            "2. Eliminar todos los datos y esquema\n"
            "3. Convertir ubicación (longitud,latitud)\n"
            "4. Cargar nodo desde JSON\n"
            "5. Crear relaciones desde CSV\n"
            "6. Retos de amigos en la categoría principal\n"
            "7. Amigos que tienen un hábito\n"
            "8. Logros de los hábitos de amigos\n"
            "9. Usuarios recomendados por categoría\n"
            "10. Retos de la categoría del último hábito\n"
            "11. Usuarios de la misma ciudad\n"
            "12. Retos de una categoría en la ciudad\n"
            "13. Retos en común de amigos de amigos\n"
            "0. Salir"
        )
        option = input("Selecciona una opción: ").strip()
        if option == "0":
            return
        if option == "1":
            await resources.create_schema(resources.schema)
            print("Esquema aplicado.")
        elif option == "2":
            confirmation = input(
                "Esto eliminará TODOS los datos y el esquema. Escribe 'ELIMINAR' para confirmar: "
            ).strip()
            if confirmation == "ELIMINAR":
                await resources.drop_all()
                print("Datos y esquema eliminados.")
            else:
                print("Operación cancelada.")
        elif option == "3":
            location = input("Ubicación (longitud,latitud): ").strip()
            result = await resources.parse_location(location)
            print(json.dumps(result, indent=2, ensure_ascii=False))
        elif option == "4":
            node = json.loads(input("Nodo JSON: ").strip())
            result = await resources.load_node(node)
            print(json.dumps(result, indent=2, ensure_ascii=False))
        elif option == "5":
            csv_path = input("Ruta del archivo CSV: ").strip()
            node1_uids = json.loads(input("Mapa de UID del primer nodo (JSON): ").strip())
            node2_uids = json.loads(input("Mapa de UID del segundo nodo (JSON): ").strip())
            col1_name = input("Nombre de columna 1: ").strip()
            col2_name = input("Nombre de columna 2: ").strip()
            relation = input("Nombre de la relación: ").strip()
            await resources.create_edges(
                csv_path, node1_uids, node2_uids, col1_name, col2_name, relation
            )
            print("Relaciones creadas.")
        elif option in {"6", "7", "8", "9", "10", "11", "12", "13"}:
            username = input("Usuario: ").strip()
            if option == "6":
                await resources.challenge_friends_recom(username)
            elif option == "7":
                habit_name = input("Nombre del hábito: ").strip()
                await resources.habits_friends(username, habit_name)
            elif option == "8":
                await resources.achivement_friends(username)
            elif option == "9":
                await resources.users_recom_category(username)
            elif option == "10":
                await resources.challenge_habit_category(username)
            elif option == "11":
                await resources.users_city(username)
            elif option == "12":
                category_name = input("Nombre de la categoría: ").strip()
                await resources.challenge_city_recom(username, category_name)
            else:
                await resources.friends_challenge(username)
        else:
            print("Opción no válida.")


def main():
    client_stub = pydgraph.DgraphClientStub(
        os.getenv("DGRAPH_ADDRESS", "localhost:9080")
    )
    try:
        client = pydgraph.DgraphClient(client_stub)
        asyncio.run(menu_dgraph(ResourcesDgraph(client, client_stub)))
    finally:
        client_stub.close()


if __name__ == "__main__":
    main()