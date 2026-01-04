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
