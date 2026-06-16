"""Tiny Game Store: a small standard-library shop management game."""

from __future__ import annotations

from dataclasses import dataclass, field
import random
import tkinter as tk
from tkinter import ttk


@dataclass(frozen=True)
class Product:
    key: str
    title: str
    genre: str
    cost: int
    price: int
    hype: int


CATALOG: tuple[Product, ...] = (
    Product("platformer", "Moonjump Platformer", "arcade", 10, 18, 4),
    Product("farm", "Rainy Rooftop Farm", "cozy", 14, 25, 6),
    Product("tactics", "Pocket Star Tactics", "strategy", 18, 34, 8),
    Product("puzzle", "Lantern Logic", "puzzle", 12, 22, 5),
)


CUSTOMER_TASTES = ("arcade", "cozy", "strategy", "puzzle")


@dataclass
class GameState:
    rng: random.Random = field(default_factory=random.Random)
    day: int = 1
    cash: int = 80
    reputation: int = 6
    buzz: int = 10
    inventory: dict[str, int] = field(
        default_factory=lambda: {product.key: 1 for product in CATALOG}
    )
    log: list[str] = field(default_factory=list)
    game_over: bool = False
    won: bool = False

    def buy_stock(self, product_key: str) -> bool:
        product = get_product(product_key)
        if self.game_over:
            self.log.append("The season is already over.")
            return False
        if self.cash < product.cost:
            self.log.append(f"Not enough cash to order {product.title}.")
            return False

        self.cash -= product.cost
        self.inventory[product.key] = self.inventory.get(product.key, 0) + 1
        self.buzz += max(1, product.hype // 3)
        self.log.append(f"Ordered 1 copy of {product.title}.")
        return True

    def open_store(self) -> list[str]:
        if self.game_over:
            return ["The season is already over."]

        events: list[str] = [f"Day {self.day}: doors open."]
        customer_count = self.rng.randint(4, 7)

        for _ in range(customer_count):
            taste = self.rng.choice(CUSTOMER_TASTES)
            sold = self._try_sale(taste)
            events.append(sold or f"A {taste} fan browsed but left empty-handed.")

        rent = 8 + self.day // 3
        self.cash -= rent
        self.buzz = max(0, self.buzz - 3)
        self.day += 1

        events.append(f"Paid {rent} coins in rent and utilities.")
        self._check_end_state(events)
        self.log.extend(events)
        return events

    def _try_sale(self, taste: str) -> str | None:
        matching_products = [
            product
            for product in CATALOG
            if product.genre == taste and self.inventory.get(product.key, 0) > 0
        ]
        if not matching_products:
            return None

        product = max(matching_products, key=lambda item: item.price)
        chance = 38 + self.reputation * 2 + self.buzz + product.hype
        if self.rng.randint(1, 100) > min(chance, 92):
            return None

        self.inventory[product.key] -= 1
        self.cash += product.price
        self.reputation += 1
        self.buzz += 1
        return f"Sold {product.title} to a {taste} fan for {product.price} coins."

    def _check_end_state(self, events: list[str]) -> None:
        if self.cash >= 220 and self.reputation >= 26:
            self.game_over = True
            self.won = True
            events.append("You built the neighborhood's favorite indie game shop.")
        elif self.cash < 0:
            self.game_over = True
            self.won = False
            events.append("The shop ran out of cash. Try a leaner buying strategy.")


def get_product(product_key: str) -> Product:
    for product in CATALOG:
        if product.key == product_key:
            return product
    raise KeyError(f"Unknown product: {product_key}")


class TinyGameStoreApp:
    def __init__(self, root: tk.Tk, state: GameState | None = None) -> None:
        self.root = root
        self.state = state or GameState(random.Random())
        self.root.title("Tiny Game Store")
        self.root.minsize(760, 520)

        self.style = ttk.Style()
        self.style.configure("Title.TLabel", font=("Avenir", 22, "bold"))
        self.style.configure("Stat.TLabel", font=("Avenir", 14))
        self.style.configure("Product.TButton", padding=(10, 8))

        self.status_var = tk.StringVar()
        self.inventory_var = tk.StringVar()

        self._build_layout()
        self._refresh()

    def _build_layout(self) -> None:
        main = ttk.Frame(self.root, padding=18)
        main.grid(row=0, column=0, sticky="nsew")
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main.columnconfigure(0, weight=2)
        main.columnconfigure(1, weight=3)
        main.rowconfigure(2, weight=1)

        title = ttk.Label(main, text="Tiny Game Store", style="Title.TLabel")
        title.grid(row=0, column=0, columnspan=2, sticky="w")

        stats = ttk.Label(main, textvariable=self.status_var, style="Stat.TLabel")
        stats.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(8, 16))

        stock_frame = ttk.LabelFrame(main, text="Stock Shelf", padding=12)
        stock_frame.grid(row=2, column=0, sticky="nsew", padx=(0, 12))
        stock_frame.columnconfigure(0, weight=1)

        for row, product in enumerate(CATALOG):
            text = (
                f"{product.title}\n"
                f"{product.genre.title()} | buy {product.cost} | sell {product.price}"
            )
            button = ttk.Button(
                stock_frame,
                text=text,
                style="Product.TButton",
                command=lambda key=product.key: self._buy_and_refresh(key),
            )
            button.grid(row=row, column=0, sticky="ew", pady=5)

        self.inventory_label = ttk.Label(
            stock_frame,
            textvariable=self.inventory_var,
            justify="left",
            padding=(0, 12, 0, 0),
        )
        self.inventory_label.grid(row=len(CATALOG), column=0, sticky="ew")

        log_frame = ttk.LabelFrame(main, text="Daily Ledger", padding=12)
        log_frame.grid(row=2, column=1, sticky="nsew")
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)

        self.log_box = tk.Text(
            log_frame,
            height=16,
            wrap="word",
            state="disabled",
            borderwidth=0,
            padx=10,
            pady=10,
        )
        self.log_box.grid(row=0, column=0, sticky="nsew")

        controls = ttk.Frame(main)
        controls.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(16, 0))
        controls.columnconfigure(0, weight=1)

        self.open_button = ttk.Button(
            controls,
            text="Open Store",
            command=self._open_store,
        )
        self.open_button.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        restart = ttk.Button(controls, text="Restart", command=self._restart)
        restart.grid(row=0, column=1, sticky="e")

    def _buy_and_refresh(self, product_key: str) -> None:
        self.state.buy_stock(product_key)
        self._refresh()

    def _open_store(self) -> None:
        self.state.open_store()
        self._refresh()

    def _restart(self) -> None:
        self.state = GameState(random.Random())
        self._refresh()

    def _refresh(self) -> None:
        self.status_var.set(
            f"Day {self.state.day}    Cash: {self.state.cash}    "
            f"Reputation: {self.state.reputation}    Buzz: {self.state.buzz}"
        )
        inventory_lines = ["Inventory:"]
        for product in CATALOG:
            inventory_lines.append(
                f"{product.title}: {self.state.inventory.get(product.key, 0)}"
            )
        self.inventory_var.set("\n".join(inventory_lines))

        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        visible_log = self.state.log[-22:] or [
            "Buy stock, open the store, and build a beloved indie shop."
        ]
        self.log_box.insert("1.0", "\n".join(visible_log))
        self.log_box.configure(state="disabled")

        if self.state.game_over:
            self.open_button.configure(state="disabled")
        else:
            self.open_button.configure(state="normal")


def main() -> None:
    root = tk.Tk()
    TinyGameStoreApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
