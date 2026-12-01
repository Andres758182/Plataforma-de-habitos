#!/usr/bin/env python3
import os
import pydgraph

from cassandra.cluster import Cluster
from pymongo import MongoClient

# Cassandra
CASSANDRA_CLUSTER_IPS = os.getenv('CASSANDRA_CLUSTER_IPS', '127.0.0.1')
CASSANDRA_KEYSPACE = os.getenv('CASSANDRA_KEYSPACE', 'habitos')
CASSANDRA_REPLICATION_FACTOR = os.getenv('CASSANDRA_REPLICATION_FACTOR', '1')

# MongoDB
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017')
MONGO_DATABASE = os.getenv('MONGO_DATABASE', 'habitos')

# Dgraph
DGRAPH_URI = os.getenv('DGRAPH_URI', 'localhost:9080')


def connect_cassandra():
    cluster = Cluster(CASSANDRA_CLUSTER_IPS.split(','))
    session = cluster.connect()
    return session


def connect_mongo():
    client = MongoClient(MONGO_URI)
    return client[MONGO_DATABASE]

def close_client_stub(client_stub):
    client_stub.close()

def connect_dgrpah():
    client_stub = pydgraph.DgraphClientStub(DGRAPH_URI)
    client = pydgraph.DgraphClient(client_stub)
    return client_stub,client


def connect():
    session = connect_cassandra()
    clientMongo = connect_mongo()
    client_stub,client = connect_dgrpah()
    return session,clientMongo,client_stub,client