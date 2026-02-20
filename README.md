# Face Scanner & Recorder

A Python application that scans faces using your camera and can record/recognize faces with names.

## Features

- **Real-time Face Scanning**: Uses your webcam to detect and recognize faces
- **Face Recording**: Save new faces with custom names
- **Face Recognition**: Automatically identifies previously recorded faces
- **Database Storage**: Stores face data in SQLite database
- **GUI Interface**: Easy-to-use tkinter interface

## Installation

1. Install Python 3.7 or higher
2. Install required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the application:
```bash
python face_scanner.py
```

2. **Start Scanning**: Click "Start Scanning" to begin face detection
3. **Record New Face**: Click "Record New Face" to add a new person
4. **View Records**: Click "View Recorded Faces" to see all saved faces

## How It Works

1. **Scanning Mode**: The app continuously scans for faces using your camera
2. **Recognition**: When a face is detected, it compares with recorded faces
3. **Display**: Shows the person's name if recognized, or "Face not recognized" if unknown
4. **Recording**: You can capture and save new faces with names for future recognition

## File Structure

- `face_scanner.py`: Main application file
- `faces.db`: SQLite database storing face records
- `face_encodings.pkl`: Cached face encodings for faster loading
- `recorded_faces/`: Folder containing captured face images
- `requirements.txt`: Python dependencies

## Requirements

- Python 3.7+
- OpenCV
- face-recognition library
- NumPy
- Pillow
- tkinter (usually comes with Python)

## Notes

- Make sure your webcam is connected and working
- Good lighting conditions improve face recognition accuracy
- The app creates a local database to store face information
- All data is stored locally on your computer
