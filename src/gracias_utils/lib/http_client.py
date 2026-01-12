import os
import httpx

uapi_client = httpx.Client(base_url=os.getenv("UAPI_BASE_URL", "https://uapis.cn"))
