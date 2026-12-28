# 🌿 LeafLine -- AI Plant Disease Detection

LeafLine is an AI-based plant disease detection system that uses a
**CNN-based pre-trained MobileNetV2 model** with **ImageNet weights**.
The model is trained and tested using our **own prepared plant leaf
dataset** to identify healthy and diseased leaves.

## 🎯 Project Objective

The main objective of LeafLine is to provide a simple web-based system
that helps users identify plant diseases from leaf images and provides
useful information about the detected condition.

## 🤖 AI Model

-   **Model:** MobileNetV2
-   **Architecture:** CNN-based Convolutional Neural Network
-   **Pre-trained weights:** ImageNet
-   **Input image size:** 224 × 224 pixels
-   **Training:** Fine-tuned using our prepared plant leaf dataset
-   **Framework:** TensorFlow / Keras

## 🌱 Supported Plant Classes

The current model includes classes related to:

-   Apple
-   Ashoka
-   Corn (Maize)
-   Peeple
-   Strawberry
-   Tomato
-   Umbar

The system can identify both healthy leaves and several disease
conditions included in the training dataset.

## ✨ Features

-   📷 Upload a plant leaf image
-   📸 Capture an image using the camera
-   🤖 AI-based disease prediction
-   📊 Prediction confidence score
-   🌿 Plant and disease name
-   📝 Disease description
-   ⚠️ Possible cause
-   💊 Recommended cure
-   🔍 Alternative predictions
-   💬 Plant-disease chatbot
-   🌐 Flask-based web interface

## 🛠️ Technologies Used

-   Python
-   TensorFlow
-   Keras
-   Flask
-   NumPy
-   Pillow
-   HTML
-   CSS
-   JavaScript
-   Git & GitHub

## 📁 Project Structure

``` text
LeafLine-Plant-Disease-Detection/
│
├── app.py
├── chatbot.py
├── disease_info.py
├── model.keras
├── train_model.py
├── .gitignore
│
├── static/
│   ├── css/
│   ├── img/
│   └── js/
│
└── templates/
    ├── index.html
    ├── result.html
    └── chat_widget.html
```

> The training dataset is kept outside the GitHub repository because of
> its large size.

## ⚙️ Installation

### 1. Clone the repository

``` bash
git clone https://github.com/dikshajadhav3044/LeafLine-Plant-Disease-Detection.git
cd LeafLine-Plant-Disease-Detection
```

### 2. Create a virtual environment

``` bash
python -m venv venv
```

### 3. Activate the virtual environment on Windows

``` powershell
venv\Scripts\activate
```

### 4. Install dependencies

``` bash
pip install flask tensorflow numpy pillow
```

## 🚀 Run the Application

Start the Flask application:

``` bash
python app.py
```

Open your browser and visit:

``` text
http://127.0.0.1:5000
```

## 🔄 How It Works

1.  User uploads or captures a leaf image.
2.  The image is converted to RGB and resized to 224 × 224 pixels.
3.  Pixel values are normalized.
4.  The image is passed to the trained MobileNetV2 model.
5.  The model predicts the most likely plant disease class.
6.  LeafLine displays the plant name, disease, confidence score,
    description, cause, and recommended cure.
7.  Users can also interact with the plant-disease chatbot.

## 📌 Project Highlights

LeafLine combines a **pre-trained CNN-based MobileNetV2 model** with a
**custom/prepared plant leaf dataset** and a Flask web application. The
system is designed as a practical academic project demonstrating the use
of deep learning for plant disease classification.

## 🔮 Future Scope

-   Add more plant species and disease classes
-   Improve performance on real-world images
-   Add multilingual support
-   Deploy the application online
-   Improve disease information and chatbot capabilities
-   Add more real-world training images

## 👩‍💻 Project

**LeafLine -- AI Plant Disease Detection System**

Built using **Python, TensorFlow, MobileNetV2, and Flask**.
