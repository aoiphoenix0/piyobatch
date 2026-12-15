"""Beginner-friendly GUI built on tkinter (Python standard library).

No extra dependencies: enter a theme, pick genre / aspect / language,
press Generate. Progress is shown in the log area; generation runs on a
background thread so the window stays responsive.
"""
from __future__ import annotations

import threading

from .config import Config
from .models import Genre
from .pipeline import JobRequest, Pipeline
from .templates import list_templates

GENRE_LABELS = {
    "kids_education": "子供向け知育 / Kids education",
    "ranking": "ランキング / Ranking",
    "trivia": "雑学 / Trivia",
    "game": "ゲーム解説 / Game guide",
    "product": "商品紹介 / Product intro",
    "japan_culture": "日本文化紹介 / Japan culture",
    "news": "ニュース解説 / News explainer",
}


def main(config: Config | None = None) -> None:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    config = config or Config()
    root = tk.Tk()
    root.title("PiyoBatch - AI動画自動生成")
    root.geometry("640x560")
    root.minsize(520, 460)

    frame = ttk.Frame(root, padding=16)
    frame.pack(fill="both", expand=True)
    frame.columnconfigure(1, weight=1)

    ttk.Label(frame, text="テーマ / Theme").grid(row=0, column=0, sticky="w", pady=4)
    theme_var = tk.StringVar()
    ttk.Entry(frame, textvariable=theme_var).grid(row=0, column=1, sticky="ew", pady=4)

    ttk.Label(frame, text="ジャンル / Genre").grid(row=1, column=0, sticky="w", pady=4)
    genre_var = tk.StringVar(value=GENRE_LABELS["trivia"])
    ttk.Combobox(frame, textvariable=genre_var, state="readonly",
                 values=list(GENRE_LABELS.values())).grid(row=1, column=1, sticky="ew", pady=4)

    ttk.Label(frame, text="言語 / Language").grid(row=2, column=0, sticky="w", pady=4)
    lang_var = tk.StringVar(value="ja")
    ttk.Combobox(frame, textvariable=lang_var, state="readonly",
                 values=["ja", "en"]).grid(row=2, column=1, sticky="ew", pady=4)

    ttk.Label(frame, text="画面比 / Aspect").grid(row=3, column=0, sticky="w", pady=4)
    aspect_var = tk.StringVar(value="9:16")
    ttk.Combobox(frame, textvariable=aspect_var, state="readonly",
                 values=["9:16", "16:9", "1:1"]).grid(row=3, column=1, sticky="ew", pady=4)

    ttk.Label(frame, text="テンプレート / Template").grid(row=4, column=0, sticky="w", pady=4)
    template_var = tk.StringVar(value="default")
    ttk.Combobox(frame, textvariable=template_var, state="readonly",
                 values=sorted(list_templates("templates"))).grid(
                     row=4, column=1, sticky="ew", pady=4)

    ttk.Label(frame, text="BGM (任意 / optional)").grid(row=5, column=0, sticky="w", pady=4)
    bgm_var = tk.StringVar()
    bgm_row = ttk.Frame(frame)
    bgm_row.grid(row=5, column=1, sticky="ew", pady=4)
    bgm_row.columnconfigure(0, weight=1)
    ttk.Entry(bgm_row, textvariable=bgm_var).grid(row=0, column=0, sticky="ew")
    ttk.Button(bgm_row, text="選択",
               command=lambda: bgm_var.set(
                   filedialog.askopenfilename(
                       filetypes=[("Audio", "*.mp3 *.wav *.m4a *.ogg")]) or bgm_var.get())
               ).grid(row=0, column=1, padx=(6, 0))

    ttk.Label(frame, text="出力先 / Output").grid(row=6, column=0, sticky="w", pady=4)
    out_var = tk.StringVar(value=config.output_dir)
    out_row = ttk.Frame(frame)
    out_row.grid(row=6, column=1, sticky="ew", pady=4)
    out_row.columnconfigure(0, weight=1)
    ttk.Entry(out_row, textvariable=out_var).grid(row=0, column=0, sticky="ew")
    ttk.Button(out_row, text="選択",
               command=lambda: out_var.set(
                   filedialog.askdirectory() or out_var.get())
               ).grid(row=0, column=1, padx=(6, 0))

    # Audio finishing toggles (all default on).
    audio_row = ttk.Frame(frame)
    audio_row.grid(row=7, column=0, columnspan=2, sticky="w", pady=(8, 0))
    sfx_var = tk.BooleanVar(value=config.sfx_enabled)
    ducking_var = tk.BooleanVar(value=config.bgm_ducking)
    loudnorm_var = tk.BooleanVar(value=config.loudnorm)
    karaoke_var = tk.BooleanVar(value=config.karaoke_subtitles)
    for var, label in [
        (sfx_var, "効果音 / SFX"),
        (ducking_var, "BGMダッキング / Ducking"),
        (loudnorm_var, "音量正規化 / Loudnorm"),
        (karaoke_var, "カラオケ字幕 / Karaoke"),
    ]:
        ttk.Checkbutton(audio_row, text=label, variable=var).pack(
            side="left", padx=(0, 12))

    log = tk.Text(frame, height=12, state="disabled")
    log.grid(row=9, column=0, columnspan=2, sticky="nsew", pady=(10, 0))
    frame.rowconfigure(9, weight=1)

    def write_log(message: str) -> None:
        def _append():
            log.configure(state="normal")
            log.insert("end", message + "\n")
            log.see("end")
            log.configure(state="disabled")
        root.after(0, _append)

    generate_btn = ttk.Button(frame, text="動画を生成 / Generate")
    generate_btn.grid(row=8, column=0, columnspan=2, pady=(12, 0), sticky="ew")

    def on_generate() -> None:
        theme = theme_var.get().strip()
        if not theme:
            messagebox.showwarning("PiyoBatch", "テーマを入力してください / Please enter a theme")
            return
        genre_value = next(k for k, v in GENRE_LABELS.items() if v == genre_var.get())
        cfg = Config.load()
        cfg.output_dir = out_var.get() or cfg.output_dir
        cfg.sfx_enabled = sfx_var.get()
        cfg.bgm_ducking = ducking_var.get()
        cfg.loudnorm = loudnorm_var.get()
        cfg.karaoke_subtitles = karaoke_var.get()
        request = JobRequest(
            theme=theme,
            genre=Genre.from_str(genre_value),
            language=lang_var.get(),
            aspect=aspect_var.get(),
            template=template_var.get(),
            bgm_path=bgm_var.get() or None,
        )
        generate_btn.configure(state="disabled")

        def work() -> None:
            try:
                result = Pipeline(cfg).run(request, log=write_log)
                write_log(f"完了 / Done: {result.video_path}")
                root.after(0, lambda: messagebox.showinfo(
                    "PiyoBatch", f"生成完了！\n{result.video_path}"))
            except Exception as exc:
                write_log(f"エラー / Error: {exc}")
                root.after(0, lambda: messagebox.showerror("PiyoBatch", str(exc)))
            finally:
                root.after(0, lambda: generate_btn.configure(state="normal"))

        threading.Thread(target=work, daemon=True).start()

    generate_btn.configure(command=on_generate)
    write_log("テーマを入力して「動画を生成」を押してください。")
    write_log("Ollama / VOICEVOX が無くても自動でフォールバックして生成できます。")
    root.mainloop()


if __name__ == "__main__":
    main()
