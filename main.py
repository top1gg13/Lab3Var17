import tkinter as tk

from ui.screens import create_window_menu, show_menu


# Создаёт главное окно и запускает обработку событий.
def main():
    window = tk.Tk()

    window.title("Судоку")
    window.geometry("600x700")
    window.resizable(True, True)

    window.minsize(520, 620)
    create_window_menu(window)
    show_menu(window)
    
    window.mainloop()


if __name__ == "__main__":
    main()
