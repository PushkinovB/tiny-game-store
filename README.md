# Tiny Game Store

Tiny Game Store is a small indie shop-management game written in Python with only the standard library. Buy stock, open the shop for the day, and try to build the neighborhood's favorite indie game store before rent drains your cash.

## Run

```bash
python3 game.py
```

The game uses `tkinter`, which is included with most desktop Python installations.

## Test

```bash
python3 -m unittest
```

## How to Play

- Buy games for the shelf with the stock buttons.
- Open the store to simulate a day of customers.
- Matching customer tastes, reputation, and buzz improve sale odds.
- Rent is paid after each day.
- Win by reaching 220 coins and 26 reputation.
- Lose if cash drops below zero.

## Files

- `game.py`: game model and tkinter interface
- `tests/test_game.py`: unit tests for the game simulation
