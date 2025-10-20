import os
import json
import tkinter as tk
from tkinter import ttk, messagebox
from tkinterdnd2 import DND_FILES, TkinterDnD
import boto3
import cv2
from pathlib import Path
import subprocess

# Config paths
CONFIG_DIR = Path.home() / ".stream247"
CONFIG_PATH = CONFIG_DIR / "config.json"

class Stream247App(TkinterDnD.Tk):
    def __init__(self):
        super().__init__()
        self.title("Stream247 Video Manager")
        self.geometry("800x600")
        self.resizable(False, False)

        self.config_data = self.load_or_setup_config()
        self.files = []
        self.uploaded_files = []
        self.ffmpeg_proc = None
        
        # Store UI elements that need to be enabled/disabled
        self.ui_elements = {}

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(expand=True, fill="both")

        self.create_upload_tab()
        self.create_metadata_tab()
        self.create_stream_tab()
        
        # Update UI state based on config
        self.update_ui_state()

    def load_or_setup_config(self):
        if CONFIG_PATH.exists():
            with open(CONFIG_PATH) as f:
                return json.load(f)
        return self.setup_wizard()

    def setup_wizard(self):
        wizard = tk.Toplevel(self)
        wizard.title("First-Time Setup - Stream247")
        wizard.geometry("700x700")
        wizard.resizable(True, True)
        
        # Create a canvas with scrollbar for the setup wizard
        canvas = tk.Canvas(wizard)
        scrollbar = ttk.Scrollbar(wizard, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        entries = {}

        # Header
        header = tk.Label(scrollable_frame, text="Welcome to Stream247!", font=("Arial", 16, "bold"))
        header.pack(pady=10)

        # Explanation section
        explanation = tk.Text(scrollable_frame, wrap="word", height=6, font=("Arial", 10), bg="#f0f0f0")
        explanation.insert("1.0", 
            "Stream247 requires configuration to connect to your cloud storage and streaming platform.\n\n"
            "WHY IS THIS NEEDED?\n"
            "• Backblaze B2: Stores your processed videos in the cloud for 24/7 streaming\n"
            "• Stream Key: Authorizes broadcasting to your chosen platform (YouTube, Twitch, etc.)\n\n"
            "You can close this window and reopen it anytime from Settings.")
        explanation.config(state="disabled")
        explanation.pack(fill="x", padx=10, pady=10)

        # Step-by-step instructions
        instructions = tk.LabelFrame(scrollable_frame, text="📋 Step-by-Step Setup Guide", font=("Arial", 12, "bold"), padx=10, pady=10)
        instructions.pack(fill="x", padx=10, pady=10)

        step1 = tk.Text(instructions, wrap="word", height=6, font=("Arial", 9), bg="#fffacd")
        step1.insert("1.0", 
            "STEP 1: Get Backblaze B2 Credentials\n"
            "1. Visit: https://www.backblaze.com/b2/sign-up.html\n"
            "2. Create a free account (10 GB free storage)\n"
            "3. Go to 'App Keys' → Create new Application Key\n"
            "4. Create a bucket (e.g., 'stream247-videos')\n"
            "5. Copy your Key ID, Application Key, Bucket Name, and Endpoint URL")
        step1.config(state="disabled")
        step1.pack(fill="x", pady=5)

        step2 = tk.Text(instructions, wrap="word", height=8, font=("Arial", 9), bg="#e0f7fa")
        step2.insert("1.0", 
            "STEP 2: Get Your Stream Key\n"
            "• YouTube: https://studio.youtube.com → Go Live → Stream Key\n"
            "• Twitch: https://dashboard.twitch.tv/settings/stream → Stream Key\n"
            "• Kick: https://kick.com/dashboard/settings/stream → Stream Key\n"
            "• Facebook: https://www.facebook.com/live/producer → Stream Key\n\n"
            "⚠️ NEVER share your stream key with anyone!")
        step2.config(state="disabled")
        step2.pack(fill="x", pady=5)

        # Configuration fields
        config_frame = tk.LabelFrame(scrollable_frame, text="⚙️ Configuration", font=("Arial", 12, "bold"), padx=10, pady=10)
        config_frame.pack(fill="x", padx=10, pady=10)

        def add_field(label, name, default="", show=None):
            frame = tk.Frame(config_frame)
            frame.pack(fill="x", pady=5)
            tk.Label(frame, text=label, anchor="w", font=("Arial", 9, "bold")).pack(anchor="w")
            ent = tk.Entry(frame, show=show)
            ent.insert(0, default)
            ent.pack(fill="x", ipady=3)
            entries[name] = ent

        add_field("Backblaze Key ID:", "b2_key_id")
        add_field("Backblaze Application Key:", "b2_app_key", show="*")
        add_field("Backblaze Bucket Name:", "b2_bucket")
        add_field("B2 Endpoint URL (e.g., https://s3.us-west-002.backblazeb2.com):", "b2_endpoint")

        tk.Label(config_frame, text="\nSelect Streaming Platform:", font=("Arial", 9, "bold")).pack(pady=5, anchor="w")
        platform = tk.StringVar(value="YouTube")
        platforms = {"YouTube": "rtmp://a.rtmp.youtube.com/live2/",
                     "Twitch": "rtmp://live.twitch.tv/app/",
                     "Kick": "rtmp://fa.kick.com/live/",
                     "Facebook": "rtmps://live-api-s.facebook.com:443/rtmp/"}
        for name in platforms.keys():
            tk.Radiobutton(config_frame, text=name, variable=platform, value=name, font=("Arial", 9)).pack(anchor="w", padx=20)

        add_field("\nStream Key:", "stream_key", show="*")

        # Save button
        def save_config():
            config = {k: v.get() for k, v in entries.items()}
            
            # Validate all fields are filled
            if any(not v for v in config.values()):
                messagebox.showwarning("Incomplete Setup", "Please fill in all fields before saving.")
                return
            
            config["platform"] = platform.get()
            config["rtmp_url"] = platforms[platform.get()] + config["stream_key"]
            CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            with open(CONFIG_PATH, "w") as f:
                json.dump(config, f, indent=2)
            self.config_data = config
            self.update_ui_state()  # Enable UI elements
            messagebox.showinfo("Setup Complete", "Configuration saved successfully! You can now use Stream247.")
            wizard.destroy()

        button_frame = tk.Frame(scrollable_frame)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="💾 Save Configuration", command=save_config).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Cancel", command=wizard.destroy).pack(side="left", padx=5)

        # Note at bottom
        note = tk.Label(scrollable_frame, 
                       text="Note: You can reconfigure these settings anytime by deleting:\n" + str(CONFIG_PATH),
                       font=("Arial", 8), fg="gray")
        note.pack(pady=10)
        
        # Make wizard non-modal (don't use wait_window)
        return {}

    def create_upload_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="1. Upload & Resize")
        
        # Warning label for unconfigured state
        warning_label = tk.Label(frame, text="⚠️ Configuration required! Please complete setup to use this feature.",
                                fg="red", font=("Arial", 10, "bold"), bg="#ffebee", pady=10)
        warning_label.pack(fill="x", padx=10, pady=10)
        self.ui_elements['upload_warning'] = warning_label

        listbox = tk.Listbox(frame, height=8)
        listbox.pack(fill="x", padx=10, pady=5)
        listbox.drop_target_register(DND_FILES)
        self.ui_elements['upload_listbox'] = listbox

        def drop(event):
            if not self.is_configured():
                messagebox.showwarning("Setup Required", "Please complete the setup wizard before uploading videos.")
                return
            files = self.tk.splitlist(event.data)
            for f in files:
                if f not in self.files:
                    self.files.append(f)
                    listbox.insert("end", f)
        listbox.dnd_bind("<<Drop>>", drop)

        tk.Label(frame, text="Select output resolution:").pack(pady=5)
        res_mode = tk.StringVar(value="Horizontal (1920x1080)")
        for opt in ["Horizontal (1920x1080)", "Vertical (1080x1920)", "Blurred Background"]:
            tk.Radiobutton(frame, text=opt, variable=res_mode, value=opt).pack(anchor="w", padx=20)

        def process_and_upload():
            if not self.is_configured():
                messagebox.showwarning("Setup Required", "Please complete the setup wizard before uploading videos.")
                return
                
            if not self.files:
                messagebox.showerror("No File", "Please select video(s) first.")
                return

            session = boto3.session.Session(
                aws_access_key_id=self.config_data['b2_key_id'],
                aws_secret_access_key=self.config_data['b2_app_key']
            )
            s3 = session.client('s3', endpoint_url=self.config_data['b2_endpoint'])

            for f in self.files:
                clip = cv2.VideoCapture(f)
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                base, _ = os.path.splitext(f)
                out_path = base + "_resized.mp4"

                width, height = (1920, 1080)
                if res_mode.get().startswith("Vertical"):
                    width, height = (1080, 1920)

                out = cv2.VideoWriter(out_path, fourcc, 30, (width, height))

                while True:
                    ret, frame_ = clip.read()
                    if not ret:
                        break
                    if res_mode.get() == "Blurred Background":
                        bg = cv2.GaussianBlur(cv2.resize(frame_, (width, height)), (25, 25), 0)
                        fg = cv2.resize(frame_, (int(width * 0.5), int(height * 0.5)))
                        x_offset = (width - fg.shape[1]) // 2
                        y_offset = (height - fg.shape[0]) // 2
                        bg[y_offset:y_offset + fg.shape[0], x_offset:x_offset + fg.shape[1]] = fg
                        out.write(bg)
                    else:
                        resized = cv2.resize(frame_, (width, height))
                        out.write(resized)

                clip.release()
                out.release()

                filename = os.path.basename(out_path)
                with open(out_path, 'rb') as data:
                    s3.upload_fileobj(data, self.config_data['b2_bucket'], filename)
                self.uploaded_files.append(filename)

            messagebox.showinfo("Upload Complete", "Resized videos uploaded.")

        upload_btn = ttk.Button(frame, text="Process & Upload", command=process_and_upload)
        upload_btn.pack(pady=10)
        self.ui_elements['upload_button'] = upload_btn

    def create_metadata_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="2. Metadata")
        tk.Label(frame, text="(Placeholder for metadata editing)").pack(pady=20)

    def create_stream_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="3. Stream")
        
        # Warning label for unconfigured state
        warning_label = tk.Label(frame, text="⚠️ Configuration required! Please complete setup to use this feature.",
                                fg="red", font=("Arial", 10, "bold"), bg="#ffebee", pady=10)
        warning_label.pack(fill="x", padx=10, pady=10)
        self.ui_elements['stream_warning'] = warning_label
        
        tk.Label(frame, text="Confirm Stream Destination:").pack(pady=5)
        url_var = tk.StringVar(value=self.config_data.get('rtmp_url', ''))
        entry = tk.Entry(frame, textvariable=url_var, width=60)
        entry.pack(pady=5)
        self.ui_elements['stream_entry'] = entry

        def save_dest():
            if not self.is_configured():
                messagebox.showwarning("Setup Required", "Please complete the setup wizard first.")
                return
            self.config_data['rtmp_url'] = url_var.get()
            with open(CONFIG_PATH, 'w') as f:
                json.dump(self.config_data, f, indent=2)
            start_btn.config(state='normal')
            messagebox.showinfo("Saved", "Stream destination saved.")

        save_btn = ttk.Button(frame, text="Save Destination", command=save_dest)
        save_btn.pack(pady=5)
        self.ui_elements['save_dest_button'] = save_btn

        start_btn = ttk.Button(frame, text="Start Stream", state='disabled', command=self.start_ffmpeg)
        start_btn.pack(pady=5)
        self.ui_elements['start_stream_button'] = start_btn
        
        stop_btn = ttk.Button(frame, text="Stop Stream", command=self.stop_ffmpeg)
        stop_btn.pack(pady=5)
        self.ui_elements['stop_stream_button'] = stop_btn

    def is_configured(self):
        """Check if all required configuration is present"""
        if not self.config_data:
            return False
        required_keys = ['b2_key_id', 'b2_app_key', 'b2_bucket', 'b2_endpoint', 'stream_key', 'rtmp_url']
        return all(self.config_data.get(key) for key in required_keys)
    
    def update_ui_state(self):
        """Enable or disable UI elements based on configuration status"""
        is_configured = self.is_configured()
        
        # Update upload tab
        if 'upload_warning' in self.ui_elements:
            if is_configured:
                self.ui_elements['upload_warning'].pack_forget()
            else:
                self.ui_elements['upload_warning'].pack(fill="x", padx=10, pady=10)
        
        if 'upload_button' in self.ui_elements:
            self.ui_elements['upload_button'].config(state='normal' if is_configured else 'disabled')
        
        if 'upload_listbox' in self.ui_elements:
            self.ui_elements['upload_listbox'].config(state='normal' if is_configured else 'disabled')
        
        # Update stream tab
        if 'stream_warning' in self.ui_elements:
            if is_configured:
                self.ui_elements['stream_warning'].pack_forget()
            else:
                self.ui_elements['stream_warning'].pack(fill="x", padx=10, pady=10)
        
        if 'stream_entry' in self.ui_elements:
            self.ui_elements['stream_entry'].config(state='normal' if is_configured else 'disabled')
        
        if 'save_dest_button' in self.ui_elements:
            self.ui_elements['save_dest_button'].config(state='normal' if is_configured else 'disabled')
        
        if 'stop_stream_button' in self.ui_elements:
            self.ui_elements['stop_stream_button'].config(state='normal' if is_configured else 'disabled')

    def start_ffmpeg(self):
        if not self.uploaded_files:
            messagebox.showerror("No Video", "Upload a video first.")
            return

        url = f"{self.config_data['b2_endpoint'].rstrip('/')}/{self.config_data['b2_bucket']}/{self.uploaded_files[0]}"
        rtmp = self.config_data['rtmp_url']
        cmd = [
            "ffmpeg", "-re", "-stream_loop", "-1", "-i", url,
            "-c:v", "libx264", "-preset", "veryfast", "-maxrate", "1500k", "-bufsize", "3000k",
            "-c:a", "aac", "-b:a", "128k", "-f", "flv", rtmp
        ]
        self.ffmpeg_proc = subprocess.Popen(cmd)
        messagebox.showinfo("Streaming", "FFmpeg stream started.")

    def stop_ffmpeg(self):
        if self.ffmpeg_proc:
            self.ffmpeg_proc.terminate()
            messagebox.showinfo("Streaming", "FFmpeg stream stopped.")

if __name__ == "__main__":
    app = Stream247App()
    app.mainloop()