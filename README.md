# Terminal-Based Voice-Driven Coding Assistant

This project implements a terminal-based, voice-controlled AI coding assistant that integrates LangGraph, OpenAI models, context summarization, and real system-level tools. It enables hands-free coding assistance, filesystem interaction, command execution, and project management through natural speech.

### Overview:

The assistant listens to user voice input via a microphone, converts it into text using speech-to-text (STT), and processes it through a LangGraph-powered workflow.
It supports multi-turn conversations, stateful memory, tool execution, and automatic context summarization to avoid token overflows.

This project is designed as a practical alternative to graphical AI coding interfaces such as Cursor, but operates entirely in the terminal, driven by voice.

### Core Features
1. Voice Input via Microphone
Speech is captured using the speech_recognition library.
The assistant continuously listens, transcribes voice to text, and feeds it into the LangGraph state as a new human message.

2. LangGraph-Based Stateful Conversation

The system is entirely built around a LangGraph workflow.
Its responsibilities include:

--Maintaining conversation state

--Triggering summarization when tokens exceed limits

--Routing messages between nodes (summarizer, chatbot, tools)

--Executing tools when the LLM returns tool-calls

--This ensures the assistant has a clean, deterministic conversation pipeline.

3. Context Summarization

To prevent token overflow, the graph uses a summarization node that:

--Preserves the original system prompt

--Keeps the most recent messages

--Summarizes middle messages into a compact system-level summary

This allows the assistant to retain context from long sessions without exceeding model limits.

4. Full Tooling Support

The assistant integrates a set of tools that allow real interaction with the local environment, including:

--File system operations (read, write, create, search)

--Command execution

--Server management

--OS detection

The assistant can therefore build, modify, and manage projects directly from voice commands.

5. Intelligent Message Handling

Human and AI messages are not duplicated.
LangGraph handles adding messages to state internally, which prevents redundancy while preserving conversation integrity.

6. Modular and Extensible Architecture

The project separates:

--Graph logic

--Tools

--LLM bindings

--STT loop

This modularity allows easy extension, such as adding:

--New tools

--New LLM models

--Alternative speech-to-text engines

--Custom logic in graph transitions

Why This Project Is Useful
--Hands-Free Coding -VIBE CODING

--Ideal for situations where typing is limited or when rapid prototyping with voice is more efficient.

-- Reproducible, Stateful Conversation Flow

LangGraph handles all state transitions, making the system:

  1. Predictable
  2. Traceable
  3. Stable during long sessions
  4. Real Environment Interaction

The assistant can:

1. Generate or modify files

2. Run commands or servers

3. Inspect directories

4. Manage project structure

5. This makes it practical for real-world coding tasks.

6. Token-Efficient Long Sessions

7. Automatic summarization ensures that conversations can be extremely long without model resets or memory loss.

### Project Architecture: 

```VBNET
main.py (STT loop)
 └── captures audio → transcribes to text → sends to LangGraph

LangGraph StateGraph:
 ├── summarizer node
 │     checks token limits and compresses old messages
 ├── chatbot node
 │     calls LLM (with tools)
 ├── tool node
 │     executes any tool-calls returned by the LLM
 └── return to chatbot or exit
```

Tools are injected via llm.bind_tools(...) so the LLM can call them directly when needed.

How to Use
1. Install Dependencies
```PYTHON
pip install -r requirements.txt
```

2. Configure Your OpenAI Credentials
```ARDUINO
export OPENAI_API_KEY=your_key_here
```
3. Run the Assistant
```css
python main.py
```

You will see:

```css
Speak Something...
```

Begin talking.
The assistant will:

1.Process your speech

2. Transcribe it

3. Add it to the LangGraph

4. Generate a response

5. Execute any required tools


Stopping the Assistant

Use Ctrl + C.

#### Example Interactions: 

Asking Coding Questions
```arduino 
"Create a new todo project in HTML, CSS and JS" 
```

Managing a Project
```arduino
"Write a file named app.js that starts an express server"
```

Asking Follow-Up Questions
```arduino
"Now update the code to add dark theme toggle"
```

### Sample :

Instruction : 

![Project Structure](images/Inst-1.jpg)

Tool Calling Example : 

![Project Structure](images/tool-call.jpg)

Sample App generated : 

![Project Structure](images/todo-sample.jpg)



### Extending the Project : 

You can easily extend the system by:

1. Adding new tools

2. Creating new nodes in LangGraph

3. Modifying the system prompt

4. Integrating different LLM providers

5. Replacing the STT engine

The architecture is intentionally open-ended.