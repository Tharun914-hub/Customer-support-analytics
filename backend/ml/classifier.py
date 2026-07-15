"""Fine-tuned DistilBERT classifier for support ticket categorization.

DistilBERT (a distilled BERT model) is used instead of full bert-base-uncased
so the fine-tuning step in this demo finishes in a few minutes on CPU. The
same code works unchanged with "bert-base-uncased" by changing BASE_MODEL_NAME.
"""
import json
from pathlib import Path

import numpy as np
import torch
from torch.utils.data import Dataset
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
    Trainer,
    TrainingArguments,
)

BASE_MODEL_NAME = "distilbert-base-uncased"
MAX_LENGTH = 64


class TicketDataset(Dataset):
    def __init__(self, encodings, labels):
        self.encodings = encodings
        self.labels = labels

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        item = {k: torch.tensor(v[idx]) for k, v in self.encodings.items()}
        item["labels"] = torch.tensor(self.labels[idx])
        return item


class TicketClassifier:
    """Wraps a fine-tuned DistilBERT sequence classification model."""

    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.id2label = None
        self.label2id = None

    # ---------- training ----------

    def train(self, texts, labels, output_dir: str, epochs: int = 2, batch_size: int = 16):
        classes = sorted(set(labels))
        self.label2id = {c: i for i, c in enumerate(classes)}
        self.id2label = {i: c for c, i in self.label2id.items()}

        self.tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL_NAME)
        self.model = AutoModelForSequenceClassification.from_pretrained(
            BASE_MODEL_NAME,
            num_labels=len(classes),
            id2label=self.id2label,
            label2id=self.label2id,
        )

        n_val = max(1, int(len(texts) * 0.15))
        train_texts, val_texts = texts[n_val:], texts[:n_val]
        train_labels, val_labels = labels[n_val:], labels[:n_val]

        train_ids = [self.label2id[l] for l in train_labels]
        val_ids = [self.label2id[l] for l in val_labels]

        train_enc = self.tokenizer(train_texts, truncation=True, padding=True, max_length=MAX_LENGTH)
        val_enc = self.tokenizer(val_texts, truncation=True, padding=True, max_length=MAX_LENGTH)

        train_ds = TicketDataset(train_enc, train_ids)
        val_ds = TicketDataset(val_enc, val_ids)

        args = TrainingArguments(
            output_dir=str(Path(output_dir) / "checkpoints"),
            num_train_epochs=epochs,
            per_device_train_batch_size=batch_size,
            per_device_eval_batch_size=batch_size,
            eval_strategy="epoch",
            save_strategy="no",
            logging_steps=10,
            learning_rate=5e-5,
            report_to=[],
        )

        def compute_metrics(eval_pred):
            logits, labels_ = eval_pred
            preds = np.argmax(logits, axis=-1)
            acc = (preds == labels_).mean()
            return {"accuracy": float(acc)}

        trainer = Trainer(
            model=self.model,
            args=args,
            train_dataset=train_ds,
            eval_dataset=val_ds,
            compute_metrics=compute_metrics,
        )
        trainer.train()
        metrics = trainer.evaluate()

        self.save(output_dir)
        return metrics

    # ---------- inference ----------

    def predict(self, text: str) -> dict:
        if self.model is None:
            raise RuntimeError("Model not loaded. Call load(model_dir) or train(...) first.")

        inputs = self.tokenizer(text, truncation=True, padding=True, max_length=MAX_LENGTH, return_tensors="pt")
        with torch.no_grad():
            logits = self.model(**inputs).logits
        probs = torch.softmax(logits, dim=-1)[0].tolist()

        best_idx = int(np.argmax(probs))
        return {
            "category": self.id2label[best_idx],
            "confidence": round(probs[best_idx], 4),
            "probabilities": {self.id2label[i]: round(p, 4) for i, p in enumerate(probs)},
        }

    # ---------- persistence ----------

    def save(self, output_dir: str):
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)
        self.model.save_pretrained(out)
        self.tokenizer.save_pretrained(out)
        with open(out / "label_map.json", "w") as f:
            json.dump(self.id2label, f)

    def load(self, model_dir: str):
        model_dir = Path(model_dir)
        self.tokenizer = AutoTokenizer.from_pretrained(model_dir)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_dir)
        self.model.eval()
        with open(model_dir / "label_map.json") as f:
            raw = json.load(f)
        self.id2label = {int(k): v for k, v in raw.items()}
        self.label2id = {v: k for k, v in self.id2label.items()}
        return self
