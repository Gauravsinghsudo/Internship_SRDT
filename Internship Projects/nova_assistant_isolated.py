import os
import time
import json
import asyncio
import threading
import math
import webbrowser
import subprocess
import requests
import base64
from datetime import datetime
import numpy as np
import customtkinter as ctk
import sounddevice as sd
from scipy.io.wavfile import write
from groq import Groq
import edge_tts
from playsound3 import playsound

# Hardware, UI, and Automation bridges
import cv2
from PIL import Image
import screen_brightness_control as sbc
import pyautogui
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

# ==========================================
# SYSTEM SETUP & CONFIGURATION
# ==========================================
# Hardcoded directly for runtime evaluation; replace with os.environ.get("VAR_NAME") if deploying securely
API_KEY = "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"
RATE = 16000  
WAKE_WORD = "hello nova"

SILENCE_TIMEOUT = 1.0  
INITIAL_THRESHOLD = 15  
DYNAMIC_THRESHOLD = INITIAL_THRESHOLD
CONVERSATION_TIMEOUT = 8.0  

client = Groq(api_key=API_KEY)

messages = [{
    "role": "system", 
    "content": (
        "You are Nova, a highly advanced multilingual neural interface.You are created by Gaurav Singh. You can understand and reply fluently in "
        "any language the user utilizes (e.g., English, Hindi). Always match the language "
        "the user uses to communicate. Keep answers exceptionally concise, clear, and easy to understand for fluid voice synthesis. "
        "If you invoke system automation tools, briefly inform the user what you are doing in their language. "
        "When generating scripts or programming blocks,You can make any code any type of architechtural interface. wrap them strictly in clean markdown code blocks."
    )
}]

ctk.set_appearance_mode("dark")
THEME_COLORS = {
    "bg_dark": "#0B0F19",       
    "bg_sidebar": "#111827",    
    "card_bg": "#1F2937",       
    "text_main": "#F9FAFB",     
    "text_muted": "#9CA3AF",    
    "state_sleep": "#4B5563",   
    "state_listen": "#EF4444",  
    "state_think": "#F59E0B",   
    "state_speak": "#10B981"    
}

LANGUAGE_VOICE_MAP = {
    "en": "en-US-AriaNeural",
    "hi": "hi-IN-SwaraNeural"
}

# ==========================================
# SYSTEM CORE AUTOMATION TOOLS
# ==========================================
def change_laptop_brightness(level):
    try:
        level = max(0, min(100, int(level)))
        sbc.set_brightness(level)
        return f"Adjusted system screen matrix illumination to {level}%."
    except Exception as e:
        return f"Failed to execute display modification: {str(e)}"

def change_laptop_volume(level):
    try:
        level = max(0, min(100, int(level)))
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        volume.SetMasterVolumeLevelScalar(level / 100.0, None)
        return f"Calibrated system acoustic volume directly to {level}%."
    except Exception as e:
        return f"Failed to alter endpoint volume configuration: {str(e)}"

def toggle_media_playback():
    try:
        pyautogui.press('playpause')
        return "Dispatched hardware media switch interrupt signal."
    except Exception as e:
        return f"Failed to pipe playback keystroke: {str(e)}"

def get_current_time():
    now = datetime.now()
    return f"The current time is {now.strftime('%I:%M %p')} and the date is {now.strftime('%A, %B %d, %Y')}."

def get_weather_conditions(city):
    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=en&format=json"
        geo_res = requests.get(geo_url, timeout=5).json()
        if not geo_res.get("results"):
            return f"Could not map the coordinates or locate the location '{city}'."
        loc = geo_res["results"][0]
        lat, lon, name = loc["latitude"], loc["longitude"], loc["name"]
        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
        weather_res = requests.get(weather_url, timeout=5).json()
        current = weather_res.get("current_weather", {})
        temp = current.get("temperature", "Unknown")
        wind = current.get("windspeed", "Unknown")
        return f"Current weather in {name}: Temperature is {temp}°C with a wind speed of {wind} km/h."
    except Exception as e:
        return f"Failed to gather weather data: {str(e)}"

