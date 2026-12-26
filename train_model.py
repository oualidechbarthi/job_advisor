import joblib  # Tool to save the model in a file
import pandas as pd  # Tool to work with tables
from sklearn.feature_extraction.text import TfidfVectorizer  # Turns text into numbers
from sklearn.linear_model import LogisticRegression  # The AI model that chooses a field
from sklearn.metrics import accuracy_score, classification_report  # Tools to measure the results
from sklearn.model_selection import train_test_split  # Splits the data in two parts
from sklearn.pipeline import make_pipeline  # Connects several steps together

df = pd.read_parquet("clean_offers.parquet")  # Open the clean data from step 2

X = df["title_clean"]  # The question: the job title
y = df["function"]  # The answer: the job field

X_train, X_test, y_train, y_test = train_test_split(  # Create the training part and the test part
    X, y,  # The data to split
    test_size=0.2,  # Keep 20% for the test
    random_state=42,  # Always make the same split, so results don't change each time
    stratify=y,  # Keep the same % of each field in both parts
)
print("Training offers:", len(X_train))  # Number of offers used to learn
print("Test offers:", len(X_test))  # Number of offers hidden from the model

model = make_pipeline(  # Create the complete model with 2 steps
    TfidfVectorizer(ngram_range=(1, 2), min_df=2),  # Step 1: words and pairs of words become numbers
    LogisticRegression(max_iter=1000),  # Step 2: learn which words go with which field
)
model.fit(X_train, y_train)  # Train: the model learns from the training part

predictions = model.predict(X_test)  # The model answers for the hidden offers
print("Accuracy:", round(accuracy_score(y_test, predictions) * 100, 1), "%")  # % of correct answers
print(classification_report(y_test, predictions))  # Detailed score for each field

examples = ["technicien support informatique", "téléconseiller francophone", "comptable junior"]  # Titles to try
for title in examples:  # Take the titles one by one
    field = model.predict([title])[0]  # Ask the model for the field
    confidence = model.predict_proba([title]).max() * 100  # How sure the model is, in %
    print(title, "->", field, f"({confidence:.0f}%)")  # Show the answer

joblib.dump(model, "model.joblib")  # Save the trained model for our Flask API
