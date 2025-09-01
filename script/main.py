import tkinter as tk
from tkinter import ttk, messagebox


width = 720
height = 640


class random_params:
    def __init__(self, pokemon_count, in_game, legendary_count, sub_legendary_count, zoku600_count, mythical_count, region_form, form_change):
        self.pokemon_count = pokemon_count
        self.in_game = in_game
        self.legendary_count = legendary_count
        self.sub_legendary_count = sub_legendary_count
        self.zoku600_count = zoku600_count
        self.mythical_count = mythical_count
        self.region_form = region_form
        self.form_change = form_change


def _values_range(start, end):
    return [str(i) for i in range(start, end + 1)]


def main():
    root = tk.Tk()
    root.title("Pokemon Battle Tool - 抽選")
    root.geometry(f"{width}x{height}")

    # ---------- 入力エリア ----------
    frm_inputs = ttk.Frame(root, padding=12)
    frm_inputs.pack(side=tk.TOP, fill=tk.X)

    # 行0: ポケモン数（1-30）
    ttk.Label(frm_inputs, text="ポケモン数").grid(row=0, column=0, sticky=tk.W, padx=4, pady=4)
    cbo_pokemon_count = ttk.Combobox(frm_inputs, width=8, state="readonly")
    cbo_pokemon_count["values"] = _values_range(1, 30)
    cbo_pokemon_count.set("6")
    cbo_pokemon_count.grid(row=0, column=1, sticky=tk.W, padx=4, pady=4)

    # 行1: 伝説（0-10）
    ttk.Label(frm_inputs, text="伝説ポケモン数").grid(row=1, column=0, sticky=tk.W, padx=4, pady=4)
    cbo_legendary = ttk.Combobox(frm_inputs, width=8, state="readonly")
    cbo_legendary["values"] = _values_range(0, 10)
    cbo_legendary.set("0")
    cbo_legendary.grid(row=1, column=1, sticky=tk.W, padx=4, pady=4)

    # 行2: 幻（0-10）
    ttk.Label(frm_inputs, text="幻ポケモン数").grid(row=2, column=0, sticky=tk.W, padx=4, pady=4)
    cbo_mythical = ttk.Combobox(frm_inputs, width=8, state="readonly")
    cbo_mythical["values"] = _values_range(0, 10)
    cbo_mythical.set("0")
    cbo_mythical.grid(row=2, column=1, sticky=tk.W, padx=4, pady=4)

    # 行3: 準伝説（0-10, 区別しない=99）
    ttk.Label(frm_inputs, text="準伝説ポケモン数").grid(row=3, column=0, sticky=tk.W, padx=4, pady=4)
    cbo_sub_legendary = ttk.Combobox(frm_inputs, width=20, state="readonly")
    sub_values = ["通常ポケモンと区別しない"] + _values_range(0, 10)
    cbo_sub_legendary["values"] = sub_values
    cbo_sub_legendary.set("通常ポケモンと区別しない")
    cbo_sub_legendary.grid(row=3, column=1, sticky=tk.W, padx=4, pady=4)

    # 行4: 600族（0-10, 区別しない=99）
    ttk.Label(frm_inputs, text="600族ポケモン数").grid(row=4, column=0, sticky=tk.W, padx=4, pady=4)
    cbo_zoku600 = ttk.Combobox(frm_inputs, width=20, state="readonly")
    zoku_values = ["通常ポケモンと区別しない"] + _values_range(0, 10)
    cbo_zoku600["values"] = zoku_values
    cbo_zoku600.set("通常ポケモンと区別しない")
    cbo_zoku600.grid(row=4, column=1, sticky=tk.W, padx=4, pady=4)

    # 行5: チェックボックス群
    in_game_var = tk.BooleanVar(value=True)
    region_form_var = tk.BooleanVar(value=False)
    form_change_var = tk.BooleanVar(value=False)

    chk_in_game = ttk.Checkbutton(frm_inputs, text="内定済み", variable=in_game_var)
    chk_region = ttk.Checkbutton(frm_inputs, text="リージョンフォームを区別", variable=region_form_var)
    chk_form = ttk.Checkbutton(frm_inputs, text="フォルムチェンジを区別", variable=form_change_var)
    chk_in_game.grid(row=5, column=0, sticky=tk.W, padx=4, pady=6)
    chk_region.grid(row=5, column=1, sticky=tk.W, padx=4, pady=6)
    chk_form.grid(row=5, column=2, sticky=tk.W, padx=4, pady=6)

    # ---------- 結果エリア ----------
    frm_actions = ttk.Frame(root, padding=(12, 0, 12, 0))
    frm_actions.pack(side=tk.TOP, fill=tk.X)

    btn_draw = ttk.Button(frm_actions, text="抽選")
    btn_draw.pack(side=tk.LEFT, padx=4, pady=4)

    frm_result = ttk.Frame(root, padding=12)
    frm_result.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

    ttk.Label(frm_result, text="抽選結果").pack(anchor=tk.W)
    lst_result = tk.Listbox(frm_result, height=20)
    lst_result.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
    scroll = ttk.Scrollbar(frm_result, orient=tk.VERTICAL, command=lst_result.yview)
    scroll.pack(side=tk.RIGHT, fill=tk.Y)
    lst_result.config(yscrollcommand=scroll.set)

    def _parse_combo_value(combo, default=0, special_to=99):
        v = combo.get()
        if v == "通常ポケモンと区別しない":
            return special_to
        try:
            return int(v)
        except ValueError:
            return default

    def on_draw():
        # 遅延インポートで循環参照を回避しつつ、起動方法に応じてフォールバック
        try:
            from script.ransu import random_choice  # 推奨: python -m script.main で起動
        except ModuleNotFoundError:
            # 直接実行（python script/main.py）の場合はこちら
            from ransu import random_choice
        try:
            params = random_params(
                pokemon_count=int(cbo_pokemon_count.get()),
                in_game=bool(in_game_var.get()),
                legendary_count=int(cbo_legendary.get()),
                sub_legendary_count=_parse_combo_value(cbo_sub_legendary, special_to=99),
                zoku600_count=_parse_combo_value(cbo_zoku600, special_to=99),
                mythical_count=int(cbo_mythical.get()),
                region_form=bool(region_form_var.get()),
                form_change=bool(form_change_var.get()),
            )

            result = random_choice(params)

            lst_result.delete(0, tk.END)
            if not result:
                lst_result.insert(tk.END, "（該当なし）")
            else:
                for name in result:
                    lst_result.insert(tk.END, str(name))

        except ValueError as e:
            messagebox.showerror("エラー", str(e))
        except Exception as e:
            messagebox.showerror("エラー", f"予期しないエラーが発生しました: {e}")

    btn_draw.config(command=on_draw)

    root.mainloop()


if __name__ == "__main__":
    main()
