## 2026-01-03
I want to run **granite4:micro** locally with Ollama, and have it build this application for me. [The **ollama** package](https://github.com/ollama/ollama-python) seems to include everything we'll need to get started, including [several example scripts](https://github.com/ollama/ollama-python/tree/main/examples).

```shell
ollama pull granite4:micro
uv init --name fortus
uv venv --python "$(which python3)"
source .venv/bin/activate
uv add ollama
```

wdyt, is that it? I'm not sure what to expect.

```shell
ollama run granite4:micro "Please write a basic Python script that uses the ollama package to implement a chat loop:
- The user will enter a message,
- the script will ask granite4:micro to respond to the message,
- the script will show the user the response or an error,
- and the script will prompt the user for their next message.
- The loop exits when the user says /quit.

Here are some requirements for this script:
- It uses the model granite4:micro
- It maintains chat history
- It truncates history to avoid overflowing the context window
- It logs every user-message:model-response pair as a JSONL blob
- The log file is named like chat-2026-01-03T20:31:44+00:00.log

Just output Python code. I will pipe your response to a file and run it.

Here is an example script to get you started. It shows how to implement chat with history with the ollama package:

$(curl -L https://raw.githubusercontent.com/ollama/ollama-python/refs/heads/main/examples/chat-with-history.py)"
```

I pasted the output into **chat_loop.py** and trimmed off some code fencing. First run got a TypeError in log_message() so I modified the call:

```diff
-    log_message(response)
+    log_message(response.model_dump())
```

The next run created a new log file for each message, and didn't indent the JSON, so I made a couple more changes:

```diff
+# Set the log file name for this session
+LOG_FILE = f'chat-{datetime.datetime.now().isoformat()}.log'
+
def log_message(message):
-    # Create a timestamp for the log file name
-    timestamp = datetime.datetime.now().isoformat()
-
    # Log each user-message:model-response pair as a JSONL blob
-    with open(f'chat-{timestamp}.log', 'a') as logfile:
+    with open(LOG_FILE, 'a') as logfile:
-        json.dump(message, logfile)
+        json.dump(message, logfile, indent=2)
        logfile.write('\n')
```

## 2026-01-04
Did `uv run chat_loop.py` and asked:

> You are a software engineer. I would like to build an application that uses a Granite 4 model to build itself. Please help me write a very high level plan, just the bullet points, for achieving this. Here are a few milestomes I have in mind: \n- Enable state management\n- Write tools for file operations\n- Create an instruction or skill system\n- Create an evaluation system

Saved the response as [PLAN.md](PLAN.md) and then:

```shell
sed -i.bak -e 's/^[0-9]*\. /## /' -e 's/^   - /- [ ] /' PLAN.md
```

We completed **Project Setup** yesterday, so I updated that in PLAN.md and added a note. Moving along to **State Management**..

- Design a state management system to handle data flow within the application.

The [Granite 4.0 Prompt engineering guide](https://github.com/ibm-granite/granite-4.0-language-models/blob/d48d3d52f648f5c292e1cd5c0fdb7fa8fbb9d23d/Granite%204.0%20Prompt%20engineering%20guide%20v2.md) describes system, user, and assistant roles, epxlains how Granite expects to receive documents and tools. And the granite4:micro modelfile seems to follow that guidance:

```shell
mkdir -p models
curl -Lo models/granite4.promptguide.md "https://raw.githubusercontent.com/ibm-granite/granite-4.0-language-models/refs/heads/main/Granite%204.0%20Prompt%20engineering%20guide%20v2.md"
ollama show --modelfile granite4:micro > models/granite4:micro.modelfile.txt
```

> I'm building a chat app and would like your help designing a state management system. The application is simple, just a Python script using the ollama package to talk to a locally hosted Granite 4 model. The model expects to receive documents with a prompt, so I think it could make sense to:\n- Have the script maintain state in a .json file\n- Include the .json file as a document in prompts\n- Add instructions for using the state document, maybe these go in a prompt template?\n\nWhat do you think?

Saved the response as [STATE.md](STATE.md) and checked that off the list.

- Determine how user inputs, actions, and UI updates will be managed.

Right now we're just chatting, so I think holding on to the message history makes sense. Except .. woops .. chat_loop.py appends messages to message_history, and it never uses that variable.

Looking back at [the example script](https://raw.githubusercontent.com/ollama/ollama-python/refs/heads/main/examples/chat-with-history.py) I think chat_loop.py should pass the whole message_history with each chat() completion. I made a couple changes to effect that.
