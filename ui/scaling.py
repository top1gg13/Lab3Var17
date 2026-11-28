from tkinter import Canvas, Frame, font


# Перебирает виджет и все его дочерние элементы.
def screen_widgets(widget):
    yield widget
    for child in widget.winfo_children():
        yield from screen_widgets(child)


# Подготавливает пропорциональное масштабирование экрана.
def scale_screen(frame, content_width=None):
    window = frame.winfo_toplevel()
    window.update_idletasks()

    width = frame.winfo_reqwidth()
    height = frame.winfo_reqheight()
    if content_width is not None:
        content_width = max(width, content_width)
    fonts = {}
    layouts = []

    # Считывает исходные отступы в пикселях.
    def read_padding(widget, layout):
        padding = {}
        for name in ("padx", "pady", "ipadx", "ipady"):
            parts = layout[name]
            if not isinstance(parts, tuple):
                parts = widget.tk.splitlist(str(parts))
            padding[name] = tuple(map(widget.winfo_pixels, parts))
        return padding

    for widget in screen_widgets(frame):
        keys = widget.keys()
        if "font" in keys:
            name = str(widget.cget("font"))
            if name not in fonts:
                scaled_font = font.Font(root=window, font=name)
                fonts[name] = (scaled_font, int(scaled_font.cget("size")))
            widget.config(font=fonts[name][0])

        pixel_options = ("padx", "pady", "borderwidth", "highlightthickness", "wraplength")
        fixed_frame = isinstance(widget, Frame) and not widget.pack_propagate()
        if isinstance(widget, Canvas) or fixed_frame:
            pixel_options += ("width", "height")
        options = {
            name: widget.winfo_pixels(widget.cget(name))
            for name in pixel_options
            if name in keys and widget.cget(name)
        }
        if widget.winfo_manager() == "grid":
            configure_layout = widget.grid_configure
            padding = read_padding(widget, widget.grid_info())
        else:
            configure_layout = widget.pack_configure
            padding = read_padding(widget, widget.pack_info())
        layouts.append((widget, options, configure_layout, padding))

    horizontal, vertical = (
        parts[0] + parts[-1]
        for parts in (layouts[0][3]["padx"], layouts[0][3]["pady"])
    )
    base_width = max(600, width + horizontal + 20)
    base_height = max(700, height + vertical + 20)
    current_scale = None

    # Пересчитывает размеры элементов по размеру окна.
    def resize(event=None):
        nonlocal current_scale
        if event is not None and event.widget is not window:
            return

        available_width = window.winfo_width()
        available_height = window.winfo_height()
        scale = round(min(available_width / base_width, available_height / base_height), 2)

        if scale != current_scale:
            current_scale = scale
            for scaled_font, size in fonts.values():
                magnitude = max(1, round(abs(size) * scale))
                scaled_font.config(size=magnitude if size > 0 else -magnitude)
            for widget, options, configure_layout, padding in layouts:
                if options:
                    widget.config(**{
                        name: round(value * scale) for name, value in options.items()
                    })
                configure_layout(**{
                    name: tuple(round(part * scale) for part in values)
                    for name, values in padding.items()
                })

        if content_width is not None:
            # Keep wide windows from stretching the menu buttons independently.
            scaled_width = round(content_width * scale)
            frame.pack_configure(padx=max(0, (available_width - scaled_width) // 2))

    binding = window.bind("<Configure>", resize, add="+")
    frame.bind("<Destroy>", lambda event: window.unbind("<Configure>", binding), add="+")
    resize()
