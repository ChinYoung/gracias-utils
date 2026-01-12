from enum import Enum
import logging
import httpx
from gracias_utils.lib.http_client import uapi_client


class HotType(str, Enum):
    BILIBILI = "bilibili"
    WEIBO = "weibo"
    TIEBA = "tieba"


def fetch_bilibili_hotboard():
    return fetch_hot("bilibili")


def fetch_weibo_hotboard():
    return fetch_hot("weibo")


def fetch_tieba_hotboard():
    return fetch_hot("tieba")


def fetch_hot(type: str):
    params = {
        "type": type,
    }
    r = uapi_client.get("/api/v1/misc/hotboard", params=params)
    res = r.json()
    logging.info("UAPI /hotboard response: %s", res)
    return res
