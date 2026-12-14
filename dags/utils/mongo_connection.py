from urllib.parse import quote_plus
from pymongo import MongoClient
from utils import env_loader_util


# utility wrapper around MongoClient
class MongoConnection:
    username: str
    password: str
    domain: str
    port: int
    auth_source: str
    client: MongoClient | None
    __slots__ = ("username", "password", "domain", "port", "auth_source", "client")

    def __init__(self, username: str, password: str, domain: str, port: int, auth_source: str, client: MongoClient | None = None):
        self.username = username
        self.password = password
        self.domain = domain
        self.port = int(port)
        self.auth_source = auth_source
        self.client = client

    def __enter__(self):
        if self.client is None:
            quoted_username = quote_plus(self.username)
            quoted_password = quote_plus(self.password)
            full_host = f"mongodb://{quoted_username}:{quoted_password}@{self.domain}:{self.port}/?authSource={self.auth_source}"
            # print(full_host)
            self.client = MongoClient(full_host, uuidRepresentation="standard")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.client:
            self.client.close()
        self.client = None
        return False

    def get_collection(self, collection_name: str, database_name: str = env_loader_util.MONGO_DB): # TODO: replace with env util
        if self.client is None:
            raise ConnectionError("Mongo connection is not opened")
        return self.client[database_name][collection_name]