def open_web_application(app_name):
    target = app_name.lower().strip()
    try:
        if "spotify" in target:
            webbrowser.open("spotify:")
            return "Launching Spotify Protocol Client Intermediary."
        elif "chrome" in target:
            if os.name == 'nt':
                subprocess.Popen(['start', 'chrome'], shell=True)
            else:
                webbrowser.open("https://www.google.com")
            return "Activating Chrome Browser Matrix."
        else:
            if not target.startswith("http"):
                target = f"https://{target}"
            webbrowser.open(target)
            return f"Navigating directly to requested system portal: {target}"
    except Exception as e:
        return f"Failed to boot app module: {str(e)}"

def locate_and_index_files(keyword):
    results = []
    home_dir = os.path.expanduser("~")
    for root, dirs, files in os.walk(home_dir):
        if len(results) > 10: 
            break
        for file in files:
            if keyword.lower() in file.lower():
                results.append(os.path.join(root, file))
    if results:
        return f"Found matching elements:\n" + "\n".join(results[:5])
    return f"No accessible files discovered matching keyword: '{keyword}'."

def open_youtube_video(search_query):
    try:
        url = f"https://www.youtube.com/results?search_query={search_query.replace(' ', '+')}"
        webbrowser.open(url)
        return f"Successfully opened YouTube search for '{search_query}'."
    except Exception as e:
        return f"Failed to open YouTube: {str(e)}"

def open_local_file(file_path):
    cleaned_path = file_path.replace('"', '').strip()
    if not os.path.exists(cleaned_path):
        return f"Error: The file or path at {cleaned_path} does not exist."
    try:
        if os.name == 'nt':
            os.startfile(cleaned_path)
        elif os.name == 'posix':
            subprocess.call(('open', cleaned_path))
        return f"Successfully opened {os.path.basename(cleaned_path)}."
    except Exception as e:
        return f"Failed to open local file: {str(e)}"

TOOLS_DEFINITION = [
    {"type": "function", "function": {"name": "change_laptop_brightness", "description": "Modifies laptop display brightness percentage.", "parameters": {"type": "object", "properties": {"level": {"type": "integer"}}, "required": ["level"]}}},
    {"type": "function", "function": {"name": "change_laptop_volume", "description": "Modifies master system speaker volume.", "parameters": {"type": "object", "properties": {"level": {"type": "integer"}}, "required": ["level"]}}},
    {"type": "function", "function": {"name": "toggle_media_playback", "description": "Plays or pauses music or video on YouTube/Spotify.", "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "get_current_time", "description": "Returns current local system time.", "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "get_weather_conditions", "description": "Retrieves live weather data for a city.", "parameters": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}}},
    {"type": "function", "function": {"name": "open_web_application", "description": "Launches web apps like Spotify, Chrome, or specific URLs.", "parameters": {"type": "object", "properties": {"app_name": {"type": "string"}}, "required": ["app_name"]}}},
    {"type": "function", "function": {"name": "locate_and_index_files", "description": "Scans local system matrices for files by keyword.", "parameters": {"type": "object", "properties": {"keyword": {"type": "string"}}, "required": ["keyword"]}}},
    {"type": "function", "function": {"name": "open_youtube_video", "description": "Searches and plays a video on YouTube.", "parameters": {"type": "object", "properties": {"search_query": {"type": "string"}}, "required": ["search_query"]}}},
    {"type": "function", "function": {"name": "open_local_file", "description": "Opens a local file or folder directory path.", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}}, "required": ["file_path"]}}}
]

