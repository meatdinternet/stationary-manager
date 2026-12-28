import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk


BACKGROUND_IMAGE = str(Path(__file__).resolve().with_name("background.png"))
USD_TO_INR = 83.0
STATIONERY = [
    ("Notebook", 3.50),
    ("Ballpoint pen", 0.75),
    ("Pencil", 0.50),
    ("Eraser", 0.40),
    ("Ruler", 1.25),
    ("Highlighter", 1.50),
    ("Stapler", 6.00),
    ("Glue stick", 1.75),
]


class OrderManagementApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Stationery Order Management")
        self.root.geometry("900x680")
        self.root.minsize(720, 650)
        self.currency = "USD"
        self.quantities = {}

        self.style = ttk.Style(root)
        self.style.theme_use("clam")
        self.style.configure("TButton", font=("Segoe UI", 10), padding=(9, 5))

        self.canvas = tk.Canvas(root, highlightthickness=0, background="#e9eef4")
        self.canvas.pack(fill="both", expand=True)
        self.background_photo = None
        self.background_item = None
        self._load_background()
        self.canvas.bind("<Configure>", self._resize_layout)
        self._build_interface()
        self._refresh_order()

    def _load_background(self):
        if not BACKGROUND_IMAGE:
            return

        try:
            source = tk.PhotoImage(file=BACKGROUND_IMAGE)
        except tk.TclError as error:
            messagebox.showerror(
                "Background image error",
                f"Could not load {BACKGROUND_IMAGE!r}:\n{error}",
                parent=self.root,
            )
            return

        scale = max(1, min(source.width() // 900, source.height() // 680))
        self.background_photo = source.subsample(scale, scale)
        self.background_item = self.canvas.create_image(
            0, 0, image=self.background_photo, anchor="center", tags="background"
        )
        self.canvas.tag_lower("background")

    def _build_interface(self):
        text_color = "#17324d"
        title_font = ("Segoe UI", 20, "bold")
        section_font = ("Segoe UI", 13, "bold")
        column_font = ("Segoe UI", 10, "bold")
        row_font = ("Segoe UI", 11)

        self.title_item = self.canvas.create_text(
            0, 0, text="Stationery Orders", fill=text_color,
            font=title_font, anchor="w"
        )
        self.currency_button = ttk.Button(
            self.canvas, text="Switch to INR", command=self._toggle_currency
        )
        self.currency_button_item = self.canvas.create_window(
            0, 0, window=self.currency_button, anchor="center"
        )

        self.canvas.create_text(
            0, 0, text="Available stationery", fill=text_color,
            font=section_font, anchor="w", tags="inventory_heading"
        )
        self.inventory_column_items = [
            self.canvas.create_text(
                0, 0, text=label, fill=text_color, font=column_font, anchor=anchor
            )
            for label, anchor in (
                ("Item", "w"),
                ("Unit price", "e"),
                ("Quantity", "center"),
            )
        ]

        self.quantity_entries = []
        for row_index, (item_name, price_usd) in enumerate(STATIONERY):
            name_item = self.canvas.create_text(
                0, 0, text=item_name, fill=text_color, font=row_font, anchor="w"
            )
            price_item = self.canvas.create_text(
                0, 0, text="", fill=text_color, font=row_font, anchor="e"
            )
            quantity_entry = ttk.Entry(self.canvas, width=8, justify="center")
            entry_window = self.canvas.create_window(
                0, 0, window=quantity_entry, anchor="center"
            )
            add_button = ttk.Button(
                self.canvas,
                text="Add",
                command=lambda name=item_name, entry=quantity_entry: self._add_item(
                    name, entry
                ),
            )
            add_window = self.canvas.create_window(
                0, 0, window=add_button, anchor="center"
            )
            self.quantity_entries.append(
                (
                    item_name,
                    quantity_entry,
                    price_item,
                    price_usd,
                    name_item,
                    entry_window,
                    add_window,
                )
            )

        self.canvas.create_text(
            0, 0, text="Current order", fill=text_color,
            font=section_font, anchor="w", tags="order_heading"
        )
        self.order_column_items = [
            self.canvas.create_text(
                0, 0, text=label, fill=text_color, font=column_font, anchor=anchor
            )
            for label, anchor in (
                ("Item", "w"),
                ("Quantity", "center"),
                ("Unit price", "e"),
                ("Subtotal", "e"),
            )
        ]
        self.order_text_items = []
        self.total_item = self.canvas.create_text(
            0, 0, text="", fill=text_color,
            font=("Segoe UI", 12, "bold"), anchor="w"
        )
        self.clear_button = ttk.Button(
            self.canvas, text="Clear order", command=self._clear_order
        )
        self.clear_button_item = self.canvas.create_window(
            0, 0, window=self.clear_button, anchor="center"
        )

        self._update_prices()

    def _resize_layout(self, event=None):
        width = event.width if event is not None else self.canvas.winfo_width()
        height = event.height if event is not None else self.canvas.winfo_height()
        if self.background_item is not None:
            self.canvas.coords(self.background_item, width / 2, height / 2)

        self.canvas.coords(self.title_item, 36, 38)
        self.canvas.coords(self.currency_button_item, width - 84, 38)
        self.canvas.coords("inventory_heading", 40, 82)
        self.canvas.coords(self.inventory_column_items[0], 40, 108)
        self.canvas.coords(self.inventory_column_items[1], width * 0.58, 108)
        self.canvas.coords(self.inventory_column_items[2], width * 0.72, 108)

        for row_index, row in enumerate(self.quantity_entries):
            _, _, price_item, _, name_item, entry_window, add_window = row
            y = 137 + row_index * 28
            self.canvas.coords(name_item, 40, y)
            self.canvas.coords(price_item, width * 0.58, y)
            self.canvas.coords(entry_window, width * 0.72, y)
            self.canvas.coords(add_window, width * 0.87, y)

        self.canvas.coords("order_heading", 40, 373)
        self.canvas.coords(self.order_column_items[0], 40, 400)
        self.canvas.coords(self.order_column_items[1], width * 0.53, 400)
        self.canvas.coords(self.order_column_items[2], width * 0.77, 400)
        self.canvas.coords(self.order_column_items[3], width - 40, 400)
        for row_index, row_items in enumerate(self.order_text_items):
            y = 428 + row_index * 23
            self.canvas.coords(row_items[0], 40, y)
            self.canvas.coords(row_items[1], width * 0.53, y)
            self.canvas.coords(row_items[2], width * 0.77, y)
            self.canvas.coords(row_items[3], width - 40, y)

        self.canvas.coords(self.total_item, 40, 625)
        self.canvas.coords(self.clear_button_item, width - 82, 625)

    def _format_money(self, amount_usd):
        amount = amount_usd if self.currency == "USD" else amount_usd * USD_TO_INR
        symbol = "$" if self.currency == "USD" else "₹"
        return f"{symbol}{amount:,.2f}"

    def _update_prices(self):
        for _, _, price_item, price_usd, _, _, _ in self.quantity_entries:
            self.canvas.itemconfigure(
                price_item, text=f"{self._format_money(price_usd)} each"
            )
        self._refresh_order()

    def _toggle_currency(self):
        self.currency = "INR" if self.currency == "USD" else "USD"
        next_currency = "INR" if self.currency == "USD" else "USD"
        self.currency_button.configure(text=f"Switch to {next_currency}")
        self._update_prices()

    def _add_item(self, item_name, entry):
        quantity_text = entry.get().strip()
        if not quantity_text.isdigit():
            messagebox.showerror(
                "Invalid quantity",
                "Enter a whole-number quantity using digits only.",
                parent=self.root,
            )
            entry.focus_set()
            return

        try:
            quantity = int(quantity_text)
        except ValueError:
            messagebox.showerror(
                "Invalid quantity",
                "Enter a valid whole-number quantity.",
                parent=self.root,
            )
            entry.focus_set()
            return

        if quantity <= 0:
            messagebox.showerror(
                "Invalid quantity",
                "Quantity must be greater than zero.",
                parent=self.root,
            )
            entry.focus_set()
            return

        self.quantities[item_name] = self.quantities.get(item_name, 0) + quantity
        entry.delete(0, tk.END)
        self._refresh_order()

    def _refresh_order(self):
        for row_items in self.order_text_items:
            for item in row_items:
                self.canvas.delete(item)
        self.order_text_items.clear()

        prices = dict(STATIONERY)
        total_usd = 0.0
        for item_name, quantity in self.quantities.items():
            unit_price = prices[item_name]
            subtotal = unit_price * quantity
            total_usd += subtotal
            self.order_text_items.append(
                [
                    self.canvas.create_text(
                        0, 0, text=item_name, fill="#17324d",
                        font=("Segoe UI", 10), anchor="w"
                    ),
                    self.canvas.create_text(
                        0, 0, text=str(quantity), fill="#17324d",
                        font=("Segoe UI", 10), anchor="center"
                    ),
                    self.canvas.create_text(
                        0, 0, text=self._format_money(unit_price), fill="#17324d",
                        font=("Segoe UI", 10), anchor="e"
                    ),
                    self.canvas.create_text(
                        0, 0, text=self._format_money(subtotal), fill="#17324d",
                        font=("Segoe UI", 10), anchor="e"
                    ),
                ]
            )

        self.canvas.itemconfigure(
            self.total_item, text=f"Order total: {self._format_money(total_usd)}"
        )
        self._resize_layout()

    def _clear_order(self):
        self.quantities.clear()
        self._refresh_order()


if __name__ == "__main__":
    root = tk.Tk()
    OrderManagementApp(root)
    root.mainloop()