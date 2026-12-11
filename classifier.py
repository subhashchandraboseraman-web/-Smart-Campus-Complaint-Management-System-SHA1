
import pickle
import re
from pathlib import Path

MODEL_PATH = Path(__file__).parent / "models" / "complaint_model.pkl"


def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "AI model not found. Run: python train_model.py"
        )

    with open(MODEL_PATH, "rb") as file:
        model_data = pickle.load(file)

    return model_data["classifier"], model_data["vocabulary"]


def tokenize(text):
    return re.findall(r"[a-z]+", text.lower())


def predict_category(text):
    if not text or not text.strip():
        raise ValueError("Please enter a complaint description.")

    classifier, vocabulary = load_model()

    words = set(tokenize(text))

    features = {
        word: word in words
        for word in vocabulary
    }

    category = classifier.classify(features)
    probabilities = classifier.prob_classify(features)

    confidence = probabilities.prob(category) * 100

    return category, round(confidence, 2)


if __name__ == "__main__":
    test_complaints = [
        "The internet is very slow in my classroom",
        "The classroom fan is not working",
        "The computer systems in the laboratory are damaged",
        "There is no drinking water in the college",
        "The washroom is very dirty",
        "The classroom has no electricity",
        "The seminar hall projector displays unusual colours and loses its image",
        "The electrical switchboard is damaged",
        "The lights keep flickering in the lecture hall",
    ]

    print("\n===================================")
    print(" SMART CAMPUS AI PREDICTION TEST")
    print("===================================")

    for complaint in test_complaints:
        category, confidence = predict_category(complaint)

        print("\nComplaint:", complaint)
        print("Predicted category:", category)
        print("Confidence:", confidence, "%")

    print("\n===================================")
