"""Decorator module."""
import functools
import logging
import streamlit as st
from typing import Callable

logger = logging.getLogger(__name__)

def handle_errors(error_prefix: str):
    """Decorator for consistent error handling."""
    def decorator(func: Callable):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                error_message = f"{error_prefix}: {str(e)}"
                logger.error(error_message, exc_info=True)
                st.error(error_message)
                return None
        return wrapper
    return decorator 