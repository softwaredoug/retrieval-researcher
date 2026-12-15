# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["torch"]
# ///
"""Form a character-level rhyme batch: uv run --script examples/rhyme_data.py."""

from string import ascii_lowercase
from typing import TypedDict

import torch
from torch import Tensor, nn
from torch.utils.data import DataLoader

VOCAB = {char: i for i, char in enumerate(ascii_lowercase)}
Pair = tuple[str, str, int]
EXAMPLES: list[Pair] = [
    ("hug", "bug", 1),
    ("bag", "hug", 0),
    ("day", "play", 1),
    ("love", "move", 0),
    ("blue", "through", 1),
]


class RhymeBatch(TypedDict):
    ids: Tensor
    side: Tensor
    valid: Tensor
    labels: Tensor


def encode(word: str) -> list[int]:
    if not word or any(char not in VOCAB for char in word):
        raise ValueError("Expected a nonempty word containing only a-z")
    return [VOCAB[char] for char in word]


def collate_pairs(rows: list[Pair]) -> RhymeBatch:
    pairs = [(encode(left), encode(right)) for left, right, _ in rows]
    width = max(len(left) + len(right) for left, right in pairs)
    ids = torch.zeros((len(rows), width), dtype=torch.long)
    side = torch.zeros_like(ids)
    valid = torch.zeros_like(ids, dtype=torch.bool)

    for i, (left, right) in enumerate(pairs):
        cut, end = len(left), len(left) + len(right)
        ids[i, :end] = torch.tensor(left + right, dtype=torch.long)
        side[i, cut:end] = 1  # 0 = first word; 1 = second word
        valid[i, :end] = True

    labels = torch.tensor([label for _, _, label in rows], dtype=torch.long)
    return {"ids": ids, "side": side, "valid": valid, "labels": labels}


def main() -> None:
    loader = DataLoader(EXAMPLES, batch_size=3, shuffle=False, collate_fn=collate_pairs)
    batch = next(iter(loader))
    for name, tensor in batch.items():
        print(f"{name} {tuple(tensor.shape)}:\n{tensor}")

    # These are trainable character vectors, before position or side information.
    char_embed = nn.Embedding(len(VOCAB), 8)
    x = char_embed(batch["ids"])
    print("Character lookup output:", tuple(x.shape))
    print("Transformer src_key_padding_mask:\n", ~batch["valid"])


if __name__ == "__main__":
    main()
