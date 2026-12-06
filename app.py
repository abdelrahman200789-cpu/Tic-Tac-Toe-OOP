
import random
from abc import ABC, abstractmethod

import streamlit as st


# ---------- OOP CLASSES ----------

class Board:
    """Keeps the board data private and controls all board changes."""

    def __init__(self):
        self.__cells = [""] * 9

    def get_cells(self):
        return self.__cells.copy()

    def available_moves(self):
        return [i for i, value in enumerate(self.__cells) if value == ""]

    def place_mark(self, position, symbol):
        if position not in self.available_moves():
            return False
        self.__cells[position] = symbol
        return True

    def winner(self):
        lines = [
            (0, 1, 2), (3, 4, 5), (6, 7, 8),
            (0, 3, 6), (1, 4, 7), (2, 5, 8),
            (0, 4, 8), (2, 4, 6),
        ]
        for a, b, c in lines:
            if self.__cells[a] and self.__cells[a] == self.__cells[b] == self.__cells[c]:
                return self.__cells[a]
        return None

    def is_full(self):
        return len(self.available_moves()) == 0

    def reset(self):
        self.__cells = [""] * 9


class Player(ABC):
    """Abstract parent class for human and computer players."""

    def __init__(self, name, symbol):
        self.name = name
        self.__symbol = symbol

    @property
    def symbol(self):
        return self.__symbol

    @abstractmethod
    def choose_move(self, board):
        pass


class HumanPlayer(Player):
    """The human chooses a position by clicking the Streamlit board."""

    def choose_move(self, board, position):
        return position if position in board.available_moves() else None


class Strategy(ABC):
    """Abstract interface for computer strategies."""

    @abstractmethod
    def choose_move(self, board, symbol):
        pass


class RandomStrategy(Strategy):
    def choose_move(self, board, symbol):
        return random.choice(board.available_moves())


class MediumStrategy(Strategy):
    def choose_move(self, board, symbol):
        moves = board.available_moves()
        opponent = "O" if symbol == "X" else "X"

        for move in moves:
            if self._is_winning_move(board, move, symbol):
                return move

        for move in moves:
            if self._is_winning_move(board, move, opponent):
                return move

        return random.choice(moves)

    @staticmethod
    def _is_winning_move(board, move, symbol):
        cells = board.get_cells()
        cells[move] = symbol

        lines = [
            (0, 1, 2), (3, 4, 5), (6, 7, 8),
            (0, 3, 6), (1, 4, 7), (2, 5, 8),
            (0, 4, 8), (2, 4, 6),
        ]

        return any(
            cells[a] == cells[b] == cells[c] == symbol
            for a, b, c in lines
        )


class MinimaxStrategy(Strategy):
    def choose_move(self, board, symbol):
        cells = board.get_cells()
        best_score = float("-inf")
        best_move = board.available_moves()[0]

        for move in board.available_moves():
            cells[move] = symbol
            score = self._minimax(cells, False, symbol)
            cells[move] = ""

            if score > best_score:
                best_score = score
                best_move = move

        return best_move

    def _minimax(self, cells, maximizing, computer_symbol):
        winner = self._winner(cells)

        if winner == computer_symbol:
            return 1

        if winner is not None:
            return -1

        if all(cells):
            return 0

        human_symbol = "O" if computer_symbol == "X" else "X"
        symbol = computer_symbol if maximizing else human_symbol
        scores = []

        for move in range(9):
            if cells[move] == "":
                cells[move] = symbol
                scores.append(
                    self._minimax(cells, not maximizing, computer_symbol)
                )
                cells[move] = ""

        return max(scores) if maximizing else min(scores)

    @staticmethod
    def _winner(cells):
        lines = [
            (0, 1, 2), (3, 4, 5), (6, 7, 8),
            (0, 3, 6), (1, 4, 7), (2, 5, 8),
            (0, 4, 8), (2, 4, 6),
        ]

        for a, b, c in lines:
            if cells[a] and cells[a] == cells[b] == cells[c]:
                return cells[a]

        return None


class ComputerPlayer(Player):
    def __init__(self, name, symbol, strategy):
        super().__init__(name, symbol)
        self.strategy = strategy

    def choose_move(self, board):
        return self.strategy.choose_move(board, self.symbol)


class Game:
    """Manages players, turns, board state, and scores."""

    def __init__(self, player_x, player_o, starting_symbol="X"):
        self.board = Board()
        self.players = {"X": player_x, "O": player_o}
        self.current_symbol = starting_symbol
        self.scores = {"X": 0, "O": 0, "Draws": 0}
        self.round_over = False
        self.message = ""

    def play_move(self, position):
        if self.round_over:
            return

        player = self.players[self.current_symbol]

        if not isinstance(player, HumanPlayer):
            return

        move = player.choose_move(self.board, position)

        if move is None or not self.board.place_mark(move, self.current_symbol):
            return

        self._check_round_result()

        if not self.round_over:
            self.current_symbol = (
                "O" if self.current_symbol == "X" else "X"
            )

            # Automatically play the computer's turn.
            if isinstance(
                self.players[self.current_symbol], ComputerPlayer
            ):
                self.play_computer_turn()

    def play_computer_turn(self):
        if self.round_over:
            return

        player = self.players[self.current_symbol]

        if isinstance(player, ComputerPlayer):
            move = player.choose_move(self.board)

            if move is not None:
                self.board.place_mark(move, self.current_symbol)

            self._check_round_result()

            if not self.round_over:
                self.current_symbol = (
                    "O" if self.current_symbol == "X" else "X"
                )

    def _check_round_result(self):
        winner = self.board.winner()

        if winner:
            self.scores[winner] += 1
            self.message = f"Player {winner} wins!"
            self.round_over = True

        elif self.board.is_full():
            self.scores["Draws"] += 1
            self.message = "The round is a draw!"
            self.round_over = True

    def new_round(self, starting_symbol=None):
        self.board.reset()
        self.current_symbol = starting_symbol or self.current_symbol
        self.round_over = False
        self.message = ""

    def reset_scores(self):
        self.scores = {"X": 0, "O": 0, "Draws": 0}
        self.new_round()


