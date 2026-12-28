from langgraph.store.postgres import PostgresStore
from dotenv import load_dotenv

load_dotenv()

import os
DB_URI = os.getenv("CHECKPOINT_DATABASE_URL")
if not DB_URI:
    raise RuntimeError("CHECKPOINT_DATABASE_URL is missing")

namespace = ("users", "123", "preferences")

with PostgresStore.from_conn_string(DB_URI) as store:
    store.setup()

    # Store and retrieve data
    store.put(namespace, "travel_preferences", {"travel_style": "budget","accommodation_budget": 2000})
    item = store.get(namespace, "travel_preferences")
    print("Item 1:", item.value if item else None)
    store.put(namespace, "travel_preferences", {"travel_style": "luxury","accommodation_budget": 5000})
    item2 = store.get(namespace, "travel_preferences")
    print("Item 2:", item2.value if item2 else None)



