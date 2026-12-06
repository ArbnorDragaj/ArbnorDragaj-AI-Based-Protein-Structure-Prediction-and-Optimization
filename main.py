"""Nis aplikacionin nga rrënja e projektit: python main.py."""
import tkinter as tk
from aplikacioni.main import Aplikacioni

if __name__ == '__main__':
    root = tk.Tk()
    Aplikacioni(root)
    root.mainloop()