# ---------- STREAMLIT INTERFACE ----------

st.set_page_config(
    page_title="Tic-Tac-Toe",
    page_icon="⭕",
    layout="centered"
)

st.title("⭕ Tic-Tac-Toe")
st.caption("Object-Oriented Programming Course Project")

# Make the nine game squares larger without changing the other buttons.
st.markdown(
    """
    <style>
    .st-key-game_board button {
        min-height: 115px;
        height: 115px;
        font-size: 54px !important;
        font-weight: 800 !important;
        border: 2px solid #64748b;
    }
    .st-key-game_board button p {
        font-size: 54px !important;
        font-weight: 800 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def create_game(mode, human_symbol, difficulty, starting_symbol):
    if mode == "Player vs Player":
        player_x = HumanPlayer("Player X", "X")
        player_o = HumanPlayer("Player O", "O")

    else:
        computer_symbol = "O" if human_symbol == "X" else "X"

        strategies = {
            "Easy": RandomStrategy(),
            "Medium": MediumStrategy(),
            "Hard": MinimaxStrategy(),
        }

        human = HumanPlayer("You", human_symbol)

        computer = ComputerPlayer(
            "Computer",
            computer_symbol,
            strategies[difficulty]
        )

        player_x = human if human_symbol == "X" else computer
        player_o = human if human_symbol == "O" else computer

    return Game(player_x, player_o, starting_symbol)


if "game" not in st.session_state:
    st.session_state.game = create_game(
        "Player vs Player", "X", "Easy", "X"
    )
    st.session_state.settings = (
        "Player vs Player", "X", "Easy", "X"
    )
    st.session_state.mode = "Player vs Player"


with st.sidebar:
    st.header("Game Settings")

    mode = st.selectbox(
        "Game mode",
        ["Player vs Player", "Player vs Computer"]
    )

    st.session_state.mode = mode

    human_symbol = "X"
    difficulty = "Easy"

    if mode == "Player vs Computer":
        human_symbol = st.selectbox(
            "Your symbol",
            ["X", "O"]
        )

        difficulty = st.selectbox(
            "Computer difficulty",
            ["Easy", "Medium", "Hard"]
        )

    starting_symbol = st.selectbox(
        "Who plays first?",
        ["X", "O"]
    )

    if st.button("Apply Settings", use_container_width=True):
        settings = (
            mode,
            human_symbol,
            difficulty,
            starting_symbol
        )

        new_game = create_game(*settings)

        # If the computer starts first, make its opening move.
        if isinstance(
            new_game.players[new_game.current_symbol],
            ComputerPlayer
        ):
            new_game.play_computer_turn()

        st.session_state.game = new_game
        st.session_state.settings = settings
        st.session_state.mode = mode

        st.rerun()


game = st.session_state.game


# Scoreboard
x_col, o_col, draw_col = st.columns(3)

x_col.metric("X Wins", game.scores["X"])
o_col.metric("O Wins", game.scores["O"])
draw_col.metric("Draws", game.scores["Draws"])


# Display current turn
if game.round_over:
    st.success(game.message)

else:
    current_player = game.players[game.current_symbol]

    if isinstance(current_player, ComputerPlayer):
        st.info(f"Computer is thinking... ( {current_player.symbol} )")

    elif st.session_state.mode == "Player vs Computer":
        st.info(f"Your turn ( {current_player.symbol} )")

    else:
        st.info(f"Player {game.current_symbol}'s turn")


# Game board
cells = game.board.get_cells()

with st.container(key="game_board"):
    for row in range(3):
        columns = st.columns(3)

        for col in range(3):
            index = row * 3 + col
            label = cells[index] if cells[index] else " "

            current_player = game.players[game.current_symbol]

            disabled = (
                game.round_over
                or cells[index] != ""
                or isinstance(current_player, ComputerPlayer)
            )

            if columns[col].button(
                label,
                key=f"square_{index}",
                use_container_width=True,
                disabled=disabled,
            ):
                game.play_move(index)
                st.rerun()


# Game controls
new_col, reset_col = st.columns(2)

if new_col.button("New Round", use_container_width=True):
    game.new_round(st.session_state.settings[3])

    # If the computer is supposed to start the new round, let it play.
    if isinstance(
        game.players[game.current_symbol],
        ComputerPlayer
    ):
        game.play_computer_turn()

    st.rerun()


if reset_col.button("Reset Scores", use_container_width=True):
    game.reset_scores()

    if isinstance(
        game.players[game.current_symbol],
        ComputerPlayer
    ):
        game.play_computer_turn()

    st.rerun()


st.divider()

st.subheader("How to Play")

st.write(
    "Choose a game mode in the sidebar. Click an empty square to place "
    "your mark. Make a horizontal, vertical, or diagonal line of three "
    "marks to win."
)

st.caption("Hard difficulty uses the Minimax algorithm.")
