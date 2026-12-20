# Milo 🐾

Milo is a desktop AI pet that reacts to conversation through animated SVG eyes. A Python server runs locally and opens the interface in your browser. The project uses Qwen3-0.6B, SQLite and a timed emotion engine.

## Run on Fedora

For an existing Milo environment, activate your virtual environment and run `python milo_chat.py`. If you are setting up a new copy, use Python 3.12 and run the following from the repository root.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -c "from huggingface_hub import snapshot_download; snapshot_download('Qwen/Qwen3-0.6B', allow_patterns=['*.json','*.safetensors','*.txt'])"
python milo_chat.py
```

The initial model download requires internet access. Chat loads the cached model locally on the first message that needs generation. PyTorch uses CUDA when available and otherwise runs on CPU. Stop the server with Ctrl+C.

## Try it

- Tell Milo “My favourite colour is blue.” Restart and ask “Which color do I like most?”
- Click the face for a head pat. Press F outside the chat input for eyes only and Esc to return.
- Run `python milo_eyes.py --demo` for animated sensor simulations without loading Qwen.
- Run `python emotion_engine.py` to test reactions in the terminal.

## How it works

- **milo_chat.py** handles local HTTP requests, chat, memory and expression selection. Direct rules handle common emotions, names, favourite colours and games. Qwen generates other replies and helps classify indirect cues.
- **emotion_engine.py** limits reactions to five seconds and manages inactivity and simulated low battery.
- **milo_eyes.py** provides a standalone browser demo with keyboard controls.

Conversation pairs are saved as plain text in a local SQLite database at `data/milo_memory.db`. The interface restores up to 30 exchanges. The model receives up to six recent exchanges and can use keyword retrieval for older context. Recall and mood selection can make mistakes. Anyone with access to the database can read the chats. Keep it out of Git.

## Tests

```bash
python -m unittest -v test_milo
```

The tests use a temporary database and do not need model weights. Sensors and battery are simulated. The project uses the pretrained model without a custom fine-tuned adapter.
