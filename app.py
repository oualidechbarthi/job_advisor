from io import BytesIO  # Lets us read the PDF in memory, without saving it

import joblib  # Tool to open the saved model
from flask import Flask, render_template, request  # Flask, the HTML pages, and the data sent by the client
from flask_restful import Api, Resource, reqparse  # Tools to build the REST API
from pypdf import PdfReader  # Tool that reads PDF files

from compare import compare  # Our comparison function

WEBSITE = "https://oualidechbarthi.github.io"  # The only other website allowed to use this API

app = Flask(__name__, template_folder="docs")  # Create the application (the page is in "docs", the folder used by GitHub Pages)
app.config["RESTFUL_JSON"] = {"ensure_ascii": False}  # Show accents correctly (é, à, ç)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # Refuse requests bigger than 5 MB
api = Api(app)  # Add the REST features

model = joblib.load("model.joblib")  # Open your trained model once, when the server starts

parser = reqparse.RequestParser()  # Create a checker for the data sent to /predict
parser.add_argument("title", type=str, required=True, location="json", help="Send a job title")  # "title" is required in the JSON


def read_pdf(file):  # Read the text inside a PDF
    reader = PdfReader(BytesIO(file.read()))  # Open the PDF from memory
    return "\n".join(page.extract_text() or "" for page in reader.pages)  # Join the text of all the pages


@app.after_request  # Runs after each request, just before the answer leaves
def allow_website(response):  # Browsers block answers between two different websites, except if the API allows it (CORS)
    response.headers["Access-Control-Allow-Origin"] = WEBSITE  # Allow my GitHub page to read the answers
    return response  # Send the answer


@app.route("/health")  # A small address used to check that the API is awake
def health():  # Runs when the page or Render asks "are you there?"
    return {"status": "ok"}  # Answer "yes"


@app.route("/")  # The home page
def home():  # Runs when the client opens the website
    return render_template("index.html")  # Send the HTML page to the browser


class Predict(Resource):  # Finds the field of a job title
    def post(self):  # Runs on a POST request
        title = parser.parse_args()["title"]  # Read the title sent by the client
        clean = " ".join(title.lower().split())  # Small letters, single spaces
        if clean == "":  # If the title is empty
            return {"error": "Le titre est vide."}, 400  # 400 = bad request
        field = model.predict([clean])[0]  # Ask the model for the job field
        confidence = model.predict_proba([clean]).max() * 100  # How sure the model is, in %
        return {"title": title, "field": field, "confidence": round(float(confidence), 1)}  # Send the answer in JSON


class Compare(Resource):  # Compares a CV with a job offer
    def post(self):  # Runs on a POST request
        cv = request.files.get("cv")  # The PDF file sent by the form
        offer_title = request.form.get("offer_title", "").strip()  # The title of the offer
        offer_text = request.form.get("offer_text", "").strip()  # The description of the offer
        if not cv or not offer_title or not offer_text:  # If something is missing
            return {"error": "Remplissez tous les champs et ajoutez votre CV."}, 400  # 400 = bad request

        try:  # The number can be wrong
            years = float(request.form.get("years", "0"))  # Turn the text into a number
        except ValueError:  # If it is not a number
            years = -1  # Mark it as wrong
        if not 0 <= years <= 60:  # If the number makes no sense
            return {"error": "Le nombre d'années d'expérience est incorrect."}, 400  # Refuse it

        try:  # The file can be broken, or not a real PDF
            cv_text = read_pdf(cv)  # Read the text of the CV
        except Exception:  # If the reading fails
            return {"error": "Impossible de lire ce fichier. Envoyez un PDF valide."}, 400  # Explain the problem
        if len(cv_text.strip()) < 50:  # Almost no text: probably a scanned CV
            return {"error": "Ce PDF ne contient pas de texte. Est-ce un CV scanné ?"}, 400  # Explain the problem

        return compare(model, cv_text, years, offer_title, offer_text)  # Compare and send the result in JSON


api.add_resource(Predict, "/predict")  # Connect Predict to the URL /predict
api.add_resource(Compare, "/compare")  # Connect Compare to the URL /compare

if __name__ == "__main__":  # True only when you run this file directly
    app.run(debug=True)  # Start the server
