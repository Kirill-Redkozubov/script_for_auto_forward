import json

import httpx

# вставь сюда свои данные из GreenAPI
URL = "https://7107.api.greenapi.com/waInstance710722687019/getContacts/5b9abf4fba7140ceadd924902e5bbaad7de07eebdea748b6bb?group=true"

response = httpx.get(URL, timeout=30)
print(json.dumps(response.json(), ensure_ascii=False, indent=2))
