import asyncio
import json
import sys
import re  # NAYA: Regular Expressions for smart text hunting
from core.plugin_manager import PluginManager
from ai_engine.ollama_client import OllamaClient
from core.audio_manager import AudioManager

async def main():
    print("Initializing FANI JARVIS Core...\n")
    
    plugin_manager = PluginManager()
    plugin_manager.load_all_plugins()
    
    llm = OllamaClient(model_name="qwen2.5:7b") 
    await llm.wake_up()
    
    audio_manager = AudioManager()
    available_tools = plugin_manager.get_tools_for_llm()
    
    # 🔴 PURE JARVIS PROMPT: Sirf English, aur strictly tools use karne ki hidayat
    # System Prompt update
    messages = [
        {
            "role": "system", 
            "content": """You are FANI JARVIS, an advanced AI system. 
            You have access to 'system_control' tools:
            - open_app(app_name): Use this to open software like Chrome, Notepad, VS Code.
            - search_web(query): Use this to search Google.
            - type_text(text): Use this to type messages.
            
            RULES:
            1. If the user asks to open an app or search the web, use the tool IMMEDIATELY.
            2. Reply in English only. Keep it short.
            3. Do not repeat the user's prompt."""
        }
    ]

    print("\n" + "="*30)
    print(" FANI JARVIS SYSTEM ONLINE ")
    print("="*30 + "\n")
    
    await audio_manager.speak("System online. I am ready, sir.")

    while True:
        user_text = audio_manager.listen().lower()
        
        if not user_text:
            continue

        # 🔴 NAYI DEBUG LINE: Taake pata chale Google kya sun raha hai
        print(f"\n[STT Heard]: {user_text}")

       # 🔴 CLEAN WAKE WORDS
        wake_words = ["jarvis"]
        
        if not any(word in user_text for word in wake_words):
            print("[System] Wake word 'Jarvis' not detected. Ignoring.")
            continue
        
        for word in wake_words:
            user_text = user_text.replace(word, "").strip()
            
        if not user_text:
            continue

        print(f"\n[You]: {user_text}")

        # 🔴 CLEAN EXIT WORDS
        exit_words = ["exit", "quit", "shutdown", "goodbye", "stop"]
        if any(word in user_text for word in exit_words):
            goodbye_msg = "Goodbye sir, shutting down systems."
            print(f"\n[Jarvis]: {goodbye_msg}")
            await audio_manager.speak(goodbye_msg)
            break

        messages.append({"role": "user", "content": user_text})
        print("[AI Engine] Processing...")
        
        response_message = await llm.chat(messages=messages, tools=available_tools)
        if not response_message:
            continue

        tool_name = None
        tool_args = {}
        content = response_message.get('content', '').strip()

        # 🔴 THE SMART TOOL HUNTER
        if response_message.get('tool_calls'):
            # Case 1: Ideal API behavior
            tool_call = response_message['tool_calls'][0]
            tool_name = tool_call['function']['name']
            tool_args = tool_call['function']['arguments']
        elif "get_current_time" in content:
            # Case 2: AI hallucinates tool name inside text (Jaise abhi hua tha)
            tool_name = "get_current_time"
            tool_args = {}

        if tool_name:
            print(f"[System] Tool '{tool_name}' triggered by Smart Hunter.")
            tool_result = await plugin_manager.execute_tool(tool_name, **tool_args)
            print(f"[System] Tool Data Gathered: {tool_result}")
            
            messages.append({"role": "assistant", "content": "I am fetching the data now."})
            messages.append({"role": "tool", "name": tool_name, "content": str(tool_result)})
            
            print("[AI Engine] Formulating final response...")
            final_response = await llm.chat(messages=messages, tools=available_tools)
            reply_text = final_response.get('content', '')
        else:
            reply_text = content

        # Clean up any residual JSON from the AI's final response just in case
        reply_text = re.sub(r'\{.*?\}', '', reply_text).strip()

        print(f"\n[Jarvis]: {reply_text}")
        messages.append({"role": "assistant", "content": reply_text})
        
        await audio_manager.speak(reply_text)

if __name__ == "__main__":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n[System] Keyboard Interrupt received. FANI JARVIS offline. Goodbye!")
        sys.exit(0)