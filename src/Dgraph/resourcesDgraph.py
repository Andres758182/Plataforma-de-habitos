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
    category_name: string .
    challenge_name: string @index(hash) .
    goal: int .
    description: string .
    duration: int .
    cuantity: int .
    title: string .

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

    async def create_edges(
        self,
        csvtxt,
        node1_uids,
        node2_uids,
        col1_name,
        col2_name,
        relation,
        filter_column=None,
        filter_value=None,
        edge_limit=None,
    ):
        txn = self.client.txn()
        try:
            edge_count = 0
            with open(csvtxt, encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if filter_column is not None and row.get(filter_column) != filter_value:
                        continue

                    source_id = row[col1_name]
                    if source_id not in node1_uids:
                        raise ValueError(f"No existe {col1_name}={source_id!r} en el mapa de nodos")

                    for target_id in filter(None, (row[col2_name] or "").split(";")):
                        if target_id not in node2_uids:
                            raise ValueError(f"No existe {col2_name}={target_id!r} en el mapa de nodos")
                        txn.mutate(set_obj={
                            "uid": node1_uids[source_id],
                            relation: {
                                "uid": node2_uids[target_id]
                            }
                        })
                        edge_count += 1
                        if edge_limit is not None and edge_count >= edge_limit:
                            break
                    if edge_limit is not None and edge_count >= edge_limit:
                        break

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

          categories as var(func: type(Category)) {
            cat_count as count(~PERTAIN @filter(uid(user_ch_uid)))
          }

          top_category(func: uid(categories), orderdesc: val(cat_count), first: 1) {
            category_name
            cat_count: val(cat_count)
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

          categories as var(func: type(Category)) {
            cat_count as count(~BELONG @filter(uid(user_h_uid)))
          }

          top_category(func: uid(categories), orderdesc: val(cat_count), first: 1) {
            category_name
            cat_count: val(cat_count)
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
                coincidencias: val(coincidencias)
              }
            }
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
          var(func: eq(username, $username)) {
            ref_user as uid
            LIVE_IN {
              city_uid as uid
            }
          }

          city_users as var(func: type(Users)) @cascade {
            LIVE_IN @filter(uid(city_uid)) {
              uid
            }
          }

          users(func: uid(city_users)) @filter(not(uid(ref_user))) {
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
          var(func: eq(username, $username)) {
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
          user as var(func: eq(username, $username)) {
            my_challenges as PARTICIPATES_IN
            direct_friends as FRIENDS_WITH
          }

          var(func: uid(direct_friends)) {
            second_level as FRIENDS_WITH
          }

          fof(func: type(Users)) @filter(uid(second_level) AND not(uid(user)) AND not(uid(direct_friends))) @cascade {
            username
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

