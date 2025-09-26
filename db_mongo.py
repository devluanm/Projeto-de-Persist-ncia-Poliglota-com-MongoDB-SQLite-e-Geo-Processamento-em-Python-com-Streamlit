from pymongo import MongoClient
from typing import List, Dict, Any

class MongoDB:
    def __init__(self, uri="mongodb://localhost:27017/", dbname="geo_project"):
        self.client = MongoClient(uri)
        self.db = self.client[dbname]
        self.collection = self.db["points"]

    def insert_point(self, doc:Dict[str,Any]):
        # expects a dict with nome_local, cidade, coordenadas, descricao
        return self.collection.insert_one(doc).inserted_id

    def list_points(self, limit=100) -> List[Dict]:
        return list(self.collection.find().limit(limit))

    def find_points_by_city(self, city_name:str):
        return list(self.collection.find({"cidade": city_name}))
