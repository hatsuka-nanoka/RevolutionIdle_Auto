import PySimpleGUI as sg
import pyautogui as ag
import pygetwindow as gw
import time
import threading
import json
import os
import sys

# ===== 設定 =====
# ===== デフォルト設定 =====
DEFAULT_SETTINGS = {
    "interbal_p": 600,
    "interbal_1234": 1200,
    "state": {
        "b": True,
        "a": True,
        "p": True,
        "1234": True
    }
}

# ===== settings.jsonパス設定 =====
def get_app_dir():
    if getattr(sys, 'frozen', False):# exeファイルで実行している場合
        return os.path.dirname(sys.executable)
    else:# exeファイルで実行していない場合
        return os.path.dirname(__file__)

APP_DIR = get_app_dir()
SETTINGS_PATH = os.path.join(APP_DIR, "settings.json")

# ===== 設定読み込み =====
def load_settings():
    try:
        with open(SETTINGS_PATH, "r") as f:
            return json.load(f)
    except:
        return DEFAULT_SETTINGS
    
# ===== 設定保存 =====
def save_settings(values):
    data = {
        "interbal_p": int(values["INTERVAL_P"]),
        "interbal_1234": int(values["INTERVAL_1234"]),
        "state": {
            "b": values["B"],
            "a": values["A"],
            "p": values["P"],
            "1234": values["1234"]
        }
    }
    with open(SETTINGS_PATH, "w") as f:
        json.dump(data, f, indent=2)


# ===== 初期設定 =====
settings = load_settings()

interbal_p = settings["interbal_p"]
interbal_1234 = settings["interbal_1234"]
state = settings["state"]

interval_key = 0.1
interval_one_set = 0.1

running = False  # 実行状態フラグ

def bot():
    # global interbal_p
    # global interbal_1234
    # global running
    # global state

    try:
        RevolutionIdle = gw.getWindowsWithTitle('Revolution Idle')[0]

        start_p = time.time()
        start_1234 = time.time()
        count_1234 = 0

        while running:
            time.sleep(interval_one_set)

            # 必要ならアクティブ化（裏で動かしたくない場合）
            RevolutionIdle.activate()

            # ba
            if state["b"]:
                ag.press('b')
                time.sleep(interval_key)
            
            if state["a"]:
                ag.press('a')

            # p
            if state["p"]:
                if time.time() - start_p > interbal_p:
                    ag.press('p')
                    print("プレステージ!")
                    start_p = time.time()

            # 1234
            if state["1234"]:
                if time.time() - start_1234 > interbal_1234:
                    key = str((count_1234 % 4) + 1)
                    ag.press(key)
                    print(f"プロモーション! {key}")
                    count_1234 += 1
                    start_1234 = time.time()

    except Exception as e:
        window.write_event_value("BOT_ERROR", str(e))
    finally:
        window.write_event_value("BOT_STOPPED", None)

# ===== GUI =====
sg.theme('SystemDefaultForReal')

layout = [
    [sg.Text('RevolutionIdle BOT')],
    [sg.Text("状態: "), sg.Text("停止中", key="STATUS"),sg.Text("             経過時間: "),sg.Text(" 000時間 00分 00秒", key="TIME")],
    [sg.Checkbox("bを押す", default=state["b"], key="B")],
    [sg.Checkbox("aを押す", default=state["a"], key="A")],
    [sg.Checkbox("pを押す", default=state["p"], key="P"),sg.Text("p間隔"), sg.Input(str(interbal_p), key="INTERVAL_P", size=(10,1))],
    [sg.Checkbox("1234を押す", default=state["1234"], key="1234"),sg.Text("1234間隔"), sg.Input(str(interbal_1234), key="INTERVAL_1234", size=(10,1))],
    [sg.Button("Start",key="START"), sg.Button("Stop",key="STOP",disabled=True), sg.Button("Exit")]
]

window = sg.Window("Auto Controller", layout, size=(400, 230), resizable=True, keep_on_top=True)

thread = None
start_time = None

while True:
    event, values = window.read(timeout=100)

    if event in (sg.WIN_CLOSED, "Exit"):
        running = False
        break

    if running and start_time is not None:
        elapsed = int(time.time() - start_time)
        h, rem = divmod(elapsed, 3600)
        m, s = divmod(rem, 60)
        window["TIME"].update(f"{h:03}時間{m:02}分{s:02}秒")

    if event == "START" and not running:
        start_time = time.time()
        #GUI値反映
        try:
            interbal_p = int(values["INTERVAL_P"])
            interbal_1234 = int(values["INTERVAL_1234"])
        except:
            sg.popup_error("数値入力が不正です")
            continue
        state["b"] = values["B"]
        state["a"] = values["A"]
        state["p"] = values["P"]
        state["1234"] = values["1234"]
        # UI有効無効きりかえ
        for key in ["B", "A", "P", "1234", "INTERVAL_P", "INTERVAL_1234"]:
            window[key].update(disabled=True)
        window["START"].update(disabled=True)
        window["STOP"].update(disabled=False)
        # 設定値保存
        save_settings(values)
        # bot実行
        window["STATUS"].update("実行中")
        running = True
        thread = threading.Thread(target=bot, daemon=True)
        thread.start()

    if event == "STOP":
        running = False
        # 開始時間保存リセット
        start_time = None
        # UI有効無効きりかえ
        for key in ["B", "A", "P", "1234", "INTERVAL_P", "INTERVAL_1234"]:
            window[key].update(disabled=False)
        window["START"].update(disabled=False)
        window["STOP"].update(disabled=True)
        # 状態を終了に変更
        window["STATUS"].update("停止中")
    
    # ===== スレッドからの通知 =====
    if event == "BOT_STOPPED":
        running = False
        # 開始時間保存リセット
        start_time = None
        # UI有効無効きりかえ
        for key in ["B", "A", "P", "1234", "INTERVAL_P", "INTERVAL_1234"]:
            window[key].update(disabled=False)
        window["START"].update(disabled=False)
        window["STOP"].update(disabled=True)
        # 状態を終了に変更
        window["STATUS"].update("停止中")

    if event == "BOT_ERROR":
        running = False
        # 開始時間保存リセット
        start_time = None
        # チェックボックス,START/STOPボタン有効無効きりかえ
        window["B"].update(disabled=False)
        window["A"].update(disabled=False)
        window["P"].update(disabled=False)
        window["1234"].update(disabled=False)
        window["START"].update(disabled=False)
        window["STOP"].update(disabled=True)
        # 状態を終了に変更
        window["STATUS"].update("エラー停止")
        sg.popup_error(f"エラー発生:\n{values['BOT_ERROR']}")

window.close()