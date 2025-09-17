"""
Ludo Game Package

This package contains all the modules necessary for the AI-powered Ludo game.
"""

# Version information
__version__ = '0.1.0'

# Import key classes to make them available directly from the package
from src.game_state import GameState
from src.board import Board
from src.piece import Piece
from src.player import Player
from src.rules import Rules
from src.ai import LudoAI

# Define what should be available when using "from ludo_game import *"
__all__ = ['GameState', 'Board', 'Piece', 'Player', 'Rules', 'LudoAI']