from typing_extensions import TypedDict
from typing import Annotated
from langgraph.graph.message import add_messages
from langchain.chat_models import init_chat_model
from langchain.messages import SystemMessage, HumanMessage
from system_prompt import SYSTEM_PROMPT
from langgraph.prebuilt import  ToolNode, tools_condition
from langgraph.graph import StateGraph, START,END
from langchain_core.tools import tool
from openai import OpenAI
from dotenv import load_dotenv
import os
import platform
import subprocess
from pathlib import Path

load_dotenv()


# Global variables for process management
running_processes = []
context_summary = ""


class State(TypedDict):
    messages : Annotated[list, add_messages]


## llm for summarization
summary_llm = init_chat_model(model_provider='openai', model='gpt-4.1-nano')

#-------------tools-----------------------------####
@tool
def detect_terminal_os():
    """This function takes no input and detects whether the program is running on Windows, Linux, macOS, or WSL, and returns the appropriate OS name."""
    system = platform.system().lower()

    if system == "linux":
        try:
            with open("/proc/version", "r") as f:
                version_info = f.read().lower()
                if "microsoft" in version_info or "wsl" in version_info:
                    return "wsl"
        except Exception:
            pass
        return "linux"

    if system == "windows":
        return "windows"

    if system == "darwin":
        return "macos"

    return system  # fallback

@tool
def run_command(cmd,timeout = 60):
    """This function takes a command string as input along with an optional timeout (default 60 seconds), executes the command safely, handles cd manually, blocks server/startup commands, and returns the command output or an error message."""
    #run command with timeout so that program doesn not hang forever if command gets stuck
    try: 
        if cmd.strip().startswith('cd '):
            #cd changes working directory , subrpocess -> wont stay, change directory only in that subprocess-> handle manually
            path = cmd.strip()[3:].strip() #extract path
            try:
                os.chdir(path)
                return f"Changed directory to :{os.getcwd()}"
            except Exception as e:
                return f"Failed to change directory : {e}"
        
        #detect server commands, because takes long , will get timedout
        server_commands = ['npm start', 'npm run dev', 'yarn start', 'yarn dev', 'flask run', 'python -m flask run', 'python app.py', 'node server.js', 'nodemon', 'serve', 'http-server']
        
        if any(server_cmd in cmd.lower() for server_cmd in server_commands):
            return f"This is server commands. Use 'run_server' tool instead of 'run_command' for : {cmd}"

        #  run the command bro
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True, #returns strings instead of bytes
            timeout= timeout,
            cwd = os.getcwd()
        )
        
        return result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return f"command timedout after {timeout} seconds : {cmd}"
    except Exception as e:
        return f"command failed : {e}"
    

@tool
def create_folder(path):
    """This function takes a folder path as input and creates the directory (including missing parent folders) and returns a success or failure message."""
    #create folder in input path
    try:
        Path(path).mkdir(parents=True, exist_ok=True)
        return f"Folder created: {os.path.abspath(path)}"
    except Exception as e:
        return f"Error creating folder : {e}"

@tool
def write_file(data):
    """This function takes a dictionary containing a path and content, validates input, creates parent folders if missing, backs up existing files, writes content into the file, and returns a status message."""
    try:
        if isinstance(data, dict):
            path = data.get("path")
            content = data.get("content")
            if not path  or content is None:
                return f"Invalid input : 'path' and 'content' are required"
            
            #create directory if it does not exist
            os.makedirs(os.path.dirname(path), exist_ok=True)

            #backup exisiting file if it exists
            if os.path.exists(path):
                i = 1
                backup_path = f"{path}.backup.{i}"
                while os.path.exists(backup_path):
                    i += 1
                    backup_path = f"{path}.backup.{i}"
                os.rename(path, backup_path)
            
            #write
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return f"File written : {os.path.abspath(path)}"
        else:
            return "Input must  be a dictionary with 'path' and 'content'."
    except Exception as e:
        return f"Error writing to file : {e}"