# ==========================================
# APPLICATION CLASS
# ==========================================
class VoiceAssistantApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Nova Multilingual Interface")
        self.geometry("980x620")  
        self.resizable(False, False)
        self.configure(fg_color=THEME_COLORS["bg_dark"])

        self.status_text = ctk.StringVar(value="Calibrating Room Noise...")
        self.anim_time = 0.0
        self.is_listening_active = False  
        self.ai_speaking = False
        self.ai_processing = False  
        self.attached_image_b64 = None  
        
        self.last_interaction_time = time.time()

        self.setup_ui()
        self.animate_audio_waves() 

        threading.Thread(target=self.background_audio_loop, daemon=True).start()

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)  
        self.grid_columnconfigure(1, weight=3)  
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(self, fg_color=THEME_COLORS["bg_sidebar"], corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        brand_lbl = ctk.CTkLabel(self.sidebar, text="NOVA.OS v3.4", font=ctk.CTkFont(family="Courier", size=14, weight="bold"), text_color=THEME_COLORS["text_muted"])
        brand_lbl.pack(pady=(20, 10))

        self.anim_canvas = ctk.CTkCanvas(self.sidebar, width=180, height=120, bg=THEME_COLORS["bg_sidebar"], highlightthickness=0)
        self.anim_canvas.pack(pady=20)

        status_header = ctk.CTkLabel(self.sidebar, text="INTERFACE STATE", font=ctk.CTkFont(size=11, weight="bold"), text_color=THEME_COLORS["text_muted"])
        status_header.pack(pady=(10, 0))

        self.status_lbl = ctk.CTkLabel(self.sidebar, textvariable=self.status_text, font=ctk.CTkFont(size=14, weight="bold"), text_color=THEME_COLORS["text_main"])
        self.status_lbl.pack(pady=(2, 20))

        hint_card = ctk.CTkFrame(self.sidebar, fg_color=THEME_COLORS["card_bg"], corner_radius=12)
        hint_card.pack(fill="x", padx=15, pady=10)
        
        hint_lbl = ctk.CTkLabel(hint_card, text="Concurrency Guard Online.\nTimeout is strictly paused\nwhile Nova is fetching code\nor processing answers.", font=ctk.CTkFont(size=11), text_color=THEME_COLORS["text_muted"], justify="center")
        hint_lbl.pack(padx=10, pady=12)

        self.main_feed = ctk.CTkFrame(self, fg_color="transparent")
        self.main_feed.grid(row=0, column=1, sticky="nsew", padx=25, pady=25)
        self.main_feed.grid_columnconfigure(0, weight=1)
        self.main_feed.grid_rowconfigure(1, weight=1)  

        panel_title = ctk.CTkLabel(self.main_feed, text="Neural Stream Log", font=ctk.CTkFont(size=20, weight="bold"), text_color=THEME_COLORS["text_main"])
        panel_title.grid(row=0, column=0, sticky="w", pady=(0, 15))

        self.text_box = ctk.CTkTextbox(self.main_feed, fg_color=THEME_COLORS["bg_sidebar"], text_color=THEME_COLORS["text_main"], font=ctk.CTkFont(family="Inter", size=13), wrap="word", border_width=1, border_color="#27272A", corner_radius=16)
        self.text_box.grid(row=1, column=0, sticky="nsew", pady=(0, 15))
        self.text_box.insert("0.0", "⚙️ ASYNC GUARD: Processing locks synced.\n⚙️ COGNITIVE PIPELINE: Thread safe continuous loops deployed...")
        self.text_box.configure(state="disabled")

        self.input_frame = ctk.CTkFrame(self.main_feed, fg_color="transparent")
        self.input_frame.grid(row=2, column=0, sticky="ew")
        self.input_frame.grid_columnconfigure(2, weight=1)

        self.cam_btn = ctk.CTkButton(self.input_frame, text="📷 Cam", width=65, fg_color="#4B5563", hover_color="#374151", text_color="#FFFFFF", font=ctk.CTkFont(weight="bold"), corner_radius=8, height=40, command=self.capture_camera_image)
        self.cam_btn.grid(row=0, column=0, padx=(0, 5))

        self.file_btn = ctk.CTkButton(self.input_frame, text="📁 File", width=65, fg_color="#4B5563", hover_color="#374151", text_color="#FFFFFF", font=ctk.CTkFont(weight="bold"), corner_radius=8, height=40, command=self.load_device_image)
        self.file_btn.grid(row=0, column=1, padx=(0, 10))

        self.cmd_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Ask any query or issue commands...", fg_color=THEME_COLORS["bg_sidebar"], text_color=THEME_COLORS["text_main"], border_color="#27272A", corner_radius=8, height=40)
        self.cmd_entry.grid(row=0, column=2, sticky="ew", padx=(0, 10))
        self.cmd_entry.bind("<Return>", lambda event: self.process_manual_input())

        self.send_btn = ctk.CTkButton(self.input_frame, text="Send Command", fg_color="#3B82F6", hover_color="#2563EB", text_color="#FFFFFF", font=ctk.CTkFont(weight="bold"), corner_radius=8, height=40, command=self.process_manual_input)
        self.send_btn.grid(row=0, column=3, sticky="e")

    def update_status(self, status, color):
        self.after(0, lambda: self._unsafe_update_status(status, color))

    def _unsafe_update_status(self, status, color):
        self.status_text.set(status)

    def append_text(self, sender, text):
        self.after(0, lambda: self._unsafe_append_text(sender, text))

    def _unsafe_append_text(self, sender, text):
        self.text_box.configure(state="normal")
        if sender == "You":
            decorator = "\n\n👤 USER >> "
        elif sender == "AI":
            decorator = "\n\n🤖 NOVA >> "
        elif "Error" in sender:
            decorator = "\n\n🚨 SYSTEM ERROR >> "
        else:
            decorator = "\n\n⚙️ SYSTEM >> "
        self.text_box.insert("end", f"{decorator}{text}")
        self.text_box.see("end")
        self.text_box.configure(state="disabled")

    def animate_audio_waves(self):
        self.anim_canvas.delete("all")
        status = self.status_text.get()
        self.anim_time += 0.15

        if "Listening" in status:
            color = THEME_COLORS["state_listen"]
            bar_count = 7
            amplitude = 35.0
            speed_modifier = 2.0
        elif "Speaking" in status:
            color = THEME_COLORS["state_speak"]
            bar_count = 7
            amplitude = 25.0
            speed_modifier = 1.5
        elif "Thinking" in status:
            color = THEME_COLORS["state_think"]
            bar_count = 7
            amplitude = 8.0
            speed_modifier = 3.0
        else: 
            color = THEME_COLORS["state_sleep"]
            bar_count = 5
            amplitude = 3.0
            speed_modifier = 0.5

        cx = 90
        cy = 60
        spacing = 14

        for i in range(bar_count):
            offset = (i - (bar_count - 1) / 2) * spacing
            x = cx + offset
            phase = self.anim_time * speed_modifier + i * 0.8
            dynamic_height = 4 + abs(math.sin(phase)) * amplitude
            y0 = cy - dynamic_height / 2
            y1 = cy + dynamic_height / 2
            self.anim_canvas.create_line(x, y0, x, y1, fill=color, width=5, capstyle="round")

        self.after(30, self.animate_audio_waves)

    def capture_camera_image(self):
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            self.append_text("System", "Could not initialize webcam matrix link.")
            return
        ret, frame = cap.read()
        cap.release()
        if ret:
            _, buffer = cv2.imencode('.jpg', frame)
            self.attached_image_b64 = base64.b64encode(buffer).decode('utf-8')
            self.append_text("System", "Webcam snapshot captured successfully! Ready for query.")
            self.cmd_entry.focus()
            self.last_interaction_time = time.time()
        else:
            self.append_text("System", "Failed to retrieve stream buffer array.")

    def load_device_image(self):
        from tkinter import filedialog
        file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.jpg *.jpeg *.png *.bmp *.webp")])
        if file_path:
            with open(file_path, "rb") as image_file:
                self.attached_image_b64 = base64.b64encode(image_file.read()).decode('utf-8')
            self.append_text("System", f"Loaded matrix asset: {os.path.basename(file_path)}. Ready for processing.")
            self.cmd_entry.focus()
            self.last_interaction_time = time.time()

    def process_manual_input(self):
        query = self.cmd_entry.get().strip()
        if not query and not self.attached_image_b64:
            return
        self.cmd_entry.delete(0, "end")
        
        self.is_listening_active = True
        self.last_interaction_time = time.time()
        
        if query:
            self.append_text("You", query)
        else:
            self.append_text("You", "[Image Analysis Input]")
            query = "Analyze this image context thoroughly."
        threading.Thread(target=self.execute_llm_cycle, args=(query,), daemon=True).start()

    def close_interface_completely(self):
        self.after(500, self.destroy)

    def execute_llm_cycle(self, user_text):
        self.ai_processing = True  
        try:
            if any(word in user_text.lower() for word in ["goodbye", "exit", "quit", "go to sleep"]):
                self.update_status("Speaking Engine", THEME_COLORS["state_speak"])
                self.append_text("AI", "Shutting down system interface core. Goodbye!")
                self.speak_audio("Goodbye!")
                self.is_listening_active = False
                self.ai_processing = False
                self.after(2000, self.close_interface_completely)
                return

            self.update_status("Thinking Matrix", THEME_COLORS["state_think"])

            if self.attached_image_b64:
                model_target = "llama-3.2-11b-vision-preview"
                messages.append({
                    "role": "user",
                    "content": [
                        {"type": "text", "text": user_text},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{self.attached_image_b64}"}}
                    ]
                })
                self.attached_image_b64 = None 
            else:
                model_target = "llama-3.3-70b-versatile"
                messages.append({"role": "user", "content": user_text})
            
            res = client.chat.completions.create(
                model=model_target, 
                messages=messages,
                tools=TOOLS_DEFINITION,
                tool_choice="auto"
            )

            response_message = res.choices[0].message
            tool_calls = response_message.tool_calls

            if tool_calls:
                messages.append(response_message)
                for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)
                    if function_name == "change_laptop_brightness":
                        tool_output = change_laptop_brightness(level=function_args.get("level"))
                    elif function_name == "change_laptop_volume":
                        tool_output = change_laptop_volume(level=function_args.get("level"))
                    elif function_name == "toggle_media_playback":
                        tool_output = toggle_media_playback()
                    elif function_name == "open_youtube_video":
                        tool_output = open_youtube_video(search_query=function_args.get("search_query"))
                    elif function_name == "open_local_file":
                        tool_output = open_local_file(file_path=function_args.get("file_path"))
                    elif function_name == "get_current_time":
                        tool_output = get_current_time()
                    elif function_name == "get_weather_conditions":
                        tool_output = get_weather_conditions(city=function_args.get("city"))
                    elif function_name == "open_web_application":
                        tool_output = open_web_application(app_name=function_args.get("app_name"))
                    elif function_name == "locate_and_index_files":
                        tool_output = locate_and_index_files(keyword=function_args.get("keyword"))
                    else:
                        tool_output = "Error: Tool unavailable."

                    messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "content": tool_output
                    })
                
                final_res = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=messages
                )
                ai_ans = final_res.choices[0].message.content
                messages.append({"role": "assistant", "content": ai_ans})
            else:
                ai_ans = response_message.content
                messages.append({"role": "assistant", "content": ai_ans})

            self.append_text("AI", ai_ans)
            self.update_status("Speaking Engine", THEME_COLORS["state_speak"])
            self.speak_audio(ai_ans)

        except Exception as ex:
            self.append_text("System Error", f"Execution broken: {str(ex)}")
        finally:
            self.last_interaction_time = time.time()
            self.ai_processing = False

    def calibrate_ambient_noise(self, device_index):
        global DYNAMIC_THRESHOLD
        chunk_size = 1024
        samples = []
        try:
            with sd.InputStream(device=device_index, samplerate=RATE, channels=1, dtype='int16', blocksize=chunk_size) as stream:
                for _ in range(int((1.0 * RATE) / chunk_size)):
                    data, _ = stream.read(chunk_size)
                    volume = np.sqrt(np.mean(data**2))
                    samples.append(volume)
            avg_noise = np.mean(samples) if samples else INITIAL_THRESHOLD
            DYNAMIC_THRESHOLD = max(INITIAL_THRESHOLD, int(avg_noise * 2.5))
            print(f"AGC Target Set: Ambient Noise={avg_noise:.2f} -> Working Threshold={DYNAMIC_THRESHOLD}")
        except Exception as e:
            DYNAMIC_THRESHOLD = INITIAL_THRESHOLD
            print(f"AGC Calibration skipped: {e}")

    def listen_until_silence(self, device_index):
        if self.ai_speaking or self.ai_processing:
            sd.sleep(300)
            return

        audio_buffer = []
        silence_samples = 0
        has_spoken = False
        chunk_size = 1024
        max_silence_chunks = int((SILENCE_TIMEOUT * RATE) / chunk_size)
        out_filename = "live_temp.wav"

        if os.path.exists(out_filename):
            try: os.remove(out_filename)
            except: pass

        try:
            with sd.InputStream(device=device_index, samplerate=RATE, channels=1, dtype='int16', blocksize=chunk_size) as stream:
                for _ in range(int((12.0 * RATE) / chunk_size)):
                    if self.ai_speaking or self.ai_processing:
                        return

                    data, overflow = stream.read(chunk_size)
                    volume = np.sqrt(np.mean(data**2))

                    if volume > DYNAMIC_THRESHOLD:
                        has_spoken = True
                        silence_samples = 0
                        audio_buffer.append(data.copy())
                    else:
                        if has_spoken:
                            audio_buffer.append(data.copy())
                            silence_samples += 1
                    if has_spoken and silence_samples > max_silence_chunks:
                        break
        except Exception as stream_err:
            print(f"Microphone Exception: {stream_err}")
            return

        if has_spoken and audio_buffer and not self.ai_speaking and not self.ai_processing:
            audio_data = np.concatenate(audio_buffer, axis=0)
            write(out_filename, RATE, audio_data)
        else:
            if os.path.exists(out_filename):
                try: os.remove(out_filename)
                except: pass

    def background_audio_loop(self):
        try:
            default_device = sd.query_devices(kind='input')
            device_idx = default_device['index']
        except Exception as e:
            print(f"Input Target error: {e}")
            device_idx = None

        self.calibrate_ambient_noise(device_idx)
        self.append_text("System", f"Channels Online. Dynamic Concurrency Locks Engaged.")

        while True:
            try:
                if self.ai_speaking or self.ai_processing:
                    sd.sleep(300)
                    continue

                if self.is_listening_active and not self.ai_processing:
                    elapsed = time.time() - self.last_interaction_time
                    if elapsed > CONVERSATION_TIMEOUT:
                        self.is_listening_active = False
                        self.append_text("System", "Session timed out due to inactivity. Engine going to sleep.")

                if not self.is_listening_active:
                    self.update_status("Sleeping Core", THEME_COLORS["state_sleep"])
                else:
                    self.update_status("Listening Voice", THEME_COLORS["state_listen"])

                self.listen_until_silence(device_idx)
                if not os.path.exists("live_temp.wav") or os.path.getsize("live_temp.wav") < 1000:
                    continue
                if self.ai_speaking or self.ai_processing:
                    continue

                text_heard = ""
                try:
                    with open("live_temp.wav", "rb") as audio_file:
                        transcription = client.audio.transcriptions.create(
                            model="whisper-large-v3-turbo", 
                            file=audio_file
                        )
                        text_heard = transcription.text.strip()
                except Exception as e:
                    print(f"Transcription failure: {e}")
                    continue
                finally:
                    if os.path.exists("live_temp.wav"):
                        try: os.remove("live_temp.wav")
                        except: pass

                if not text_heard or len(text_heard) < 2:
                    continue

                if not self.is_listening_active:
                    clean_check = text_heard.lower().replace(".", "").replace(",", "").strip()
                    if WAKE_WORD in clean_check:
                        self.is_listening_active = True
                        self.last_interaction_time = time.time()
                        self.append_text("System", "System Awakened. Sessions status open...")
                        
                        trailing_phrase = clean_check.split(WAKE_WORD)[-1].strip()
                        if trailing_phrase:
                            self.append_text("You", trailing_phrase)
                            threading.Thread(target=self.execute_llm_cycle, args=(trailing_phrase,), daemon=True).start()
                    continue 

                if self.is_listening_active and text_heard:
                    self.append_text("You", text_heard)
                    threading.Thread(target=self.execute_llm_cycle, args=(text_heard,), daemon=True).start()

            except Exception as loop_ex:
                print(f"Loop error handled: {loop_ex}")
                sd.sleep(500)

    def speak_audio(self, text):
        self.ai_speaking = True
        
        clean_text = text.replace("*", "").replace("#", "").strip()
        unique_id = f"{threading.get_ident()}_{int(time.time())}"
        filename = f"voice_{unique_id}.mp3"
        
        voice_profile = LANGUAGE_VOICE_MAP["en"]
        try:
            if any(ord(char) > 2300 and ord(char) < 2430 for char in clean_text):
                voice_profile = LANGUAGE_VOICE_MAP["hi"]
        except:
            pass

        async def gen():
            await edge_tts.Communicate(clean_text, voice_profile).save(filename)
        
        try:
            asyncio.run(gen())
        except Exception as tts_err:
            print(f"TTS crashed: {tts_err}")
            self.ai_speaking = False
            return

        try:
            def play():
                try: 
                    playsound(filename)
                except Exception as play_err:
                    print(f"Playback error: {play_err}")
                finally:
                    if os.path.exists(filename):
                        try: os.remove(filename)
                        except: pass

            t = threading.Thread(target=play)
            t.start()
            
            start_wait = time.time()
            while t.is_alive():
                sd.sleep(100)
                if time.time() - start_wait > 30.0: 
                    print("Acoustic output guard threshold hit.")
                    break
        except Exception as play_thread_err:
            print(f"Thread monitoring error: {play_thread_err}")
        finally:
            self.ai_speaking = False

if __name__ == "__main__":
    app = VoiceAssistantApp()
    app.mainloop()  