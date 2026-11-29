#!/usr/bin/env python3
import os

from cassandra.cluster import Cluster
from pymongo import MongoClient

# Cassandra
CASSANDRA_CLUSTER_IPS = os.getenv('CASSANDRA_CLUSTER_IPS', '127.0.0.1')
CASSANDRA_KEYSPACE = os.getenv('CASSANDRA_KEYSPACE', 'habitos')
CASSANDRA_REPLICATION_FACTOR = os.getenv('CASSANDRA_REPLICATION_FACTOR', '1')

# MongoDB
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017')
MONGO_DATABASE = os.getenv('MONGO_DATABASE', 'habitos')


def connect_cassandra():
    cluster = Cluster(CASSANDRA_CLUSTER_IPS.split(','))
    session = cluster.connect()
    return session


def connect_mongo():
    client = MongoClient(MONGO_URI)
    return client[MONGO_DATABASE]


if __name__ == '__main__':
    connect_cassandra()
    print("Conexión a Cassandra exitosa")
    connect_mongo().command('ping')
    print("Conexión a MongoDB exitosa")