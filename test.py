from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from typing import TypedDict, Annotated
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
# from langgraph.checkpoint.mongodb import MongoDBSaver

load_dotenv()



class State(TypedDict):
    messages : Annotated[list,add_messages]

llm = init_chat_model(model_provider="openai", model='gpt-4.1-nano')

def chat_node(state: State):
    print("\n#---- Messages BEFORE llm.invoke ----#")
    print(state["messages"])

    # Invoke LLM using current messages
    response = llm.invoke(state["messages"])

    # Simulate LangGraph's automatic append to show final state
    updated_messages_preview = state["messages"] + [response]

    print("\n#---- Messages AFTER invocation (state + llm returned message) ----#")
    print(updated_messages_preview)

    # LangGraph will append this response internally
    return {"messages": [response]}


graph_builder = StateGraph(State)
graph_builder.add_node("chat_node", chat_node)
graph_builder.add_edge(START, "chat_node")
graph_builder.add_edge("chat_node", END)
graph = graph_builder.compile()

def main():
    query = input("-> ")
    system_prompt = """You are helpful AI agent."""
    # FRESH NEW STATE CREATED
    result = graph.invoke(
        {"messages" :  [
            {'role' : 'system', 'content' : system_prompt},
            {"role" : "user", "content" :query}
            ]
        })
    # STATE TERMINATED
    print(result)
    
main()






'''
NORMAL -> STATE RESETS AFTER START->Chat_node->END
def chat_node(state:State):
    
    response = llm.invoke(state['messages'])
    return {'messages' : [response]} #anotated automatically adds in existing messages, appends not rewritee

graph_builder = StateGraph(State)
graph_builder.add_node("chat_node", chat_node)
graph_builder.add_edge(START, "chat_node")
graph_builder.add_edge("chat_node", END)
graph = graph_builder.compile()


def main():
    query = input("-> ")
    FRESH NEW STATE CREATED
    result = graph.invoke({"messages" : [{"role" : "user", "content" :query}]})
    STATE TERMINATED
    print(result)
    
main()
'''