from flask import Flask, jsonify, request

from config import DEFAULT_PROMPT, load_gemini_model
from gemini_client import GeminiError, GeminiTimeoutError, generate_description, generate_text
from image_utils import InvalidImageError, open_rgb_image


app = Flask(__name__)
app.config["GEMINI_MODEL"] = load_gemini_model()


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.post("/ping")
def ping():
    model = app.config["GEMINI_MODEL"]
    try:
        response = generate_text(model, "Reply with OK.")
    except GeminiTimeoutError as error:
        app.logger.warning("%s", error)
        return jsonify(error=str(error), model=model), 504
    except GeminiError as error:
        app.logger.warning("%s", error)
        return jsonify(error=str(error), model=model), 502

    if not response or not response.strip():
        return jsonify(error="Gemini returned no text.", model=model), 502

    return jsonify(status="ok", model=model, response=response)


@app.post("/analyze")
def analyze():
    prompt = request.args.get("prompt", DEFAULT_PROMPT)
    model = app.config["GEMINI_MODEL"]

    try:
        with open_rgb_image(request.get_data()) as (image, original_format):
            size = image.size
            description = generate_description(model, prompt, image)
    except InvalidImageError as error:
        return jsonify(error=str(error)), 400
    except GeminiError as error:
        app.logger.warning("%s", error)
        return jsonify(error="Gemini could not analyze the image."), 502

    return jsonify(
        response=description, model=model, image_format=original_format, image_size=list(size)
    )
