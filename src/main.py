import asyncio
import os

from connect import connect_cassandra, connect_mongo, CASSANDRA_KEYSPACE, CASSANDRA_REPLICATION_FACTOR
from Cassandra import modelCassandra
from Mongo import resourcesMongo

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")


def pedir_usuario():
    usuarios = [u['name'] for u in modelCassandra.leer_csv('users.csv')]
    print(f"\nUsuarios de ejemplo: {', '.join(usuarios)}")
    return input('Usuario: ').strip()


def pedir_habito():
    habitos = sorted({h['title'] for h in modelCassandra.leer_csv('habits.csv')})
    print(f"\nHábitos: {', '.join(habitos)}")
    return input('Hábito: ').strip()


def pedir_reto():
    retos = [r['title'] for r in modelCassandra.leer_csv('challenge.csv')]
    print(f"\nRetos: {', '.join(retos)}")
    return input('Reto: ').strip()


def id_usuario(username):
    usuarios = {u['name']: u['_id'] for u in modelCassandra.leer_csv('users.csv')}
    return usuarios.get(username)


def pedir_categoria():
    categorias = {c['name']: c['_id'] for c in modelCassandra.leer_csv('category.csv')}
    print(f"\nCategorías: {', '.join(categorias)}")
    return categorias.get(input('Categoría: ').strip())


