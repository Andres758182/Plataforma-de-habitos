import asyncio

from connect import connect, CASSANDRA_KEYSPACE, CASSANDRA_REPLICATION_FACTOR
from Cassandra import modelCassandra
from Mongo import resourcesMongo
from Dgraph import resourcesDgraph
from populate import populate


def pedir_usuario(mongo):
    usuarios = sorted(mongo.db["users"].distinct("name"))
    print(f"\nUsuarios de ejemplo: {', '.join(usuarios)}")
    return input('Usuario: ').strip()


def pedir_habito(mongo):
    habitos = sorted(mongo.db["habits"].distinct("title"))
    print(f"\nHábitos: {', '.join(habitos)}")
    return input('Hábito: ').strip()


def pedir_reto(mongo):
    retos = sorted(mongo.db["challenge"].distinct("title"))
    print(f"\nRetos: {', '.join(retos)}")
    return input('Reto: ').strip()


def id_usuario(username, mongo):
    usuario = mongo.db["users"].find_one({"name": username}, {"_id": 1})
    return str(usuario["_id"]) if usuario else None


def pedir_categoria(mongo):
    categorias = {
        categoria["name"]: str(categoria["_id"])
        for categoria in mongo.db["category"].find({}, {"name": 1})
    }
    print(f"\nCategorías: {', '.join(categorias)}")
    return categorias.get(input('Categoría: ').strip())


def pedir_ciudad(mongo):
    ciudades = sorted(mongo.db["users"].distinct("city"))
    print(f"\nCiudades: {', '.join(ciudades)}")
    return input('Ciudad: ').strip()


def pedir_nombre_categoria(mongo):
    categorias = sorted(mongo.db["category"].distinct("name"))
    print(f"\nCategorías: {', '.join(categorias)}")
    return input('Categoría: ').strip()


def mostrar(consulta):
    # Para los métodos async de Mongo
    imprimir(asyncio.run(consulta))


def imprimir(resultado):
    if isinstance(resultado, dict):
        resultado = [resultado]
    if not resultado:
        print("Sin resultados")
    for fila in resultado:
        print()
        for campo, valor in fila.items():
            print(f"  {campo}: {valor}")


