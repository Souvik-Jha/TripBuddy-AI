
from database.database import SessionLocal
from agents.travel_agent import build_travel_agent


db = SessionLocal()

try:
    agent = build_travel_agent()

    response = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": (
                    "Compare Goa, Manali and Jaipur for 2 people, 4 nights."
                )
            }
        ]
    })
    #for message in response["messages"]:
        #print("\nMessage type:", type(message).__name__)
    print(response["messages"][-1].content)

finally:
    db.close()
