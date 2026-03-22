"""
tkinter UI for TD-PackMan.
Provides a standalone window for managing TD project Python packages.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
from pathlib import Path

from . import manager


class PackManUI:
    """Main UI window for TD-PackMan."""

    def __init__(self, project_dir: str = ""):
        self.project_dir = project_dir
        self.root = tk.Tk()
        self.root.title("TD-PackMan")
        self.root.geometry("520x600")
        self.root.minsize(420, 500)
        self.root.configure(bg="#1e1e1e")

        self._style()
        self._build()
        self._refresh_packages()
        self._refresh_env_info()

    def _style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(".", background="#1e1e1e", foreground="#cccccc",
                        fieldbackground="#2d2d2d")
        style.configure("TFrame", background="#1e1e1e")
        style.configure("TLabel", background="#1e1e1e", foreground="#cccccc",
                        font=("Helvetica", 11))
        style.configure("Title.TLabel", background="#1e1e1e", foreground="#ffffff",
                        font=("Helvetica", 14, "bold"))
        style.configure("Section.TLabel", background="#1e1e1e", foreground="#4ec9b0",
                        font=("Helvetica", 11, "bold"))
        style.configure("Status.TLabel", background="#1e1e1e", foreground="#808080",
                        font=("Helvetica", 10))
        style.configure("TButton", background="#3c3c3c", foreground="#cccccc",
                        font=("Helvetica", 10), padding=(10, 5))
        style.map("TButton",
                  background=[("active", "#4e4e4e"), ("pressed", "#5e5e5e")])
        style.configure("Install.TButton", background="#2d6b4f", foreground="#ffffff")
        style.map("Install.TButton",
                  background=[("active", "#3a8a65"), ("pressed", "#4aa875")])
        style.configure("Delete.TButton", background="#6b2d2d", foreground="#ffffff")
        style.map("Delete.TButton",
                  background=[("active", "#8a3a3a"), ("pressed", "#a84a4a")])
        style.configure("Treeview", background="#2d2d2d", foreground="#cccccc",
                        fieldbackground="#2d2d2d", font=("Helvetica", 11),
                        rowheight=28)
        style.configure("Treeview.Heading", background="#3c3c3c",
                        foreground="#ffffff", font=("Helvetica", 10, "bold"))
        style.map("Treeview", background=[("selected", "#264f78")])

    def _build(self):
        main = ttk.Frame(self.root, padding=16)
        main.pack(fill=tk.BOTH, expand=True)

        # Title
        ttk.Label(main, text="TD-PackMan", style="Title.TLabel").pack(anchor=tk.W)
        ttk.Label(main, text="TouchDesigner Python Package Manager",
                  style="Status.TLabel").pack(anchor=tk.W, pady=(0, 12))

        # Project directory
        dir_frame = ttk.Frame(main)
        dir_frame.pack(fill=tk.X, pady=(0, 12))

        ttk.Label(dir_frame, text="Project:", style="Section.TLabel").pack(
            side=tk.LEFT)

        self.dir_var = tk.StringVar(value=self.project_dir or "폴더를 선택하세요")
        dir_label = ttk.Label(dir_frame, textvariable=self.dir_var)
        dir_label.pack(side=tk.LEFT, padx=(8, 0), fill=tk.X, expand=True)

        ttk.Button(dir_frame, text="변경", command=self._browse_dir).pack(
            side=tk.RIGHT)

        # Separator
        ttk.Separator(main, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=8)

        # Install section
        ttk.Label(main, text="패키지 설치", style="Section.TLabel").pack(
            anchor=tk.W, pady=(4, 4))

        install_frame = ttk.Frame(main)
        install_frame.pack(fill=tk.X, pady=(0, 8))

        self.pkg_entry = ttk.Entry(install_frame, font=("Helvetica", 12))
        self.pkg_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=4)
        self.pkg_entry.bind("<Return>", lambda e: self._install())

        ttk.Button(install_frame, text="설치", style="Install.TButton",
                   command=self._install).pack(side=tk.RIGHT, padx=(8, 0))

        # Package list
        ttk.Label(main, text="설치된 패키지", style="Section.TLabel").pack(
            anchor=tk.W, pady=(8, 4))

        tree_frame = ttk.Frame(main)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        self.tree = ttk.Treeview(tree_frame, columns=("name", "version"),
                                 show="headings", selectmode="browse")
        self.tree.heading("name", text="패키지")
        self.tree.heading("version", text="버전")
        self.tree.column("name", width=280)
        self.tree.column("version", width=120)

        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL,
                                  command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Action buttons
        btn_frame = ttk.Frame(main)
        btn_frame.pack(fill=tk.X, pady=(0, 8))

        ttk.Button(btn_frame, text="선택 삭제", style="Delete.TButton",
                   command=self._uninstall).pack(side=tk.LEFT)
        ttk.Button(btn_frame, text="새로고침",
                   command=self._refresh_packages).pack(side=tk.LEFT, padx=(8, 0))
        ttk.Button(btn_frame, text="requirements.txt에서 설치",
                   command=self._install_from_requirements).pack(
                       side=tk.RIGHT)

        # Separator
        ttk.Separator(main, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=8)

        # Environment info
        ttk.Label(main, text="환경 정보", style="Section.TLabel").pack(
            anchor=tk.W, pady=(0, 4))
        self.env_var = tk.StringVar(value="")
        ttk.Label(main, textvariable=self.env_var, style="Status.TLabel",
                  wraplength=480, justify=tk.LEFT).pack(anchor=tk.W)

        # Status bar
        ttk.Separator(main, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=(8, 4))
        self.status_var = tk.StringVar(value="대기 중")
        ttk.Label(main, textvariable=self.status_var,
                  style="Status.TLabel").pack(anchor=tk.W)

    def _browse_dir(self):
        path = filedialog.askdirectory(title="TD 프로젝트 폴더 선택")
        if path:
            self.project_dir = path
            self.dir_var.set(path)
            self._refresh_packages()
            self._refresh_env_info()

    def _set_status(self, msg: str):
        self.status_var.set(msg)
        self.root.update_idletasks()

    def _install(self):
        pkg = self.pkg_entry.get().strip()
        if not pkg:
            return
        if not self.project_dir:
            messagebox.showwarning("경고", "프로젝트 폴더를 먼저 선택하세요.")
            return

        self.pkg_entry.delete(0, tk.END)
        self._set_status(f"'{pkg}' 설치 중...")

        def do_install():
            result = manager.install_package(self.project_dir, pkg)
            self.root.after(0, lambda: self._on_install_done(result))

        threading.Thread(target=do_install, daemon=True).start()

    def _on_install_done(self, result: dict):
        self._set_status(result["message"])
        if result["success"]:
            self._refresh_packages()

    def _uninstall(self):
        selected = self.tree.selection()
        if not selected:
            return

        item = self.tree.item(selected[0])
        pkg_name = item["values"][0]

        if not messagebox.askyesno("확인", f"'{pkg_name}'를 삭제할까요?"):
            return

        self._set_status(f"'{pkg_name}' 삭제 중...")
        result = manager.uninstall_package(self.project_dir, pkg_name)
        self._set_status(result["message"])
        if result["success"]:
            self._refresh_packages()

    def _install_from_requirements(self):
        if not self.project_dir:
            messagebox.showwarning("경고", "프로젝트 폴더를 먼저 선택하세요.")
            return

        req_path = manager.get_requirements_path(self.project_dir)
        if not req_path.exists():
            messagebox.showinfo("안내", "requirements.txt가 없습니다.")
            return

        self._set_status("requirements.txt에서 설치 중...")

        def do_install():
            result = manager.install_from_requirements(self.project_dir)
            self.root.after(0, lambda: self._on_req_install_done(result))

        threading.Thread(target=do_install, daemon=True).start()

    def _on_req_install_done(self, result: dict):
        self._set_status(result["message"])
        if result["success"]:
            self._refresh_packages()

    def _refresh_packages(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        if not self.project_dir:
            return

        packages = manager.list_packages(self.project_dir)
        for pkg in packages:
            self.tree.insert("", tk.END, values=(pkg["name"], pkg["version"]))

        self._set_status(f"{len(packages)}개 패키지 설치됨")

    def _refresh_env_info(self):
        if not self.project_dir:
            self.env_var.set("프로젝트 폴더를 선택하세요")
            return

        info = manager.get_env_info(self.project_dir)
        text = (
            f"TD Python: {info['td_python']}\n"
            f"Python 버전: {info['python_version']}  |  "
            f"OS: {info['platform']}  |  "
            f"패키지: {info['package_count']}개"
        )
        self.env_var.set(text)

    def run(self):
        """Start the UI event loop."""
        self.root.mainloop()


def launch(project_dir: str = ""):
    """Launch the TD-PackMan UI."""
    app = PackManUI(project_dir=project_dir)
    app.run()
