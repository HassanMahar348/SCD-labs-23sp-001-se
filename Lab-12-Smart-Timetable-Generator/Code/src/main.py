
import tkinter as tk

from src.gui import TimetableGUI


def main():

    root = tk.Tk()

    app = TimetableGUI(root)

    root.mainloop()


if __name__ == "__main__":
    main()
