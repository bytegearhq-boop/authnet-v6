"""
Inferno Bot - Hidaya Gateway Version
A Telegram bot for checking card validity through hidaya.org donation gateway
"""

__version__ = "1.0.0"
__author__ = "MR.BOND"
__description__ = "Telegram bot for card checking via Hidaya Foundation gateway"

from .hidaya_module import HidayaGateway, process_hidaya_card
from .hidaya_gate import register_hidaya_handler

__all__ = [
    'HidayaGateway',
    'process_hidaya_card',
    'register_hidaya_handler'
]