# ------------------------
# MENU
# ------------------------
def menu(session, db, client_stub,client):

    cassandra = modelCassandra.ResourcesCassandra(session)
    mongo = resourcesMongo.ResourcesMongo(db)
    dgraph = resourcesDgraph.ResourcesDgraph(client, client_stub)

    cassandra.create_keyspace(CASSANDRA_KEYSPACE, CASSANDRA_REPLICATION_FACTOR)
    session.set_keyspace(CASSANDRA_KEYSPACE)
    cassandra.create_schema()

    mongo = resourcesMongo.ResourcesMongo(db)
    mongo.create_indexes()

    while True:
        print("\n--- MENU ---")
        print("1. Crear base de datos")
        print("2. Insertar datos")
        print("3. Estadísticas y Rendimiento General")
        print("4. Red Social y Amigos")
        print("5. Historiales y Seguimiento de Actividad")
        print("6. Hábitos, Retos y Exploración")
        print("7. Ubicación, Rankings y Logros")
        print("8. Salir")

        option = input("Selecciona una opción: ")

        if option == "1":
            print("Opción 1 seleccionada: Crear base de datos")
            # Las bases de datos y esquemas se crean al iniciar el programa.
            

        elif option == "2":
            print("Opción 2 seleccionada: Insertar datos")
            # Los datos se insertan después de crear las bases de datos.
            populate()


        elif option == "3":
            while True:
                print("\n--- Submenú de Estadísticas y Rendimiento General ---")
                print("MongoDB Req. 1 - Consultar estadísticas mensuales generales de un usuario")
                print("MongoDB Req. 5 - Visualizar la comparativa mensual de estadísticas por categoría")
                print("MongoDB Req. 3 - Ver las categorías con mayor inscripción de hábitos por parte del usuario")
                print("MongoDB Req. 8 - Consultar las ciudades con mayor actividad global durante el mes pasado")
                print("5. Salir del submenú de estadísticas y rendimiento general")

                sub_option = input("Selecciona una opción del submenú: ")

                if sub_option == "1":
                    print("MongoDB Req. 1 seleccionada: Consultar estadísticas mensuales generales de un usuario")
                    user_id = id_usuario(pedir_usuario(mongo), mongo)
                    anio = int(input('Año (ejemplo: 2026): ').strip())
                    mes = int(input('Mes (1-12): ').strip())
                    mostrar(mongo.monthly_user_stats(user_id, anio, mes))
                elif sub_option == "2":
                    print("MongoDB Req. 5 seleccionada: Visualizar la comparativa mensual de estadísticas por categoría")
                    user_id = id_usuario(pedir_usuario(mongo), mongo)
                    category_id = pedir_categoria(mongo)
                    mostrar(mongo.monthly_comparison_by_category(user_id, category_id))
                elif sub_option == "3":
                    print("MongoDB Req. 3 seleccionada: Ver las categorías con mayor inscripción de hábitos por parte del usuario")
                    user_id = id_usuario(pedir_usuario(mongo), mongo)
                    mostrar(mongo.top_categories_by_user_habits(user_id))
                elif sub_option == "4":
                    print("MongoDB Req. 8 seleccionada: Consultar las ciudades con mayor actividad global durante el mes pasado")
                    mostrar(mongo.top_cities_activity_last_month())
                elif sub_option == "5":
                    print("Saliendo del submenú de estadísticas y rendimiento general...")
                    break

        elif option == "4":
            while True:
                print("\n--- Submenú de Red Social y Amigos ---")
                print("Dgraph Req. 1 - Explorar los retos de amigos en la categoría principal del usuario")
                print("Dgraph Req. 2 - Buscar amigos con un hábito público específico")
                print("Dgraph Req. 3 - Ver los logros asociados a los hábitos de los amigos")
                print("Dgraph Req. 4 - Encontrar usuarios con mayor afinidad de categorías")
                print("Dgraph Req. 8 - Encontrar amigos de amigos con retos activos en común")
                print("6. Salir del submenú de red social y amigos")

                sub_option = input("Selecciona una opción del submenú: ")

                if sub_option == "1":
                    print("Dgraph Req. 1 seleccionada: Explorar los retos de amigos en la categoría principal del usuario")
                    username = pedir_usuario(mongo)
                    asyncio.run(dgraph.challenge_friends_recom(username))
                elif sub_option == "2":
                    print("Dgraph Req. 2 seleccionada: Buscar amigos con un hábito público específico")
                    username = pedir_usuario(mongo)
                    nombre_habito = pedir_habito(mongo)
                    asyncio.run(dgraph.habits_friends(username, nombre_habito))
                elif sub_option == "3":
                    print("Dgraph Req. 3 seleccionada: Ver los logros asociados a los hábitos de los amigos")
                    username = pedir_usuario(mongo)
                    asyncio.run(dgraph.achivement_friends(username))
                elif sub_option == "4":
                    print("Dgraph Req. 4 seleccionada: Encontrar usuarios con mayor afinidad de categorías")
                    username = pedir_usuario(mongo)
                    asyncio.run(dgraph.users_recom_category(username))
                elif sub_option == "5":
                    print("Dgraph Req. 8 seleccionada: Encontrar amigos de amigos con retos activos en común")
                    username = pedir_usuario(mongo)
                    asyncio.run(dgraph.friends_challenge(username))
                elif sub_option == "6":
                    print("Saliendo del submenú de red social y amigos...")
                    break

        elif option == "5":
            while True:
                print("\n--- Submenú de Historiales y Seguimiento de Actividad ---")
                print("Cassandra Req. 1 - Consultar los retos cumplidos de un usuario en un año")
                print("Cassandra Req. 2 - Ver las entradas recientes de un hábito específico en el último mes")
                print("Cassandra Req. 5 - Consultar las rachas pasadas de un hábito específico")
                print("Cassandra Req. 6 - Obtener las entradas diarias de un usuario filtradas por una fecha específica.")
                print("Cassandra Req. 7 - Consultar el progreso histórico y diario en un reto específico")
                print("6. Salir del submenú de historiales y seguimiento de actividad")

                sub_option = input("Selecciona una opción del submenú: ")

                if sub_option == "1":
                    print("Cassandra Req. 1 seleccionada: Consultar los retos cumplidos de un usuario en un año")
                    username = pedir_usuario(mongo)
                    anio = int(input('Año (ejemplo: 2026): ').strip())
                    imprimir(cassandra.get_retos_cumplidos(username, anio))
                elif sub_option == "2":
                    print("Cassandra Req. 2 seleccionada: Ver las entradas recientes de un hábito específico en el último mes")
                    username = pedir_usuario(mongo)
                    nombre_habito = pedir_habito(mongo)
                    imprimir(cassandra.get_entradas_habito_ultimo_mes(username, nombre_habito))
                elif sub_option == "3":
                    print("Cassandra Req. 5 seleccionada: Consultar las rachas pasadas de un hábito específico")
                    username = pedir_usuario(mongo)
                    nombre_habito = pedir_habito(mongo)
                    imprimir(cassandra.get_rachas_pasadas(username, nombre_habito))
                elif sub_option == "4":
                    print("Cassandra Req. 6 seleccionada: Obtener las entradas diarias de un usuario filtradas por una fecha específica")
                    username = pedir_usuario(mongo)
                    fecha = input('Fecha (ejemplo: 2026-11-20): ').strip()
                    imprimir(cassandra.get_entradas_por_fecha(username, fecha))
                elif sub_option == "5":
                    print("Cassandra Req. 7 seleccionada: Consultar el progreso histórico y diario en un reto específico")
                    username = pedir_usuario(mongo)
                    nombre_reto = pedir_reto(mongo)
                    imprimir(cassandra.get_progreso_reto(username, nombre_reto))
                elif sub_option == "6":
                    print("Saliendo del submenú de historiales y seguimiento de actividad...")
                    break

        elif option == "6":
            while True:
                print("\n--- Submenú de Exploración y Análisis de Datos ---")
                print("MongoDB Req. 2 - Buscar los 5 hábitos más populares del mes pasado por categoría.")
                print("MongoDB Req. 6 - Identificar los 3 hábitos con menor rendimiento o actividad del usuario en el último mes.")
                print("MongoDB Req. 7 - Consultar los 5 retos de una categoría con mayor tasa de cumplimiento.")
                print("Dgraph Req. 5 - Buscar retos relacionados con la categoría del último hábito iniciado.")
                print("Cassandra Req. 3 - Consultar los últimos 5 retos a los que se inscribió un usuario.")
                print("6. Salir del submenú de exploración y análisis de datos.")

                sub_option = input("Selecciona una opción del submenú: ")

                if sub_option == "1":
                    print("MongoDB Req. 2 seleccionada: Buscar los 5 hábitos más populares del mes pasado por categoría.")
                    category_id = pedir_categoria(mongo)
                    mostrar(mongo.top_habits_last_month_by_category(category_id))
                elif sub_option == "2":
                    print("MongoDB Req. 6 seleccionada: Identificar los 3 hábitos con menor rendimiento o actividad del usuario en el último mes.")
                    user_id = id_usuario(pedir_usuario(mongo), mongo)
                    mostrar(mongo.lowest_activity_habits(user_id))
                elif sub_option == "3":
                    print("MongoDB Req. 7 seleccionada: Consultar los 5 retos de una categoría con mayor tasa de cumplimiento.")
                    category_id = pedir_categoria(mongo)
                    mostrar(mongo.top_challenges_completion_rate(category_id))
                elif sub_option == "4":
                    print("Dgraph Req. 5 seleccionada: Buscar retos relacionados con la categoría del último hábito iniciado.")
                    username = pedir_usuario(mongo)
                    asyncio.run(dgraph.challenge_habit_category(username))
                elif sub_option == "5":
                    print("Cassandra Req. 3 seleccionada: Consultar los últimos 5 retos a los que se inscribió un usuario.")
                    username = pedir_usuario(mongo)
                    imprimir(cassandra.get_ultimas_inscripciones(username))
                elif sub_option == "6":
                    print("Saliendo del submenú de exploración y análisis de datos...")
                    break

        elif option == "7":
            while True:
                print("\n--- Submenú de Ubicación, Rankings y Logros ---")
                print("MongoDB Req. 4 - Consultar el top de los 10 usuarios con mayor racha filtrados por ciudad.")
                print("Dgraph Req. 6 - Encontrar usuarios residentes en la misma ciudad de referencia.")
                print("Dgraph Req. 7 - Buscar retos de una categoría específica inscritos por usuarios de una ciudad dada.")
                print("Cassandra Req. 4 - Ver los logros recientes ganados por un usuario en el último mes.")
                print("Cassandra Req. 8 - Consultar el ranking de los top 5 usuarios en cumplir un reto específico.")
                print("6. Salir del submenú de ubicación, rankings y logros.")

                sub_option = input("Selecciona una opción del submenú: ")

                if sub_option == "1":
                    print("MongoDB Req. 4 seleccionada: Consultar el top de los 10 usuarios con mayor racha filtrados por ciudad.")
                    ciudad = pedir_ciudad(mongo)
                    mostrar(mongo.top_users_streak_by_city(ciudad))
                elif sub_option == "2":
                    print("Dgraph Req. 6 seleccionada: Encontrar usuarios residentes en la misma ciudad de referencia.")
                    username = pedir_usuario(mongo)
                    asyncio.run(dgraph.users_city(username))
                elif sub_option == "3":
                    print("Dgraph Req. 7 seleccionada: Buscar retos de una categoría específica inscritos por usuarios de una ciudad dada.")
                    username = pedir_usuario(mongo)
                    nombre_categoria = pedir_nombre_categoria(mongo)
                    asyncio.run(dgraph.challenge_city_recom(username, nombre_categoria))
                elif sub_option == "4":
                    print("Cassandra Req. 4 seleccionada: Ver los logros recientes ganados por un usuario en el último mes.")
                    username = pedir_usuario(mongo)
                    imprimir(cassandra.get_logros_ultimo_mes(username))
                elif sub_option == "5":
                    print("Cassandra Req. 8 seleccionada: Consultar el ranking de los top 5 usuarios en cumplir un reto específico.")
                    nombre_reto = pedir_reto(mongo)
                    imprimir(cassandra.get_ranking_reto(nombre_reto))
                elif sub_option == "6":
                    print("Saliendo del submenú de ubicación, rankings y logros...")
                    break

        elif option == "8":
            print("Saliendo del programa...")
            break

# ------------------------
# MAIN
# ------------------------
def main():
    session,db,client_stub,client = connect()

    menu(session, db, client_stub,client)


if __name__ == "__main__":
    main()