@tool   
def read_file(path):
    """This function takes a file path as input, reads its contents, and returns the text along with an error message if reading fails."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        return f"File content : ({path}) : \n{content}"
    except  Exception as e:
        return f"Error reading file : {e}"

@tool
def list_files(path = "."):
    """This function takes a directory path (defaulting to current directory), scans its contents, identifies folders and file sizes, and returns a formatted listing or error message."""
    try:
        items = []
        for item in os.listdir(path):
            item_path = os.path.join(path, item)
            if os.path.isdir(item_path):
                items.append(f"📁 {item}/")
            else:
                #if  file get size 
                size = os.path.getsize(item_path)
                item.append(f"📄 {item} ({size} bytes)")
        return f"Contents of {os.path.abspath(path)}: \n" + "\n".join(items)
    except Exception as e:
        return f"Error listing files : {e}"

@tool
def run_server(cmd:str):
    """This function takes a server command string, starts it as a background process, tracks it for later control, and returns its process ID info or error."""
    try:
        process = subprocess.Popen(
            cmd,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        running_processes.append(process)
        return f"Server started : (PID : {process.pid}) : {cmd}"
    except Exception as e:
        return "Error starting server : {e}"

@tool
def stop_servers():
    """This function takes no input, iterates over tracked server processes, terminates or kills them, clears the list, and returns how many were stopped."""
    stopped = 0
    for process in running_processes:
        try:
            process.terminate()
            process.wait(timeout = 5)
            stopped += 1
        except : 
            try:
                process.kill()
                stopped += 1
            except:
                pass
    running_processes.clear()
    return f"Stopped {stopped} running processes"

@tool
def get_current_directory():
    """This function takes no input and returns the current working directory path."""
    return f"Current working directory : {os.getcwd()}"

@tool
def find_files(pattern, path = "."):
    """This function takes a filename pattern and an optional search path, locates matching files recursively, and returns the matches or a “not found” message."""
    try:
        import glob
        matches = glob.glob(os.path.join(path,pattern), recursive=True) #If path="src" and pattern="*.py" →"src/*.py"
        if matches:
            return f"Found files matching {pattern} \n" + "\n".join(matches)
        else:
            return f"No files found matching '{pattern}'"
    except Exception as e:
        return f"Error finding files : {e}"

@tool
def check_port(port):
    """This function takes a port number, checks locally whether it is free or in use, and returns the status."""
    try:
        import socket
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            result = s.connect_ex(('localhost', int(port)))
            if result == 0:
                #connection success-> something is running on port -> port is not free
                return f"Port {port} is in use."
            else:
                return f"Port {port} is free and available"
    
    except Exception as e:
        return f"Error checking port : {e}"


available_tools = [check_port,find_files,get_current_directory,stop_servers,run_server,list_files,read_file,
                   write_file,create_folder,run_command,detect_terminal_os]

llm = init_chat_model(model_provider='openai', model='gpt-4.1')
llm_with_tools = llm.bind_tools(tools=available_tools)

def chatbot(state:State):
    # print(f"\nSTATE IN CHATBOT NODE : \n{state}\n\n")
    messages = state['messages']
    # print(f"\nMessages IN CHATBOT NODE : \n{messages}\n\n")
 
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

def summarize_context_node(state:State):

    messages = state.get("messages", [])
    total_tokens = sum(len(msg.content) for msg in messages)
    if total_tokens < 2600:
        return {"messages": messages} 
    
    print(f"Token limit execeeded: Current tokens -> {total_tokens}\n♻️Running summarization......")
    print(f"\nMessages before summarization: \nMSG: {messages}\n")
    try:
        system_prompt = state['messages'][0] #keep system prompt
        recent_messages = state['messages'][-10:] #keep last 10 messages

        #summarize middle messages
        middle_messages = state['messages'][1:-10] if len(state['messages']) > 12 else []
        if middle_messages:
            SUMMARY_PROMPT = """Summarize the following conversation between user and coding assistant.
             Focus on : 1)Key user details 2) what project was built, 2)Key Features implemented, 3)Current state of the project, 4) Any user preferences if user has  explicitly mentioned.
             Keep it concise and informative."""
            
            summary_content = "\n".join(msg.content for msg in middle_messages)
            input_message = [
                SystemMessage(content=SUMMARY_PROMPT),
                HumanMessage(content=summary_content)
            ]
            summary_response = summary_llm.invoke(input_message)
            summary_text = summary_response.content
            summary_msg = SystemMessage(content=f"Context Summary : {summary_text}")

            new_messages = [system_prompt,summary_msg] + recent_messages
            print(f"\nMessages after summarization: \nMSG: {new_messages}\n")

            return {"messages" : new_messages}
        
        return {"messages": messages}  #if no middle messages, do nothing

    except Exception as e:
        print(f"Error summarizing context : {e}")
        return {"messages": messages} 
    

tool_node = ToolNode(tools=available_tools)

graph_builder = StateGraph(State)

graph_builder.add_node("summarizer", summarize_context_node)
graph_builder.add_node("chatbot", chatbot)
graph_builder.add_node("tools", tool_node)


graph_builder.add_edge(START, "summarizer")
graph_builder.add_edge("summarizer", "chatbot")
graph_builder.add_conditional_edges("chatbot", tools_condition)
graph_builder.add_edge("tools", "chatbot")
graph_builder.add_edge("chatbot", END)

graph = graph_builder.compile()

    
