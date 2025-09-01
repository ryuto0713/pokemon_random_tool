# def ransu(pokemon_count: int, 
#             in_game: bool, 
#             legendary_count: int, 
#             sub_legendary_count: int, 
#             zoku600_count: int, 
#             mythical_count: int, 
#             region_form: bool, 
#             form_change: bool) -> list:
    # """
    # ポケモンのリストをランダムに生成する関数
    # 入力：
    # ・ポケモンの数：int
    # ・最新作内定済みか:bool
    # ・伝説の数:int
    # ・準伝説、UB、パラドックスの数:int
    # ・600族の数 :int
    # ・幻の数 :int
    # ・リージョンフォーム区別するか :bool
    # ・フォルムチェンジを区別するか :bool
    # 出力：
    # ・ポケモンのリスト：list
    # """

from script.main import random_params
import os
import sys


def _resource_path(relative_path: str) -> str:
    """Resolve resource path for dev and PyInstaller onefile/onedir on Win/macOS/Linux.

    - Dev: project root (parent of this file's directory)
    - PyInstaller onefile: sys._MEIPASS
    - PyInstaller onedir:
        - macOS .app: Contents/Resources
        - others: alongside executable
    """
    if getattr(sys, 'frozen', False):
        # PyInstaller onefile
        base_path = getattr(sys, "_MEIPASS", None)
        if base_path:
            return os.path.join(base_path, relative_path)
        # PyInstaller onedir
        exe_dir = os.path.dirname(sys.executable)
        # macOS .app bundle: .../MyApp.app/Contents/MacOS (exe_dir)
        resources_dir = os.path.normpath(os.path.join(exe_dir, '..', 'Resources'))
        candidate = os.path.join(resources_dir, relative_path)
        if os.path.exists(candidate):
            return candidate
        return os.path.join(exe_dir, relative_path)

    # Dev environment: project root = parent of this file's directory
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
    return os.path.join(project_root, relative_path)


def random_choice(param: random_params) -> list:
    """
    ポケモンのリストをランダムに生成する関数
    入力：画面上で選択した条件の一覧(以下内訳)
    ・pokemon_count：ポケモンの数：int
    ・in_game：最新作内定済みか:bool
    ・legendary_count：伝説の数:int
    ・sub_legendary_count：準伝説、UB、パラドックスの数:int
    ・zoku600_count：600族の数 :int
    ・mythical_count：幻の数 :int
    ・region_form：リージョンフォーム区別するか :bool
    ・form_change：フォルムチェンジを区別するか :bool
    出力：
    ・pklist：ポケモンのリスト：list
    """


    import sqlite3
    import pandas as pd

    naitei = 'SVnaitei'
    # ポケモンのリストを格納するリスト
    pklist = []

    
    #準伝説、600族の数が99（通常ポケと区別付けない）の場合、カウントを0に変換
    #そうでない場合、パラメータのまま代入
    if param.sub_legendary_count == 99:
        sub_legendary_count = 0
    else:
        sub_legendary_count = param.sub_legendary_count

    if param.zoku600_count == 99:
        zoku600_count = 0
    else:
        zoku600_count = param.zoku600_count
    
    #通常ポケモンの数を算出
    nomal_pokemon_count = param.pokemon_count - (param.legendary_count + sub_legendary_count + zoku600_count + param.mythical_count)
    if nomal_pokemon_count < 0:
        raise ValueError("ポケモンの数が伝説、準伝説、600族、幻の合計より少ないです")

    # データベースに接続（実行環境に応じてパス解決）
    db_path = _resource_path(os.path.join('DB', 'pokemon-buttle-tool.db'))
    db = sqlite3.connect(db_path)

    
    # jogaiが1ではないポケモンを選択(戦闘中のフォルムチェンジを除外)
    quwery = "SELECT * FROM pokemon_master WHERE Jogai != 1"

    # SQLクエリを実行してデータを取得 
    df = pd.read_sql_query(quwery, db)

    # 真偽値カラムを bool に正規化
    bool_cols = ['SVnaitei', 'Form', 'Region', 'Densetsu', 'Maboroshi', 'Jundensetsu', 'zoku600']
    for col in bool_cols:
        if col in df.columns:
            df[col] = df[col].map(lambda v: True if str(v).lower() in ('true', '1', 't', 'y', 'yes') else False)

    # フィルタリング（.loc を使用）
    if param.in_game:
        df = df.loc[df['SVnaitei'] == True]

    if not param.form_change:
        df = df.loc[df['Form'] == False]

    if not param.region_form:
        df = df.loc[df['Region'] == False]


    # サンプリング補助：候補数チェック、必要なら replace=True
    def sample_add(candidates, n, label):
        if n <= 0:
            return []
        avail = len(candidates)
        if avail == 0:
            db.close()
            raise ValueError(f"No candidates for {label}: requested {n}, available {avail}")
        replace = avail < n
        # return candidates.sample(n=n, replace=replace).filter(items=['Name']).to_dict('records')
        return candidates.sample(n=n, replace=replace)['Name'].astype(str).tolist()

    # 伝説ポケモン
    pklist += sample_add(df.loc[df['Densetsu'] == True], param.legendary_count, 'legendary')

    # 幻
    pklist += sample_add(df.loc[df['Maboroshi'] == True], param.mythical_count, 'mythical')

    # 準伝説
    pklist += sample_add(df.loc[df['Jundensetsu'] == True], sub_legendary_count, 'sub_legendary')

    # 600族
    pklist += sample_add(df.loc[df['zoku600'] == True], zoku600_count, 'zoku600')

    # 通常ポケモン
    if param.sub_legendary_count == 99 and param.zoku600_count == 99:
        # 準伝説、600族を区別しない場合、通常ポケモンとして扱い、伝説＆幻以外を通常ポケモンとしてリストへ追加
        pklist += sample_add(df.loc[(df['Densetsu'] == False) & (df['Maboroshi'] == False)], nomal_pokemon_count, 'normal')
    elif param.sub_legendary_count == 99 and param.zoku600_count != 99:
        # 準伝説を区別しない場合、通常ポケモンとして扱い、伝説＆幻＆600族以外を通常ポケモンとしてリストへ追加
        pklist += sample_add(df.loc[(df['Densetsu'] == False) & (df['Maboroshi'] == False) & (df['zoku600'] == False)], nomal_pokemon_count, 'normal')
    elif param.sub_legendary_count != 99 and param.zoku600_count == 99:
        # 600族を区別しない場合、通常ポケモンとして扱い、伝説＆幻＆準伝説以外を通常ポケモンとしてリストへ追加
        pklist += sample_add(df.loc[(df['Densetsu'] == False) & (df['Maboroshi'] == False) & (df['Jundensetsu'] == False)], nomal_pokemon_count, 'normal')
    else:
        # 準伝説、600族を区別する場合、伝説＆幻＆準伝説＆600族以外を通常ポケモンとしてリストへ追加
        pklist += sample_add(df.loc[(df['Densetsu'] == False) & (df['Maboroshi'] == False) & (df['Jundensetsu'] == False) & (df['zoku600'] == False)], nomal_pokemon_count, 'normal')   

    db.close()
    return pklist 
