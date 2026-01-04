import json
from ollama import chat
import datetime

# Set the maximum number of messages to maintain in the history
MAX_MESSAGES = 100

# Initialize an empty list to store message history
messages_history = []

# Set the log file name for this session
LOG_FILE = f'chat-{datetime.datetime.now().isoformat()}.log'

def log_message(message):
    # Log each user-message:model-response pair as a JSONL blob
    with open(LOG_FILE, 'a') as logfile:
        json.dump(message, logfile, indent=2)
        logfile.write('\n')

while True:
    if messages_history and len(messages_history) > MAX_MESSAGES:
        # Truncate history to avoid overflowing the context window
        messages_history = messages_history[-MAX_MESSAGES:]

    user_input = input('Chat with history: ')

    # Check for /quit command
    if user_input.strip().lower() == '/quit':
        print("Exiting...")
        break

    try:
        response = chat(
            'granite4:micro',
            messages=[{'role': 'user', 'content': user_input}]
        )
    except Exception as e:
        # log_message({'error': str(e)})
        print(f"Error: {e}")
        continue

    # Add the assistant's response to the history
    messages_history.append({
        'role': 'assistant',
        'content': response.message.content,
    })

    # Log user input and model response
    log_message({'user_input': user_input})
    log_message(response.model_dump())

    print(response.message.content + '\n')
