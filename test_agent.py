import os
from dotenv import load_dotenv
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.store.postgres import PostgresStore

from database.database import SessionLocal
from agents.travel_agent import build_travel_agent
from agents.travel_graph import build_travel_graph
from langchain.messages import HumanMessage
from services.classes import TripBuddyContext


load_dotenv()

DB_URI = os.getenv("CHECKPOINT_DATABASE_URL")
if not DB_URI:
    raise RuntimeError("CHECKPOINT_DATABASE_URL is missing")

# agent = build_travel_agent()

# response = agent.invoke({
#     "messages": [
#         {
#             "role": "user",
#             "content": (
#                 "Compare Goa, Manali and Jaipur for 2 people, 4 nights."
#             )
#         }
#     ]
# })
# #for message in response["messages"]:
#     #print("\nMessage type:", type(message).__name__)
# print(response["messages"][-1].content)

with PostgresSaver.from_conn_string(DB_URI) as checkpointer:

    checkpointer.setup()

    with PostgresStore.from_conn_string(DB_URI) as store:

        store.setup()

        app = build_travel_graph(checkpointer,store)

        config = {
            "configurable": {
                "thread_id": "tripbuddy-004",
            }
        }
        context= TripBuddyContext(user_id="456")
    

        while True:
            user_input = input("You: ")

            if user_input.lower() in ["exit", "quit"]:
                break

            result = app.invoke(
                {
                    "messages": [
                        HumanMessage(content=user_input)
                    ]
                },
                config=config,
                context=context
            )

            print("TripBuddy:", result["messages"][-1].content)


