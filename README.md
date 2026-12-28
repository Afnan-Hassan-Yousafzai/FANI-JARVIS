# FANI JARVIS

**A Windows voice assistant that routes spoken requests to local model inference and Python tools.**

FANI separates the microphone and speech pipeline from the model client and the plugin registry. One request can end as a spoken reply or a desktop action. The standalone Qt interface is a separate entry point.

## Follow a request

```mermaid
flowchart TD
    A[Microphone] --> B[Google speech recognition]
    B --> C[Async assistant loop]
    C --> D[Ollama · Qwen 2.5 7B]
    D --> E{Tool requested?}
    E -->|Yes| F[Plugin manager]
    F --> G[Tool result]
    G --> C
    E -->|No| H[Spoken reply]
```

| Module | Responsibility |
| --- | --- |
| [main.py](main.py) | Starts the assistant, loads plugins and coordinates the conversation |
| [Ollama client](ai_engine/ollama_client.py) | Warms up the model and sends chat requests |
| [Audio manager](core/audio_manager.py) | Microphone capture, recognition, Edge TTS and Windows speech fallback |
| [Plugin manager](core/plugin_manager.py) | Discovers implementations under `plugins/` and dispatches tools |
| [Desktop UI](fani_jarvis_ui.py) | Runs the visual interface independently |

## Local demonstration

Use a Windows test account, a microphone, Python with pip and a running Ollama service. From the project root in PowerShell run

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
ollama pull qwen2.5:7b
.\.venv\Scripts\python.exe main.py
```

Start with a time query. Compare the spoken answer with the system clock and inspect [the time tool](plugins/system_ops/time_tool.py). Run `python fani_jarvis_ui.py` in the same environment to inspect the visual prototype.

## Trust boundaries

- Model inference runs through Ollama. Recognition and online speech synthesis can send audio or text to external services.
- The plugin loader imports local Python modules. Review their contents before launch. Desktop tools can interact with the active application.
- The requirements include Windows-specific packages. A working microphone, OS permissions and installed model are separate prerequisites.

## Credits and license

[Afnan Hassan](https://github.com/Afnan-Hassan-Yousafzai) · [MIT License](LICENSE)

Include the copyright and permission notice in copies or substantial portions of the software. Third-party assets and dependencies retain their own terms.
