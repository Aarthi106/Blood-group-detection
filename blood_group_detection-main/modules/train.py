from modules.data_loader import load_data
from modules.model import build_model

def train(dataset_path):

    train_data, val_data = load_data(dataset_path)

    model = build_model()

    model.fit(
        train_data,
        validation_data=val_data,
        epochs=24
    )

    model.save("blood_model.h5")

    print("Model saved successfully!")