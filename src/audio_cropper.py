import sys
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
from pydub import AudioSegment

# FFmpeg configuration for PyInstaller bundle
def setup_ffmpeg():
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        base_dir = sys._MEIPASS
    else:
        # Running as script
        base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Look for ffmpeg in the same directory as the executable/script
    ffmpeg_path = os.path.join(base_dir, 'ffmpeg.exe')
    
    if os.path.exists(ffmpeg_path):
        AudioSegment.converter = ffmpeg_path
        AudioSegment.ffmpeg = ffmpeg_path
        print(f"Using FFmpeg from: {ffmpeg_path}")
    else:
        # Fall back to system PATH if ffmpeg not found locally
        print("FFmpeg not found in local directory, using system PATH")

# Call the setup function
setup_ffmpeg()

class AudioCropperApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Audio File Cropper")
        self.root.geometry("600x350")
        
        # Create GUI elements
        self.create_widgets()
        
    def create_widgets(self):
        # Main container with padding
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights for resizing
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # File Selection
        ttk.Label(main_frame, text="Audio File:").grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.file_path = ttk.Entry(main_frame, width=50)
        self.file_path.grid(row=0, column=1, padx=5, pady=5, sticky='ew')
        ttk.Button(main_frame, text="Browse", command=self.browse_file).grid(row=0, column=2, padx=5, pady=5)
        
        # Start Time
        ttk.Label(main_frame, text="Start Time (seconds):").grid(row=1, column=0, padx=5, pady=5, sticky='w')
        self.start_time = ttk.Spinbox(main_frame, from_=0, to=10000, increment=0.1, width=10)
        self.start_time.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # End Time
        ttk.Label(main_frame, text="End Time (seconds):").grid(row=2, column=0, padx=5, pady=5, sticky='w')
        self.end_time = ttk.Spinbox(main_frame, from_=0, to=10000, increment=0.1, width=10)
        self.end_time.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=3, column=0, columnspan=3, padx=5, pady=10, sticky='ew')
        
        # Crop Button
        ttk.Button(main_frame, text="Crop Audio", command=self.crop_audio).grid(row=4, column=1, padx=5, pady=10)
        
        # Status Label
        self.status = ttk.Label(main_frame, text="Ready", foreground="green")
        self.status.grid(row=5, column=0, columnspan=3, padx=5, pady=5)
        
    def browse_file(self):
        filetypes = (
            ('Audio files', '*.mp3 *.wav *.ogg *.flac'),
            ('All files', '*.*')
        )
        
        filename = filedialog.askopenfilename(title="Open Audio File", filetypes=filetypes)
        if filename:
            self.file_path.delete(0, tk.END)
            self.file_path.insert(0, filename)
            
            # Auto-set end time to full duration
            try:
                audio = AudioSegment.from_file(filename)
                duration = len(audio) / 1000  # Convert to seconds
                self.end_time.delete(0, tk.END)
                self.end_time.insert(0, str(round(duration, 2)))
            except Exception as e:
                print(f"Could not get audio duration: {e}")
    
    def set_ui_state(self, disabled=True):
        """Enable or disable UI elements during processing"""
        state = tk.DISABLED if disabled else tk.NORMAL
        
        # Disable/enable all interactive elements
        widgets_to_disable = [
            self.file_path, self.start_time, self.end_time
        ]
        
        for widget in widgets_to_disable:
            widget.config(state=state)
        
        # Get all buttons in the application
        for widget in self.root.winfo_children():
            for child in widget.winfo_children():
                if isinstance(child, ttk.Button):
                    child.config(state=state)
        
        # Stop progress bar if enabling UI
        if not disabled:
            self.progress.stop()
    
    def validate_inputs(self):
        """Validate all inputs before processing"""
        input_path = self.file_path.get()
        start = self.start_time.get()
        end = self.end_time.get()
        
        if not input_path or not os.path.exists(input_path):
            raise ValueError("Please select a valid audio file!")
            
        try:
            start_sec = float(start)
            end_sec = float(end)
            
            if start_sec < 0 or end_sec < 0:
                raise ValueError("Time values cannot be negative!")
                
            if start_sec >= end_sec:
                raise ValueError("End time must be greater than start time!")
                
            return input_path, start_sec, end_sec
                
        except ValueError:
            raise ValueError("Invalid time values! Please enter numbers.")
    
    def crop_audio(self):
        try:
            # Validate inputs first
            input_path, start_sec, end_sec = self.validate_inputs()
            
            # Disable UI elements during processing
            self.set_ui_state(disabled=True)
            
            # Start the cropping process in a separate thread
            thread = threading.Thread(target=self._crop_audio_thread, args=(input_path, start_sec, end_sec))
            thread.daemon = True  # Allows the thread to exit when the main program exits
            thread.start()
            
        except ValueError as e:
            self.show_error(str(e))
    
    def _crop_audio_thread(self, input_path, start_sec, end_sec):
        """The actual cropping work done in a background thread"""
        try:
            # Update UI to show processing
            self.root.after(0, self._update_status, "Processing...", "blue")
            self.root.after(0, self.progress.start, 10)  # Start progress animation
            
            # Load and crop audio
            audio = AudioSegment.from_file(input_path)
            
            # Convert seconds to milliseconds
            start_ms = start_sec * 1000
            end_ms = end_sec * 1000
            
            # Check if end time exceeds audio duration
            if end_ms > len(audio):
                raise ValueError("End time exceeds audio duration!")
                
            # Crop audio
            cropped_audio = audio[start_ms:end_ms]
            
            # Save output file
            base, ext = os.path.splitext(input_path)
            output_path = f"{base}_cropped{ext}"
            cropped_audio.export(output_path, format=ext[1:])
            
            # Update UI on success
            self.root.after(0, self._crop_complete, output_path)
            
        except Exception as e:
            # Handle any errors in the main thread
            self.root.after(0, self.show_error, f"Error processing audio: {str(e)}")
            
        finally:
            # Always re-enable UI
            self.root.after(0, self.set_ui_state, False)
    
    def _update_status(self, message, color="green"):
        """Update status label safely from any thread"""
        self.status.config(text=message, foreground=color)
    
    def _crop_complete(self, output_path):
        """Handle successful completion of cropping"""
        self.progress.stop()
        self._update_status(f"Audio cropped successfully! Saved to: {output_path}")
        messagebox.showinfo("Success", f"Audio cropped successfully!\nSaved to: {output_path}")
    
    def show_error(self, message):
        self._update_status(message, "red")
        messagebox.showerror("Error", message)

if __name__ == "__main__":
    root = tk.Tk()
    app = AudioCropperApp(root)
    root.mainloop()