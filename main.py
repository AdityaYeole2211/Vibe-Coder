import speech_recognition as sr
from graph import graph
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from system_prompt import SYSTEM_PROMPT
load_dotenv()

messages = []
messages.append(SystemMessage(content=SYSTEM_PROMPT))

def main():
    r = sr.Recognizer()

    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source)
        r.pause_threshold = 2
        
        while True:
            print("🎙️ Speak Something.....")
            audio = r.listen(source)

            print("Processing audio....")
            stt = r.recognize_google(audio)

            print("You said:\n", stt)
            messages.append(HumanMessage(content=stt))
            
            # print("------##### Messages Before graph invoke-----------\n")
            # for msg in messages:
                # print(f"MSG : \n{msg}\n\n")
            for event in graph.stream({"messages": messages}, stream_mode="values"):
                if "messages" in event:
                    last = event["messages"][-1]
                    messages.append(AIMessage(content=last.content))
                    last.pretty_print()


main()