"""HEIC to JPEG: small window. Files/folders come from the command line
(drag onto the .exe, or Explorer "Send to") or from the buttons."""

import queue
import sys
import threading
import tkinter as tk
from tkinter import filedialog, scrolledtext

from convert import EXTENSIONS, collect, convert_file


class App:
    def __init__(self, root, paths):
        self.root = root
        self.events = queue.Queue()
        root.title("HEIC to JPEG")
        root.geometry("640x400")

        bar = tk.Frame(root)
        bar.pack(fill="x", padx=8, pady=8)
        self.buttons = [
            tk.Button(bar, text="Choose photos…", command=self.pick_files),
            tk.Button(bar, text="Choose folder…", command=self.pick_folder),
        ]
        for b in self.buttons:
            b.pack(side="left", padx=(0, 8))
        self.status = tk.Label(bar, anchor="w")
        self.status.pack(side="left", fill="x", expand=True)

        self.log = scrolledtext.ScrolledText(root, state="disabled", height=20)
        self.log.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        if paths:
            self.start(paths)
        else:
            self.write("Choose photos or a folder. JPEGs go into a 'jpeg' subfolder next to the originals.")

    def write(self, line):
        self.log.configure(state="normal")
        self.log.insert("end", line + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def pick_files(self):
        types = [("HEIC photos", " ".join("*" + e for e in sorted(EXTENSIONS)))]
        paths = filedialog.askopenfilenames(title="Choose photos", filetypes=types)
        if paths:
            self.start(paths)

    def pick_folder(self):
        path = filedialog.askdirectory(title="Choose folder")
        if path:
            self.start([path])

    def start(self, paths):
        files = collect(paths)
        if not files:
            self.write("No .heic/.heif files found.")
            return
        for b in self.buttons:
            b.configure(state="disabled")
        threading.Thread(target=self.work, args=(files,), daemon=True).start()
        self.poll()

    def work(self, files):
        counts = {"converted": 0, "skipped": 0, "failed": 0}
        for i, f in enumerate(files, 1):
            try:
                status, dst = convert_file(f)
                line = f"{status}: {f.name} -> {dst}"
            except Exception as e:  # keep going with the other files
                status, line = "failed", f"FAILED: {f} ({e})"
            counts[status] += 1
            self.events.put((f"{i}/{len(files)}", line))
        self.events.put(("Done: " + ", ".join(f"{v} {k}" for k, v in counts.items()), None))

    def poll(self):
        try:
            while True:
                status, line = self.events.get_nowait()
                self.status.configure(text=status)
                if line is None:
                    for b in self.buttons:
                        b.configure(state="normal")
                    return
                self.write(line)
        except queue.Empty:
            pass
        self.root.after(100, self.poll)


def main():
    root = tk.Tk()
    App(root, sys.argv[1:])
    root.mainloop()


if __name__ == "__main__":
    main()