def pedir_ciudad():
    ciudades = sorted({u['city'] for u in modelCassandra.leer_csv('users.csv')})
    print(f"\nCiudades: {', '.join(ciudades)}")
    return input('Ciudad: ').strip()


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
def menu(session, db):
    cassandra = modelCassandra.ResourcesCassandra(session)
    mongo = resourcesMongo.ResourcesMongo(db)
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
            # Agregar aquí la lógica para crear la base de datos
        elif option == "2":
            print("Opción 2 seleccionada: Insertar datos")
            cassandra.bulk_insert()
            print("Datos de Cassandra insertados")
            mongo.bulk_insert()
            print("Datos de MongoDB insertados")
        elif option == "3":
            while True:
                print("\n--- Submenú de Estadísticas y Rendimiento General ---")
                print("1. Consultar estadísticas mensuales generales de un usuario")
                print("2. Visualizar la comparativa mensual de estadísticas por categoría")
                print("3. Ver las categorías con mayor inscripción de hábitos por parte del usuario")
                print("4. Consultar las ciudades con mayor actividad global durante el mes pasado")
                print("5. Salir del submenú de estadísticas y rendimiento general")

                sub_option = input("Selecciona una opción del submenú: ")

                if sub_option == "1":
                    print("Sub-opción 1 seleccionada: Consultar estadísticas mensuales generales de un usuario")
                    user_id = id_usuario(pedir_usuario())
                    anio = int(input('Año (ejemplo: 2026): ').strip())
                    mes = int(input('Mes (1-12): ').strip())
                    mostrar(mongo.monthly_user_stats(user_id, anio, mes))
                elif sub_option == "2":
                    print("Sub-opción 2 seleccionada: Visualizar la comparativa mensual de estadísticas por categoría")
                    user_id = id_usuario(pedir_usuario())
                    category_id = pedir_categoria()
                    mostrar(mongo.monthly_comparison_by_category(user_id, category_id))
                elif sub_option == "3":
                    print("Sub-opción 3 seleccionada: Ver las categorías con mayor inscripción de hábitos por parte del usuario")
                    user_id = id_usuario(pedir_usuario())
                    mostrar(mongo.top_categories_by_user_habits(user_id))
                elif sub_option == "4":
                    print("Sub-opción 4 seleccionada: Consultar las ciudades con mayor actividad global durante el mes pasado")
                    mostrar(mongo.top_cities_activity_last_month())
                elif sub_option == "5":
                    print("Saliendo del submenú de estadísticas y rendimiento general...")
                    break

        elif option == "4":
            while True:
                print("\n--- Submenú de Red Social y Amigos ---")
                print("1. Consultar la lista de amigos de un usuario")
                print("2. Ver la actividad reciente de los amigos")
                print("3. Explorar los retos de amigos en la categoría principal del usuario")
                print("4. Obtener el historial y métricas de uso de un hábito público específico por parte de los amigos")
                print("5. Ver los logros asociados a los hábitos de los amigos")
                print("6. Salir del submenú de red social y amigos")

                sub_option = input("Selecciona una opción del submenú: ")

                if sub_option == "1":
                    print("Sub-opción 1 seleccionada: Consultar la lista de amigos de un usuario")
                    # Agregar aquí la lógica para consultar la lista de amigos de un usuario
                elif sub_option == "2":
                    print("Sub-opción 2 seleccionada: Ver la actividad reciente de los amigos")
                    # Agregar aquí la lógica para ver la actividad reciente de los amigos
                elif sub_option == "3":
                    print("Sub-opción 3 seleccionada: Explorar los retos de amigos en la categoría principal del usuario")
                    # Agregar aquí la lógica para explorar los retos de amigos en la categoría principal del usuario
                elif sub_option == "4":
                    print("Sub-opción 4 seleccionada: Obtener el historial y métricas de uso de un hábito público específico por parte de los amigos")
                    # Agregar aquí la lógica para obtener el historial y métricas de uso de un hábito público específico por parte de los amigos
                elif sub_option == "5":
                    print("Sub-opción 5 seleccionada: Ver los logros asociados a los hábitos de los amigos")
                    # Agregar aquí la lógica para ver los logros asociados a los hábitos de los amigos
                elif sub_option == "6":
                    print("Saliendo del submenú de red social y amigos...")
                    break

        elif option == "5":
            while True:
                print("\n--- Submenú de Historiales y Seguimiento de Actividad ---")
                print("1. Consultar los retos cumplidos de un usuario en un año")
                print("2. Ver las entradas recientes de un hábito específico en el último mes")
                print("3. Consultar las rachas pasadas de un hábito específico")
                print("4. Obtener las entradas diarias de un usuario filtradas por una fecha específica.")
                print("5. Consultar el progreso histórico y diario en un reto específico")
                print("6. Salir del submenú de historiales y seguimiento de actividad")

                sub_option = input("Selecciona una opción del submenú: ")

                if sub_option == "1":
                    print("Sub-opción 1 seleccionada: Consultar los retos cumplidos de un usuario en un año")
                    username = pedir_usuario()
                    anio = int(input('Año (ejemplo: 2026): ').strip())
                    imprimir(cassandra.get_retos_cumplidos(username, anio))
                elif sub_option == "2":
                    print("Sub-opción 2 seleccionada: Ver las entradas recientes de un hábito específico en el último mes")
                    username = pedir_usuario()
                    nombre_habito = pedir_habito()
                    imprimir(cassandra.get_entradas_habito_ultimo_mes(username, nombre_habito))
                elif sub_option == "3":
                    print("Sub-opción 3 seleccionada: Consultar las rachas pasadas de un hábito específico")
                    username = pedir_usuario()
                    nombre_habito = pedir_habito()
                    imprimir(cassandra.get_rachas_pasadas(username, nombre_habito))
                elif sub_option == "4":
                    print("Sub-opción 4 seleccionada: Obtener las entradas diarias de un usuario filtradas por una fecha específica")
                    username = pedir_usuario()
                    fecha = input('Fecha (ejemplo: 2026-11-20): ').strip()
                    imprimir(cassandra.get_entradas_por_fecha(username, fecha))
                elif sub_option == "5":
                    print("Sub-opción 5 seleccionada: Consultar el progreso histórico y diario en un reto específico")
                    username = pedir_usuario()
                    nombre_reto = pedir_reto()
                    imprimir(cassandra.get_progreso_reto(username, nombre_reto))
                elif sub_option == "6":
                    print("Saliendo del submenú de historiales y seguimiento de actividad...")
                    break

        elif option == "6":
            while True:
                print("\n--- Submenú de Exploración y Análisis de Datos ---")
                print("1. Buscar los 5 hábitos más populares del mes pasado por categoría.")
                print("2. Identificar los 3 hábitos con menor rendimiento o actividad del usuario en el último mes.")
                print("3. Consultar los 5 retos de una categoría con mayor tasa de cumplimiento.")
                print("4. Buscar retos relacionados con la categoría del último hábito iniciado.")
                print("5. Consultar los últimos 5 retos a los que se inscribió un usuario.")
                print("6. Salir del submenú de exploración y análisis de datos.")

                sub_option = input("Selecciona una opción del submenú: ")

                if sub_option == "1":
                    print("Sub-opción 1 seleccionada: Buscar los 5 hábitos más populares del mes pasado por categoría.")
                    category_id = pedir_categoria()
                    mostrar(mongo.top_habits_last_month_by_category(category_id))
                elif sub_option == "2":
                    print("Sub-opción 2 seleccionada: Identificar los 3 hábitos con menor rendimiento o actividad del usuario en el último mes.")
                    user_id = id_usuario(pedir_usuario())
                    mostrar(mongo.lowest_activity_habits(user_id))
                elif sub_option == "3":
                    print("Sub-opción 3 seleccionada: Consultar los 5 retos de una categoría con mayor tasa de cumplimiento.")
                    category_id = pedir_categoria()
                    mostrar(mongo.top_challenges_completion_rate(category_id))
                elif sub_option == "4":
                    print("Sub-opción 4 seleccionada: Buscar retos relacionados con la categoría del último hábito iniciado.")
                    # Agregar aquí la lógica para buscar retos relacionados con la categoría del último hábito iniciado
                elif sub_option == "5":
                    print("Sub-opción 5 seleccionada: Consultar los últimos 5 retos a los que se inscribió un usuario.")
                    username = pedir_usuario()
                    imprimir(cassandra.get_ultimas_inscripciones(username))
                elif sub_option == "6":
                    print("Saliendo del submenú de exploración y análisis de datos...")
                    break

        elif option == "7":
            while True:
                print("\n--- Submenú de Ubicación, Rankings y Logros ---")
                print("1. Consultar el top de los 10 usuarios con mayor racha filtrados por ciudad.")
                print("2. Encontrar usuarios residentes en la misma ciudad de referencia.")
                print("3. Buscar retos de una categoría específica inscritos por usuarios de una ciudad dada.")
                print("4. Ver los logros recientes ganados por un usuario en el último mes.")
                print("5. Consultar el ranking de los top 5 usuarios en cumplir un reto específico (ordenados por tiempo de culminación).")
                print("6. Salir del submenú de ubicación, rankings y logros.")

                sub_option = input("Selecciona una opción del submenú: ")

                if sub_option == "1":
                    print("Sub-opción 1 seleccionada: Consultar el top de los 10 usuarios con mayor racha filtrados por ciudad.")
                    ciudad = pedir_ciudad()
                    mostrar(mongo.top_users_streak_by_city(ciudad))
                elif sub_option == "2":
                    print("Sub-opción 2 seleccionada: Encontrar usuarios residentes en la misma ciudad de referencia.")
                    # Agregar aquí la lógica para encontrar usuarios residentes en la misma ciudad de referencia
                elif sub_option == "3":
                    print("Sub-opción 3 seleccionada: Buscar retos de una categoría específica inscritos por usuarios de una ciudad dada.")
                    # Agregar aquí la lógica para buscar retos de una categoría específica inscritos por usuarios de una ciudad dada
                elif sub_option == "4":
                    print("Sub-opción 4 seleccionada: Ver los logros recientes ganados por un usuario en el último mes.")
                    username = pedir_usuario()
                    imprimir(cassandra.get_logros_ultimo_mes(username))
                elif sub_option == "5":
                    print("Sub-opción 5 seleccionada: Consultar el ranking de los top 5 usuarios en cumplir un reto específico (ordenados por tiempo de culminación).")
                    nombre_reto = pedir_reto()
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
    session = connect_cassandra()
    cassandra = modelCassandra.ResourcesCassandra(session)
    cassandra.create_keyspace(CASSANDRA_KEYSPACE, CASSANDRA_REPLICATION_FACTOR)
    session.set_keyspace(CASSANDRA_KEYSPACE)
    cassandra.create_schema()

    db = connect_mongo()
    mongo = resourcesMongo.ResourcesMongo(db)
    mongo.create_indexes()

    menu(session, db)


if __name__ == "__main__":
    main()