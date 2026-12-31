from flask import Blueprint,render_template,request

from app.utils.image_handler import process_image
from app.utils.celebrity_detector import CelebrityDetector
from app.utils.qa_engine import QAEngine

import base64

main = Blueprint("main", __name__)

celebrity_detector = CelebrityDetector()
qa_engine = QAEngine()

@main.route("/", methods=["GET" , "POST"])
def index():
    player_info=""
    result_img_data=""
    user_question=""
    answer=""

    if request.method == "POST":
        if "image" in request.files:
            image_file = request.files["image"]

            if image_file:
                img_bytes , face_box = process_image(image_file)

                player_info, player_name = celebrity_detector.identify(img_bytes)

                if face_box is not None:
                    result_img_data = base64.b64encode(img_bytes).decode()
                else:
                    player_info="No face detected Please try another image"

        elif "question" in request.form:
            user_question = request.form.get("question", "").strip()
            player_name = request.form.get("player_name", "").strip()
            player_info = request.form.get("player_info", "").strip()
            result_img_data = request.form.get("result_img_data", "").strip()

            if not player_name and player_info:
                for line in player_info.splitlines():
                    cleaned = line.replace("**", "").strip()
                    if cleaned.lower().startswith(("full name:", "- full name:")):
                        player_name = cleaned.split(":", 1)[1].strip()
                        break

            if not user_question:
                answer = "Please enter a question about this celebrity."
            else:
                answer = qa_engine.ask_about_celebrity(player_name, user_question)

    return render_template(
        "index.html",
        player_info=player_info,
        result_img_data=result_img_data,
        user_question=user_question,
        answer=answer,
    )