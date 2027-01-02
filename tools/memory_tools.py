from datetime import datetime,timezone
from langchain.tools import tool, ToolRuntime
from services.classes import TripBuddyContext
from typing import Literal

@tool
async def save_travel_preferences(
    preferred_category: Literal["beach", "hill", "heritage"],
    runtime: ToolRuntime[TripBuddyContext]
):
    """Save the user's preferred destination category."""

    store = runtime.store
    user_id = runtime.context.user_id
    namespace = ("users", user_id, "preferences")
    item = await store.aget(namespace, "travel_preferences")
    print("Retrieved memory:", item.value if item else None)
    
    # Merge with existing preferences
    preferences = item.value.copy() if item else {}
    preferences.update({
        "preferred_category": preferred_category,
        "last_updated": datetime.now(timezone.utc).isoformat(),
    })
    

    await store.aput(namespace, "travel_preferences", preferences)

    print(f"Saved travel preferences for user {user_id}: {preferences}")
    return {"status": "success", "preferences": preferences}
