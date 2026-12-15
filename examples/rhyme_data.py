# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["torch"]
# ///
"""Form a character-level rhyme batch: uv run --script examples/rhyme_data.py."""

import argparse
from pathlib import Path
from string import ascii_lowercase
from typing import TypedDict

import torch
from torch import Tensor, nn

VOCAB = {char: i for i, char in enumerate(ascii_lowercase)}
MAX_WORD_CHARS = 4
PAIR_WIDTH = 2 * MAX_WORD_CHARS
Pair = tuple[str, str, int]
EXAMPLES: list[Pair] = [
    ("hug", "bug", 1),
    ("bog", "fog", 1),
    ("sun", "fun", 1),
    ("cat", "hat", 1),
    ("day", "say", 1),
    ("red", "bed", 1),
    ("man", "can", 1),
    ("pin", "bin", 1),
    ("top", "hop", 1),
    ("hen", "ten", 1),
    ("dig", "pig", 1),
    ("car", "bar", 1),
    ("sky", "why", 1),
    ("cat", "dog", 0),
    ("hug", "bog", 0),
    ("cat", "bug", 0),
    ("sun", "cat", 0),
    ("red", "dog", 0),
    ("man", "pin", 0),
    ("top", "ten", 0),
    ("car", "cat", 0),
    ("sky", "cat", 0),
    ("bee", "bed", 0),
    ("hot", "hut", 0),
    ("day", "dog", 0),
    ("pig", "bug", 0),
    ("glue", "bus", 0),
    ("glue", "cat", 0),
    ("glue", "dog", 0),
    ("glue", "man", 0),
    ('glue', 'blue', 1),
    ('glue', 'shoe', 1),
    ('glue', 'true', 1),
    ('glue', 'clue', 1),
    ('glue', 'flew', 1),
    ('glue', 'stew', 1),
    ('glue', 'grew', 1),
    ('glue', 'new', 1),
    ('glue', 'chew', 1),
    ('glue', 'view', 1),
    ('glue', 'knew', 1),
    ('glue', 'dew', 1),
    ('glue', 'few', 1),
    ('glue', 'pew', 1),
]
DEFAULT_CHECKPOINT = Path(__file__).with_name("rhyme_model.pt")


class RhymeBatch(TypedDict):
    ids: Tensor
    side: Tensor
    valid: Tensor
    labels: Tensor


class RhymeModel(nn.Module):
    def __init__(self, dim: int = 8) -> None:
        super().__init__()
        self.char_embed = nn.Embedding(len(VOCAB), dim)
        self.fc1 = nn.Linear(PAIR_WIDTH * dim, 16)
        self.fc2 = nn.Linear(16, 2)

    def forward(self, batch: RhymeBatch) -> Tensor:
        embeddings = self.char_embed(batch["ids"])
        valid = batch["valid"].unsqueeze(-1)
        embeddings = embeddings * valid
        features = embeddings.flatten(start_dim=1)
        hidden = torch.relu(self.fc1(features))
        logits = self.fc2(hidden)
        return logits


def encode(word: str) -> list[int]:
    if not word or any(char not in VOCAB for char in word):
        raise ValueError("Expected a nonempty word containing only a-z")
    if len(word) > MAX_WORD_CHARS:
        raise ValueError(f"Words must be at most {MAX_WORD_CHARS} characters")
    return [VOCAB[char] for char in word]


def collate_pairs(rows: list[Pair]) -> RhymeBatch:
    pairs = [(encode(left), encode(right)) for left, right, _ in rows]
    width = PAIR_WIDTH
    ids = torch.zeros((2*len(rows), width), dtype=torch.long)
    side = torch.zeros_like(ids)
    valid = torch.zeros_like(ids, dtype=torch.bool)

    def concat(idx, left, right):
        ids[idx, :len(left)] = torch.tensor(left, dtype=torch.long)
        ids[idx, MAX_WORD_CHARS:MAX_WORD_CHARS + len(right)] = torch.tensor(right, dtype=torch.long)
        side[idx, MAX_WORD_CHARS:] = 1  # 0 = first word slot; 1 = second word slot
        valid[idx, :len(left)] = True
        valid[idx, MAX_WORD_CHARS:MAX_WORD_CHARS + len(right)] = True

    for i, (left, right) in enumerate(pairs):
        idx = 2 * i
        concat(idx, left, right)
        concat(idx + 1, right, left)

    labels = []
    for _, _, label in rows:
        labels.extend([label, label])  # duplicate for both orderings

    labels = torch.tensor(labels, dtype=torch.long)

    return {"ids": ids, "side": side, "valid": valid, "labels": labels}


def train(checkpoint: Path, epochs: int) -> None:
    if epochs < 1:
        raise ValueError("--epochs must be at least 1")

    torch.manual_seed(7)
    batch = collate_pairs(EXAMPLES)
    model = RhymeModel()
    loss_fn = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.03)

    model.train()
    for _ in range(epochs):
        optimizer.zero_grad()
        logits = model(batch)
        loss = loss_fn(logits, batch["labels"])
        loss.backward()
        optimizer.step()

    checkpoint.parent.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), checkpoint)
    print(f"Trained on {len(EXAMPLES)} hand-labeled pairs for {epochs} epochs.")
    print(f"Final training loss: {loss.item():.3f}")
    print(f"Saved model to {checkpoint}")


def predict(pair: str, checkpoint: Path) -> None:
    if not checkpoint.is_file():
        raise FileNotFoundError(
            f"No trained model at {checkpoint}. Run with --train first."
        )

    words = pair.split(",")
    if len(words) != 2:
        raise ValueError("Pass exactly two comma-separated words, e.g. run,bun")

    left, right = (word.strip() for word in words)
    batch = collate_pairs([(left, right, 0)])
    batch['ids'] = batch['ids'][:1]
    batch['side'] = batch['side'][:1]
    batch['valid'] = batch['valid'][:1]
    batch['labels'] = batch['labels'][:1]
    model = RhymeModel()
    model.load_state_dict(torch.load(checkpoint, map_location="cpu", weights_only=True))
    model.eval()

    with torch.inference_mode():
        logits = model(batch)
        predicted = int(logits.argmax(dim=1).item())

    answer = "rhyme" if predicted == 1 else "does not rhyme"
    print(f"{left}, {right} → {answer} (class {predicted})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Train or query the toy rhyme model.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--train", action="store_true", help="train on the hand-coded examples")
    mode.add_argument("--predict", metavar="WORD1,WORD2", help="predict a pair, e.g. run,bun")
    parser.add_argument("--epochs", type=int, default=300, help="training epochs (default: 300)")
    parser.add_argument(
        "--checkpoint",
        type=Path,
        default=DEFAULT_CHECKPOINT,
        help=f"model weights path (default: {DEFAULT_CHECKPOINT})",
    )
    args = parser.parse_args()

    if args.train:
        train(args.checkpoint, args.epochs)
    else:
        predict(args.predict, args.checkpoint)


if __name__ == "__main__":
    main()
