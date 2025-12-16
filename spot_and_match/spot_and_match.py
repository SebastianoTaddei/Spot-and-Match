import os
import math
import random
from pathlib import Path
from typing import Callable, Literal

from PIL import Image, ImageDraw

PRIMES = (5, 7, 11, 13, 17)


def prime_order(prime: int) -> int:
    return prime**2 + prime + 1


def largest_prime_order(num_symbols: int) -> int:
    min_order = prime_order(PRIMES[0])
    assert (
        num_symbols >= min_order
    ), f"At least {min_order} symbols are required, found {num_symbols}"

    for prime in reversed(PRIMES):
        if prime_order(prime) <= num_symbols:
            return prime

    max_order = prime_order(PRIMES[-1])
    assert False, f"At most {max_order} symbols are supported, found {num_symbols}"


def load_symbols(symbols_folder: Path) -> list[Image.Image]:
    assert symbols_folder.exists(), f"Symbol folder {symbols_folder} does not exist"

    def filename_to_num(path: Path) -> int:
        return int(path.stem)

    files = sorted(symbols_folder.glob("*.png"), key=filename_to_num)

    return [Image.open(file).convert("RGBA") for file in files]


def get_symbols_positions(
    prime: int,
) -> list[tuple[str] | tuple[Literal["inf"], int] | tuple[int, int]]:
    prime_range = range(prime)
    return (
        [(x, y) for x in prime_range for y in prime_range]
        + [("inf", m) for m in prime_range]
        + [("infv",)]
    )


def get_cards(num_symbols: int) -> list[list[int]]:
    prime = largest_prime_order(num_symbols=num_symbols)
    symbols_positions = get_symbols_positions(prime=prime)
    sym2idx = {symbol: index for index, symbol in enumerate(symbols_positions)}
    cards = []

    prime_range = range(prime)
    for m in prime_range:
        for b in prime_range:
            line = [sym2idx[(x, (m * x + b) % prime)] for x in prime_range]
            line.append(sym2idx[("inf", m)])
            cards.append(line)

    for a in prime_range:
        line = [sym2idx[(a, y)] for y in prime_range]
        line.append(sym2idx[("infv",)])
        cards.append(line)

    cards.append([sym2idx[("inf", m)] for m in prime_range] + [sym2idx[("infv",)]])

    assert len(cards) == len(
        symbols_positions
    ), f"Internal error: {len(cards)} != {len(symbols_positions)}"

    return cards


def lanczos() -> int:
    return Image.LANCZOS  # pyright: ignore[reportAttributeAccessIssue]


def generate_cards(
    symbols: list[Image.Image],
    cards: list[list[int]],
    output_folder: Path,
    progress: Callable[[int, int], None],
    rotate: bool = False,
):
    random.seed(314159)

    symbols = symbols[: len(cards)]

    random.shuffle(symbols)
    perm = list(range(len(cards)))
    random.shuffle(perm)

    card_size = 1200
    center = card_size // 2
    radius = card_size // 3
    target_max_side = card_size // 4

    os.makedirs(output_folder, exist_ok=True)

    for i, card in enumerate(cards, start=1):
        base = Image.new("RGBA", (card_size, card_size), (255, 255, 255, 255))
        draw = ImageDraw.Draw(base)

        outline_r = card_size // 2
        draw.ellipse(
            [
                center - outline_r,
                center - outline_r,
                center + outline_r,
                center + outline_r,
            ],
            outline=(0, 0, 0, 255),
            width=6,
        )

        centre_symbol_idx = random.choice(card)

        others = [s for s in card if s != centre_symbol_idx]
        random.shuffle(others)

        centre_img = symbols[perm[centre_symbol_idx]]
        w, h = centre_img.size
        scale = target_max_side / max(w, h)
        centre_resized = centre_img.resize((int(w * scale), int(h * scale)), lanczos())

        centre_rot = (
            centre_resized.rotate(random.uniform(0, 360), expand=True)
            if rotate
            else centre_resized
        )

        base.paste(
            centre_rot,
            (center - centre_rot.width // 2, center - centre_rot.height // 2),
            centre_rot,
        )

        num_ring = len(others)

        for j, sym_idx in enumerate(others):
            sym_img = symbols[perm[sym_idx]]
            w, h = sym_img.size
            scale = target_max_side / max(w, h)
            sym_resized = sym_img.resize((int(w * scale), int(h * scale)), lanczos())

            sym_rot = (
                sym_resized.rotate(random.uniform(0, 360), expand=True)
                if rotate
                else sym_resized
            )

            angle = 2 * math.pi * j / num_ring
            jit = random.randint(-20, 20)
            cx = center + int((radius + jit) * math.cos(angle))
            cy = center + int((radius + jit) * math.sin(angle))

            base.paste(
                sym_rot,
                (cx - sym_rot.width // 2, cy - sym_rot.height // 2),
                sym_rot,
            )

        base.save(output_folder / f"card_{i:03d}.png")
        progress(i, len(cards))
