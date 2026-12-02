import os

import pendulum
from airflow.sdk import dag, task


@dag(
    dag_id="mongo_read_test",
    schedule=None,
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    catchup=False,
    tags=["mongo"],
)
def mongo_read_test():

    @task()
    def list_collections():
        """Connect to MongoDB and list the collections in the database."""
        from pymongo import MongoClient

        uri = os.environ["MONGO_URI"]
        db_name = os.environ["DB_NAME"]

        with MongoClient(uri, serverSelectionTimeoutMS=5000) as client:
            client.admin.command("ping")  # fails fast if MongoDB is unreachable
            names = client[db_name].list_collection_names()

        print(f"Connected to '{db_name}'. Collections: {names}")
        return names

    @task()
    def read_sample(collections: list[str]):
        """Read a few documents from the first collection into a pandas DataFrame."""
        import pandas as pd
        from pymongo import MongoClient

        if not collections:
            print("No collections found.")
            return

        uri = os.environ["MONGO_URI"]
        db_name = os.environ["DB_NAME"]
        name = collections[0]

        with MongoClient(uri, serverSelectionTimeoutMS=5000) as client:
            docs = list(client[db_name][name].find({}, {"_id": 0}).limit(10))

        df = pd.DataFrame(docs)
        print(f"First rows of '{name}' ({len(df)} shown):")
        print(df.to_string())

    read_sample(list_collections())


mongo_read_test()