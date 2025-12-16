import tkinter as tk
from tkinter import ttk
from tkinter import filedialog, messagebox, scrolledtext
from pathlib import Path
import spot_and_match as sm


class SpotAndMatchApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Spot and Match Card Generator")
        self.geometry("500x500")

        self.symbols_folder = ""
        self.output_folder = ""

        # Instructions textbox
        self.textbox = scrolledtext.ScrolledText(self, height=10, wrap=tk.WORD)
        self.textbox.insert(
            tk.END,
            "Welcome!\n\n"
            "Instructions:\n"
            "  - Save your symbols in a folder and name them with increasing numbers (i.e., 1.png, 2.png, etc).\n"
            "  - Choose the folder containing the input symbol images.\n"
            "  - Choose an output folder for the generated cards.\n"
            "  - Optionally enable random rotation of symbols.\n"
            "  - Press 'Start Generation' to begin.\n",
        )
        self.textbox.configure(state="disabled")
        self.textbox.pack(fill=tk.BOTH, padx=10, pady=5, expand=True)

        # Folder selection buttons
        self.btn_symbols = tk.Button(
            self, text="Select Symbols Folder", command=self.select_symbols_folder
        )
        self.btn_symbols.pack(pady=2)

        self.btn_output = tk.Button(
            self, text="Select Output Folder", command=self.select_output_folder
        )
        self.btn_output.pack(pady=2)

        # Rotation checkbox
        self.rotate_var = tk.BooleanVar()
        self.rotate_checkbox = tk.Checkbutton(
            self, text="Randomly rotate symbols", variable=self.rotate_var
        )
        self.rotate_checkbox.pack(pady=2)

        # Start button
        self.btn_start = tk.Button(
            self, text="Start Generation", command=self.start_generation
        )
        self.btn_start.pack(pady=5)

        # Progress label and bar
        self.progress_label = tk.Label(self, text="Progress: waiting for start")
        self.progress_label.pack(pady=2)
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            self, variable=self.progress_var, maximum=100
        )
        self.progress_bar.pack(fill=tk.X, padx=10, pady=5)

    def select_symbols_folder(self):
        folder = filedialog.askdirectory(title="Select Symbols Folder")
        if folder:
            self.symbols_folder = folder
            self.append_log(f"\nSelected symbols folder:\n{folder}")

    def select_output_folder(self):
        folder = filedialog.askdirectory(title="Select Output Folder")
        if folder:
            self.output_folder = folder
            self.append_log(f"\nSelected output folder:\n{folder}")

    def start_generation(self):
        if not self.symbols_folder or not self.output_folder:
            messagebox.showwarning("Missing folders", "Please select both folders.")
            return

        rotate = self.rotate_var.get()
        symbols_path = Path(self.symbols_folder)
        output_path = Path(self.output_folder)

        symbols = sm.load_symbols(symbols_folder=symbols_path)
        cards = sm.get_cards(num_symbols=len(symbols))
        self.append_log(
            f"\nStarting generation of {len(cards)} cards...\nRotate symbols: {rotate}"
        )

        sm.generate_cards(
            symbols=symbols,
            cards=cards,
            output_folder=output_path,
            progress=self.update_progress,
            rotate=rotate,
        )

        self.append_log(f"\nGenerated {len(cards)} cards.\n")
        self.reset_progress()

    def update_progress(self, current, total):
        pct = int((current / total) * 100) if total > 0 else 0
        self.progress_var.set(pct)
        self.progress_label.config(text=f"Progress: {current}/{total} images generated")
        self.update()
        self.update_idletasks()

    def reset_progress(self):
        self.progress_var.set(0)
        self.progress_label.config(text="Progress: waiting for start")

    def append_log(self, text):
        self.textbox.configure(state="normal")
        self.textbox.insert(tk.END, text)
        self.textbox.see(tk.END)
        self.textbox.configure(state="disabled")


def main() -> None:
    app = SpotAndMatchApp()
    app.mainloop()


if __name__ == "__main__":
    main()
