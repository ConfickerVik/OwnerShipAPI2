import httpx
import pandas as pd
import random
import json
import asyncio
import time


class NSPD:
    def __init__(self):
        self.list_user_agents = pd.read_csv("./user-agents.csv", sep=";", header=None)
        self.session = httpx.Client(verify=False, timeout=None, headers={"user-agent": random.choice(self.list_user_agents[0].tolist())})
        self.url_object = "https://nspd.gov.ru/api/geoportal/v2/search/cadastralPrice?query=%s"
        self.url_group_data = "https://nspd.gov.ru/api/geoportal/v1/tab-group-data"
        self.payload_group = {
            "tabClass": "objectsList",
            "categoryId": "36369",
            "geomId": ""
        }
        self.payload_for_territory = {
            "geom":
                {
                    "type": "FeatureCollection",
                    "features":
                        [
                            {
                                "type": "Feature",
                                "geometry":
                                    {
                                        "crs":
                                            {
                                                "properties":
                                                    {
                                                        "name": "EPSG:3857"
                                                    },
                                                "type": "name"
                                            },
                                        "type": "Polygon",
                                        "coordinates":
                                            []
                                    },
                                "properties": {}
                            }
                        ]
                },
            "categories":
                [
                    {"id": 36369},
                    {"id": 36384}
                ]
        }

    async def requests(self, data, method):
        try:
            if method == "GET" and self.payload_group["geomId"] == "":
                response = self.session.get(data)
            elif method == "GET" and self.payload_group["geomId"] != "":
                response = self.session.get(data, params=self.payload_group)
            else:
                response = self.session.post(data, json=self.payload_for_territory)
            time.sleep(0.5)
            json_data = json.loads(response.text)
            return json_data
        except Exception as e:
            print("При выполнении запроса: " + data + "\nпроизошла ошибка: " + str(e))
            return None

    async def get_info(self, cadastral):
        response = await self.requests(self.url_object % cadastral, "GET")

        return response

    async def get_pom(self, object_id):

        self.payload_group["geomId"] = object_id

        response = await self.requests(self.url_group_data, "GET")

        self.payload_group["geomId"] = ""

        return response