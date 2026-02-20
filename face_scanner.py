import cv2
import numpy as np
import os
import sqlite3
import pickle
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from PIL import Image, ImageTk
import threading
import hashlib

class FaceScanner:
    def __init__(self):
        self.known_face_hashes = []
        self.known_face_names = []
        self.database_file = "faces.db"
        self.cap = None
        self.running = False
        
        # Initialize face cascade classifier
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # Initialize database
        self.init_database()
        
        # Load existing face data
        self.load_face_data()
        
        # Create GUI
        self.create_gui()
    
    def init_database(self):
        """Initialize SQLite database for storing face records"""
        conn = sqlite3.connect(self.database_file)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS faces (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                face_hash TEXT NOT NULL,
                image_path TEXT NOT NULL,
                created_date TEXT NOT NULL
            )
        ''')
        conn.commit()
        conn.close()
    
    def load_face_data(self):
        """Load existing face data from database"""
        conn = sqlite3.connect(self.database_file)
        cursor = conn.cursor()
        cursor.execute("SELECT name, face_hash FROM faces")
        rows = cursor.fetchall()
        conn.close()
        
        for name, face_hash in rows:
            self.known_face_hashes.append(face_hash)
            self.known_face_names.append(name)
    
    def extract_face_features(self, face_img):
        """Extract simple features from face for comparison"""
        # Resize face to standard size
        face_resized = cv2.resize(face_img, (100, 100))
        
        # Convert to grayscale and normalize
        face_gray = cv2.cvtColor(face_resized, cv2.COLOR_BGR2GRAY)
        face_normalized = face_gray / 255.0
        
        # Create a simple hash based on face features
        face_hash = hashlib.md5(face_normalized.tobytes()).hexdigest()
        
        return face_hash
    
    def save_face_data(self, name, face_hash, image_path):
        """Save face data to database"""
        conn = sqlite3.connect(self.database_file)
        cursor = conn.cursor()
        created_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute('''
            INSERT INTO faces (name, face_hash, image_path, created_date)
            VALUES (?, ?, ?, ?)
        ''', (name, face_hash, image_path, created_date))
        conn.commit()
        conn.close()
        
        # Update memory
        self.known_face_hashes.append(face_hash)
        self.known_face_names.append(name)
    
    def create_gui(self):
        """Create the GUI interface"""
        self.root = tk.Tk()
        self.root.title("Face Scanner & Recorder")
        self.root.geometry("800x600")
        
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Video frame
        self.video_label = ttk.Label(main_frame)
        self.video_label.grid(row=0, column=0, columnspan=2, pady=10)
        
        # Status label
        self.status_label = ttk.Label(main_frame, text="Ready to scan", font=("Arial", 12))
        self.status_label.grid(row=1, column=0, columnspan=2, pady=5)
        
        # Name display label
        self.name_label = ttk.Label(main_frame, text="", font=("Arial", 14, "bold"))
        self.name_label.grid(row=2, column=0, columnspan=2, pady=5)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        self.start_button = ttk.Button(button_frame, text="Start Scanning", command=self.start_scanning)
        self.start_button.grid(row=0, column=0, padx=5)
        
        self.stop_button = ttk.Button(button_frame, text="Stop Scanning", command=self.stop_scanning, state="disabled")
        self.stop_button.grid(row=0, column=1, padx=5)
        
        self.record_button = ttk.Button(button_frame, text="Record New Face", command=self.record_new_face)
        self.record_button.grid(row=0, column=2, padx=5)
        
        self.view_button = ttk.Button(button_frame, text="View Recorded Faces", command=self.view_recorded_faces)
        self.view_button.grid(row=0, column=3, padx=5)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(0, weight=1)
    
    def start_scanning(self):
        """Start face scanning"""
        if not self.running:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                messagebox.showerror("Error", "Could not open camera")
                return
            
            self.running = True
            self.start_button.config(state="disabled")
            self.stop_button.config(state="normal")
            self.record_button.config(state="disabled")
            
            # Start scanning thread
            self.scanning_thread = threading.Thread(target=self.scan_faces)
            self.scanning_thread.daemon = True
            self.scanning_thread.start()
    
    def stop_scanning(self):
        """Stop face scanning"""
        self.running = False
        if self.cap:
            self.cap.release()
            self.cap = None
        
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.record_button.config(state="normal")
        
        # Clear video
        self.video_label.config(image='')
        self.status_label.config(text="Ready to scan")
        self.name_label.config(text="")
    
    def scan_faces(self):
        """Continuously scan for faces"""
        while self.running:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            # Convert to grayscale for face detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
            
            # Process each face found
            for (x, y, w, h) in faces:
                # Draw rectangle around face
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                
                # Extract face region
                face_region = frame[y:y+h, x:x+w]
                
                # Extract features and compare with known faces
                if len(face_region) > 0:
                    face_hash = self.extract_face_features(face_region)
                    
                    # Simple matching (in a real app, you'd use more sophisticated matching)
                    name = "Unknown"
                    if len(self.known_face_hashes) > 0:
                        # For simplicity, we'll just check exact hash matches
                        # In practice, you'd want more sophisticated face recognition
                        for i, known_hash in enumerate(self.known_face_hashes):
                            if face_hash == known_hash:
                                name = self.known_face_names[i]
                                break
                    
                    # Display name
                    cv2.rectangle(frame, (x, y+h-35), (x+w, y+h), (0, 255, 0), cv2.FILLED)
                    cv2.putText(frame, name, (x+6, y+h-6), cv2.FONT_HERSHEY_DUPLEX, 1.0, (255, 255, 255), 1)
                    
                    # Update name label
                    if name != "Unknown":
                        self.root.after(0, lambda n=name: self.update_name_display(n))
                    else:
                        self.root.after(0, lambda: self.update_name_display("Face not recognized"))
            
            # Convert frame for display
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            img = img.resize((640, 480), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image=img)
            
            # Update video display
            self.root.after(0, lambda p=photo: self.update_video_display(p))
            
            # Update status
            if len(faces) > 0:
                self.root.after(0, lambda: self.update_status(f"Found {len(faces)} face(s)"))
            else:
                self.root.after(0, lambda: self.update_status("No faces detected"))
    
    def update_video_display(self, photo):
        """Update video display in GUI"""
        self.video_label.config(image=photo)
        self.video_label.image = photo  # Keep reference
    
    def update_status(self, text):
        """Update status label"""
        self.status_label.config(text=text)
    
    def update_name_display(self, name):
        """Update name display label"""
        self.name_label.config(text=f"Recognized: {name}")
    
    def record_new_face(self):
        """Record a new face"""
        name = simpledialog.askstring("Record New Face", "Enter the person's name:")
        if not name:
            return
        
        # Check if name already exists
        if name in self.known_face_names:
            messagebox.showwarning("Warning", f"Face for '{name}' already exists!")
            return
        
        # Open camera for recording
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            messagebox.showerror("Error", "Could not open camera")
            return
        
        # Create recording window
        record_window = tk.Toplevel(self.root)
        record_window.title("Recording Face")
        record_window.geometry("640x520")
        
        video_label = ttk.Label(record_window)
        video_label.pack(pady=10)
        
        status_label = ttk.Label(record_window, text="Position face in camera and click 'Capture'", font=("Arial", 10))
        status_label.pack(pady=5)
        
        def capture_face():
            ret, frame = self.cap.read()
            if ret:
                # Convert to grayscale for face detection
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
                
                if len(faces) == 0:
                    messagebox.showwarning("Warning", "No face detected! Please try again.")
                    return
                
                if len(faces) > 1:
                    messagebox.showwarning("Warning", "Multiple faces detected! Please show only one face.")
                    return
                
                # Get the first face
                x, y, w, h = faces[0]
                face_region = frame[y:y+h, x:x+w]
                
                # Extract face features
                face_hash = self.extract_face_features(face_region)
                
                # Save image
                image_path = f"recorded_faces/{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                os.makedirs("recorded_faces", exist_ok=True)
                cv2.imwrite(image_path, frame)
                
                # Save face data
                self.save_face_data(name, face_hash, image_path)
                
                messagebox.showinfo("Success", f"Face for '{name}' recorded successfully!")
                record_window.destroy()
            
            self.cap.release()
        
        capture_button = ttk.Button(record_window, text="Capture Face", command=capture_face)
        capture_button.pack(pady=10)
        
        # Update video feed
        def update_record_video():
            if self.cap and self.cap.isOpened():
                ret, frame = self.cap.read()
                if ret:
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    img = Image.fromarray(frame_rgb)
                    img = img.resize((640, 480), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(image=img)
                    video_label.config(image=photo)
                    video_label.image = photo
                
                if record_window.winfo_exists():
                    record_window.after(30, update_record_video)
        
        update_record_video()
    
    def view_recorded_faces(self):
        """View all recorded faces"""
        conn = sqlite3.connect(self.database_file)
        cursor = conn.cursor()
        cursor.execute("SELECT name, image_path, created_date FROM faces ORDER BY created_date DESC")
        rows = cursor.fetchall()
        conn.close()
        
        if not rows:
            messagebox.showinfo("Info", "No faces recorded yet!")
            return
        
        # Create view window
        view_window = tk.Toplevel(self.root)
        view_window.title("Recorded Faces")
        view_window.geometry("800x600")
        
        # Create treeview
        tree = ttk.Treeview(view_window, columns=("Name", "Date"), show="headings")
        tree.heading("Name", text="Name")
        tree.heading("Date", text="Recorded Date")
        tree.column("Name", width=300)
        tree.column("Date", width=200)
        tree.pack(pady=10, padx=10, fill="both", expand=True)
        
        # Add data
        for name, image_path, created_date in rows:
            tree.insert("", "end", values=(name, created_date))
        
        # Close button
        close_button = ttk.Button(view_window, text="Close", command=view_window.destroy)
        close_button.pack(pady=10)
    
    def run(self):
        """Run the application"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()
    
    def on_closing(self):
        """Handle window closing"""
        self.running = False
        if self.cap:
            self.cap.release()
        self.root.destroy()

if __name__ == "__main__":
    app = FaceScanner()
    app.run()
