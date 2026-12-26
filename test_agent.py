import os
from dotenv import load_dotenv
from langgraph.checkpoint.postgres import PostgresSaver
from database.database import SessionLocal
from agents.travel_agent import build_travel_agent
from agents.travel_graph import build_travel_graph
from langchain.messages import HumanMessage

load_dotenv()

DB_URI = os.getenv("CHECKPOINT_DATABASE_URL")

db = SessionLocal()

try:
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

        app = build_travel_graph(checkpointer)

        config = {
            "configurable": {
                "thread_id": "tripbuddy-001"
            }
        }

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
                config=config
            )

            print("TripBuddy:", result["messages"][-1].content)

finally:
    db.close()
