#!/usr/bin/env python3
import os

from cassandra.cluster import Cluster

# Cassandra
CASSANDRA_CLUSTER_IPS = os.getenv('CASSANDRA_CLUSTER_IPS', '127.0.0.1')
CASSANDRA_KEYSPACE = os.getenv('CASSANDRA_KEYSPACE', 'habitos')
CASSANDRA_REPLICATION_FACTOR = os.getenv('CASSANDRA_REPLICATION_FACTOR', '1')


def connect_cassandra():
    cluster = Cluster(CASSANDRA_CLUSTER_IPS.split(','))
    session = cluster.connect()
    return session


if __name__ == '__main__':
    connect_cassandra()
    print("Conexión a Cassandra exitosa")