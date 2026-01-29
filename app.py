

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import smart_chat

# ---------------- APP CONFIG ----------------
app = Flask(__name__)
CORS(app)  # ✅ Allow frontend requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PDF_FOLDER = os.path.join(BASE_DIR, "generated_pdfs")

# Ensure PDF folder exists
os.makedirs(PDF_FOLDER, exist_ok=True)

# ---------------- ROUTES ----------------
@app.route("/")
def home():
    return "✅ FastSewa Backend is Running"


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)

    user_message = data.get("message", "")
    user_id = data.get("user_id", "default")

    # Get response from smart_chat
    result = smart_chat.get_response(user_message, user_id)

    pdf_generated = False
    pdf_file = ""

    # If smart_chat returns dict
    if isinstance(result, dict):
        response_text = result.get("response", "")
        pdf_file = result.get("pdf_file", "")
        pdf_generated = bool(pdf_file)

    # If smart_chat returns string
    else:
        response_text = result
        if "PDF generated successfully" in response_text:
            pdf_generated = True

    return jsonify({
        "success": True,
        "response": response_text,
        "pdf_generated": pdf_generated,
        "pdf_file": pdf_file
    })


@app.route("/api/download-pdf/<filename>")
def download_pdf(filename):
    return send_from_directory(
        PDF_FOLDER,
        filename,
        as_attachment=True
    )


# ---------------- RUN SERVER ----------------
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
