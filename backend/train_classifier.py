"""Fine-tunes the DistilBERT ticket classifier on the synthetic dataset.

Usage:
    python train_classifier.py
"""
from pathlib import Path

import pandas as pd

from ml.classifier import TicketClassifier

DATA_PATH = Path(__file__).parent / "data" / "tickets.csv"
MODEL_OUT = Path(__file__).parent / "models" / "ticket_classifier"


def main():
    df = pd.read_csv(DATA_PATH)
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)  # shuffle

    texts = df["text"].tolist()
    labels = df["category"].tolist()

    classifier = TicketClassifier()
    metrics = classifier.train(texts, labels, output_dir=str(MODEL_OUT), epochs=2, batch_size=16)

    print("Validation metrics:", metrics)
    print(f"Model saved to {MODEL_OUT}")


if __name__ == "__main__":
    main()
