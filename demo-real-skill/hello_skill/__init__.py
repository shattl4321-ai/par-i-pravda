"""Демо-скилл для Claude Code."""

from .tools import get_weather, hello_command

def register(skill):
    """Регистрация инструментов и команд при установке скилла."""
    skill.add_tool(get_weather)
    skill.add_command("hello", hello_command)
