"""Learn It - an Italian vocabulary trainer (entry point)."""
import sys


def main() -> int:
    try:
        import customtkinter  # noqa: F401
        import matplotlib  # noqa: F401
    except ModuleNotFoundError as exc:
        print(f"Missing dependency: {exc.name}\nInstall everything with:  pip install -r requirements.txt")
        return 1

    from database.database import DatabaseError
    from ui.app import LearnItApp

    try:
        app = LearnItApp()
    except DatabaseError as exc:
        from tkinter import Tk, messagebox
        root = Tk()
        root.withdraw()
        messagebox.showerror("Learn It", f"The database could not be opened.\n\n{exc}")
        return 1
    app.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
