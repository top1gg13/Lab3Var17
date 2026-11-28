import tkinter as tk

from ui import ACCENT_BLUE


# Открывает окно сообщения по центру игры.
def show_message(parent, title, message, button_text, on_close):
    dialog = tk.Toplevel(parent)
    dialog.withdraw()
    dialog.title(title)
    dialog.transient(parent)
    dialog.resizable(False, False)
    dialog.config(bg="#F4F1E9")

    # Закрывает диалог и выполняет действие после него.
    def close(event=None):
        dialog.destroy()
        on_close()
        return "break"

    content = tk.Frame(dialog, bg="#F4F1E9", padx=24, pady=18)
    content.pack(fill="both")
    tk.Label(
        content, text=title, font=("Arial", 19, "bold"),
        bg="#F4F1E9", fg="#202B49",
    ).pack(pady=(0, 9))
    tk.Label(
        content, text=message, font=("Arial", 12),
        bg="#F4F1E9", fg="#202B49", wraplength=320, justify="center",
    ).pack(pady=(0, 15))
    button = tk.Button(
        content, text=button_text, command=close,
        font=("Arial", 12, "bold"), padx=12, pady=5, relief="flat",
        bg=ACCENT_BLUE, fg="#FFFFFF", activebackground="#263FC0",
        activeforeground="#FFFFFF",
    )
    button.pack()
    dialog.protocol("WM_DELETE_WINDOW", close)
    dialog.bind("<Return>", close)
    dialog.bind("<Escape>", close)

    dialog.update_idletasks()
    width, height = dialog.winfo_reqwidth(), dialog.winfo_reqheight()
    x = parent.winfo_rootx() + (parent.winfo_width() - width) // 2
    y = parent.winfo_rooty() + (parent.winfo_height() - height) // 2
    dialog.geometry(f"{width}x{height}+{x}+{y}")
    dialog.deiconify()
    dialog.update_idletasks()
    dialog.grab_set()
    button.focus_set()
    return dialog
