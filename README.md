# Tic-Tac-Toe (X-O) – Streamlit OOP Project

A Tic-Tac-Toe game built with Python and Streamlit for the Object-Oriented Programming course.

## Features

- Player vs Player.
- Player vs Computer.
- Choose X or O and choose who starts.
- Easy: random computer moves.
- Medium: computer wins if possible or blocks the player's winning move.
- Hard: computer uses Minimax and cannot be beaten when it plays correctly.
- Win and draw detection.
- Score tracking, New Round, and Reset Scores.

## Requirements

- Python 3.8 or newer.
- Install the package listed in `requirements.txt`.

## Create a virtual environment and install the requirements

### Windows

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
streamlit run app.py
```

## Project files

- `app.py`: all game logic, OOP classes, and Streamlit interface in one Python file.
- `requirements.txt`: required package.
- `README.md`: project description and instructions.

## OOP concepts

- **Abstraction:** `Player` and `Strategy` are abstract classes.
- **Inheritance:** `HumanPlayer` and `ComputerPlayer` inherit from `Player`. The three strategy classes inherit from `Strategy`.
- **Polymorphism:** the `Game` class works with different player objects through their shared `choose_move()` method. Computer strategies also share the same method name but implement different behavior.
- **Encapsulation:** `Board` stores its cells in the private attribute `__cells` and allows access through methods. `Player` stores its symbol in the private attribute `__symbol`.

## Main classes

| Class | Responsibility |
|---|---|
| `Board` | Stores the grid, validates moves, and checks wins and draws. |
| `Player` | Abstract parent class for players. |
| `HumanPlayer` | Represents a human player. |
| `ComputerPlayer` | Represents the computer player and uses a strategy. |
| `Strategy` | Abstract parent class for computer strategies. |
| `RandomStrategy` | Selects a random available move. |
| `MediumStrategy` | Wins or blocks when possible. |
| `MinimaxStrategy` | Searches possible moves using Minimax. |
| `Game` | Controls the board, turns, and scores. |
