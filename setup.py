from setuptools import setup, find_packages

setup(
    name="face-scanner",
    version="1.0.0",
    description="Face scanning and recording application",
    author="Your Name",
    packages=find_packages(),
    install_requires=[
        "opencv-python>=4.8.0",
        "face-recognition>=1.3.0",
        "numpy>=1.24.0",
        "pillow>=10.0.0",
    ],
    python_requires=">=3.7",
)
