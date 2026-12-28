from flask import Flask, render_template, request, jsonify
import tensorflow as tf
import numpy as np
from PIL import Image
import base64
from io import BytesIO

from disease_info import disease_info
from chatbot import get_chat_response

app = Flask(__name__)

# Large image upload support
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

# Load model once at startup
model = tf.keras.models.load_model("model.keras")

# Class names, in the exact order the model was trained on
class_names = [
    'Apple___Apple_scab',
    'Apple___Black_rot',
    'Apple___healthy',
    'Ashoka___fungal_blackspot',
    'Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot',
    'Corn_(maize)___Common_rust_',
    'Corn_(maize)___healthy',
    'Peeple___blackspot',
    'Peeple___earlyleaves',
    'Strawberry___Leaf_scorch',
    'Strawberry___healthy',
    'Tomato___Bacterial_spot',
    'Tomato___Late_blight',
    'Tomato___healthy',
    'Umbar___thrips'
]


def _label_to_display(label):
    """Split 'Plant___disease' into readable plant/disease strings."""
    plant, disease = label.split("___")
    plant = plant.replace("_", " ")
    disease = disease.replace("_", " ")
    return plant, disease


def predict_image(img):
    """Run the model on a PIL image and return the full diagnosis payload."""
    resized = img.resize((224, 224))
    arr = np.array(resized) / 255.0
    arr = np.expand_dims(arr, axis=0)

    prediction = model.predict(arr, verbose=0)[0]
    order = np.argsort(prediction)[::-1]  # highest confidence first

    top_idx = int(order[0])
    label = class_names[top_idx]
    plant, disease = _label_to_display(label)
    confidence = float(prediction[top_idx])

    info = disease_info.get(label, {
        "cause": "Not available",
        "cure": "Consult a local agricultural extension office",
        "description": "No additional details available for this class."
    })

    is_healthy = "healthy" in label.lower()

    # Next best guesses, useful when the top confidence is low
    other_predictions = []
    for idx in order[1:3]:
        idx = int(idx)
        o_plant, o_disease = _label_to_display(class_names[idx])
        other_predictions.append({
            "plant": o_plant,
            "disease": o_disease,
            "confidence": round(float(prediction[idx]) * 100, 1)
        })

    return {
        "plant": plant,
        "disease": disease,
        "confidence": confidence,
        "is_healthy": is_healthy,
        "info": info,
        "other_predictions": other_predictions,
    }


def _image_to_data_uri(img, fmt="JPEG"):
    buf = BytesIO()
    img.convert("RGB").save(buf, format=fmt, quality=88)
    encoded = base64.b64encode(buf.getvalue()).decode("utf-8")
    return f"data:image/jpeg;base64,{encoded}"


@app.route("/", methods=["GET", "POST"])
def index():

    if request.method == "POST":
        img = None

        # Image upload via file input
        if "file" in request.files and request.files["file"].filename != "":
            try:
                img = Image.open(request.files["file"]).convert("RGB")
            except Exception:
                return render_template("index.html", error="That file couldn't be read as an image. Try a JPG or PNG.")

        # Image captured via camera (base64 data URL)
        elif request.form.get("image_data"):
            try:
                image_data = request.form.get("image_data").split(",")[1]
                img = Image.open(BytesIO(base64.b64decode(image_data))).convert("RGB")
            except Exception:
                return render_template("index.html", error="Couldn't process the captured photo. Please try again.")

        if img is None:
            return render_template("index.html", error="Add a leaf photo before diagnosing — upload a file or use the camera.")

        result = predict_image(img)

        return render_template(
            "result.html",
            plant=result["plant"],
            disease=result["disease"],
            confidence=round(result["confidence"] * 100, 1),
            is_healthy=result["is_healthy"],
            cause=result["info"]["cause"],
            cure=result["info"]["cure"],
            description=result["info"]["description"],
            other_predictions=result["other_predictions"],
            img_data=_image_to_data_uri(img),
        )

    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    question = request.form.get("question", "")
    answer = get_chat_response(question)
    return jsonify({"answer": answer})


if __name__ == "__main__":
    app.run(debug=True)
