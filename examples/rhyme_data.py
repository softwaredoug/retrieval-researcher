# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["torch"]
# ///
"""Form a character-level rhyme batch: uv run --script examples/rhyme_data.py."""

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
    ("blue", "shoe", 1),
    ("cat", "dog", 0),
    ("hug", "bog", 0),
    ("cat", "bug", 0),
]


class RhymeBatch(TypedDict):
    ids: Tensor
    side: Tensor
    valid: Tensor
    labels: Tensor


class RhymeModel(nn.Module):
    def __init__(self, dim: int = 8) -> None:
        super().__init__()
        self.char_embed = nn.Embedding(len(VOCAB), dim)

    def forward(self, batch: RhymeBatch) -> Tensor:
        character_ids = batch["ids"]
        vectors = self.char_embed(character_ids)
        return vectors


def encode(word: str) -> list[int]:
    if not word or any(char not in VOCAB for char in word):
        raise ValueError("Expected a nonempty word containing only a-z")
    if len(word) > MAX_WORD_CHARS:
        raise ValueError(f"Words must be at most {MAX_WORD_CHARS} characters")
    return [VOCAB[char] for char in word]


def collate_pairs(rows: list[Pair]) -> RhymeBatch:
    pairs = [(encode(left), encode(right)) for left, right, _ in rows]
    width = PAIR_WIDTH
    ids = torch.zeros((len(rows), width), dtype=torch.long)
    side = torch.zeros_like(ids)
    valid = torch.zeros_like(ids, dtype=torch.bool)

    for i, (left, right) in enumerate(pairs):
        ids[i, :len(left)] = torch.tensor(left, dtype=torch.long)
        ids[i, MAX_WORD_CHARS:MAX_WORD_CHARS + len(right)] = torch.tensor(right, dtype=torch.long)
        side[i, MAX_WORD_CHARS:] = 1  # 0 = first word slot; 1 = second word slot
        valid[i, :len(left)] = True
        valid[i, MAX_WORD_CHARS:MAX_WORD_CHARS + len(right)] = True

    labels = torch.tensor([label for _, _, label in rows], dtype=torch.long)
    return {"ids": ids, "side": side, "valid": valid, "labels": labels}


def main() -> None:
    batch = collate_pairs(EXAMPLES)
    for name, tensor in batch.items():
        print(f"{name} {tuple(tensor.shape)}:\n{tensor}")

    # The lookup is part of the model; ids from collation go into forward().
    model = RhymeModel()
    x = model(batch)
    print("Character lookup output:", tuple(x.shape))
    print("Transformer src_key_padding_mask:\n", ~batch["valid"])


if __name__ == "__main__":
    main()
