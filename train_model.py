
import nltk
import pickle
import random
import re
from pathlib import Path

# Training examples for five complaint categories
complaints = [
    # Wi-Fi
    ("wifi is not working in the classroom", "Wi-Fi"),
    ("internet connection is very slow", "Wi-Fi"),
    ("unable to connect to campus wifi", "Wi-Fi"),
    ("wifi disconnects frequently", "Wi-Fi"),
    ("internet is unavailable in the library", "Wi-Fi"),
    ("network signal is weak in hostel", "Wi-Fi"),
    ("online classes are interrupted by internet issues", "Wi-Fi"),
    ("campus network is not connecting", "Wi-Fi"),
    ("wifi password is not accepted", "Wi-Fi"),
    ("internet speed is too low", "Wi-Fi"),

    # Electrical
    ("classroom lights are not working", "Electrical"),
    ("electricity supply is interrupted", "Electrical"),
    ("fan is not working in classroom", "Electrical"),
    ("damaged electrical switch in room", "Electrical"),
    ("power socket is broken", "Electrical"),
    ("tube light is flickering", "Electrical"),
    ("exposed electrical wire is dangerous", "Electrical"),
    ("computer lab has a power problem", "Electrical"),
    ("electricity keeps going off", "Electrical"),
    ("ceiling fan makes unusual noise", "Electrical"),
    ("classroom fan is damaged and needs repair", "Electrical"),
    ("electric switch is not functioning", "Electrical"),
    ("no power supply in the computer room", "Electrical"),
    ("classroom lights are broken", "Electrical"),
    ("ceiling fan is not rotating properly", "Electrical"),

    # Laboratory
    ("computer in laboratory is not working", "Laboratory"),
    ("lab equipment is damaged", "Laboratory"),
    ("computer systems are very slow in lab", "Laboratory"),
    ("laboratory projector is not working", "Laboratory"),
    ("missing equipment in physics laboratory", "Laboratory"),
    ("keyboard and mouse are damaged in lab", "Laboratory"),
    ("software is not installed on lab computers", "Laboratory"),
    ("laboratory computers are not starting", "Laboratory"),
    ("printer is not working in laboratory", "Laboratory"),
    ("seminar hall projector is not displaying properly", "Laboratory"),
    ("projector displays unusual colours", "Laboratory"),
    ("projector image keeps disappearing", "Laboratory"),
    ("classroom projector is not working", "Laboratory"),
    ("audio visual equipment needs repair", "Laboratory"),
    ("lab instruments need repair", "Laboratory"),

    # Water
    ("no drinking water available", "Water"),
    ("water cooler is not working", "Water"),
    ("tap is leaking in the washroom", "Water"),
    ("drinking water tastes bad", "Water"),
    ("water supply is stopped", "Water"),
    ("water tank is overflowing", "Water"),
    ("no water in hostel bathroom", "Water"),
    ("water purifier is damaged", "Water"),
    ("pipeline is leaking", "Water"),
    ("water dispenser needs repair", "Water"),

    # Cleanliness
    ("classroom is not clean", "Cleanliness"),
    ("dustbins are overflowing", "Cleanliness"),
    ("washroom is very dirty", "Cleanliness"),
    ("garbage is not collected", "Cleanliness"),
    ("campus surroundings are unhygienic", "Cleanliness"),
    ("bad smell near the classroom", "Cleanliness"),
    ("corridor needs cleaning", "Cleanliness"),
    ("waste is scattered around the campus", "Cleanliness"),
    ("toilets are not maintained properly", "Cleanliness"),
    ("classroom floor is dirty", "Cleanliness"),
]


def tokenize(text):
    return re.findall(r"[a-z]+", text.lower())


def extract_features(text, vocabulary):
    words = set(tokenize(text))
    return {
        word: (word in words)
        for word in vocabulary
    }


def train():
    random.seed(42)
    random.shuffle(complaints)

    vocabulary = sorted({
        word
        for sentence, _ in complaints
        for word in tokenize(sentence)
    })

    training_data = [
        (extract_features(sentence, vocabulary), category)
        for sentence, category in complaints
    ]

    classifier = nltk.NaiveBayesClassifier.train(training_data)

    model_directory = Path("models")
    model_directory.mkdir(exist_ok=True)

    model_path = model_directory / "complaint_model.pkl"

    with open(model_path, "wb") as file:
        pickle.dump(
            {
                "classifier": classifier,
                "vocabulary": vocabulary,
            },
            file
        )

    print("\n===================================")
    print(" SMART CAMPUS AI MODEL TRAINING")
    print("===================================")
    print("Training examples:", len(complaints))
    print("Categories:", len(set(label for _, label in complaints)))
    print("Vocabulary size:", len(vocabulary))
    print("\nModel saved successfully!")
    print("Saved location:", model_path.resolve())
    print("\n===================================")


if __name__ == "__main__":
    train()
