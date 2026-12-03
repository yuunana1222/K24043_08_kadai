from flask import Flask, request, render_template
import random # ランダムデータ作成のためのライブラリ
from datetime import datetime, date

app = Flask(__name__)

# 1. プロジェクトのトップ（じゃんけんアプリや、課題のアプリへのリンクを配置するだけ）
@app.route('/')
def index():
    return render_template('index.html')


# 2. じゃんけんアプリの入力フォーム
@app.route('/janken')
def janken():
    # じゃんけんの入力画面のテンプレートを呼び出し
    return render_template('janken_form.html')


# 3. じゃんけんデータ送信先とじゃんけん結果表示画面
@app.route('/janken/play', methods=["POST"])
def janken_play():

    # <input type="text" id="your_name" name="name">
    name = request.form.get("name")
    if not name:
        name = "名無しさん"
    
    # <input type="radio" id="hand_rock" value="rock" name="hand">
    # <input type="radio" id="hand_scissor" value="scissor" name="hand">
    # <input type="radio" id="hand_paper" value="paper" name="hand">
    hand = request.form.get("hand", None)

    # リストの中からランダムに選ぶ
    is_settai = request.form.get("is_settai")
    if is_settai:
        if hand is None:
            hand = "rock"   # 後出しでもグー扱い
        lose_hand = {"rock": "scissor", "scissor": "paper", "paper": "rock"}
        cpu = lose_hand.get(hand)   # 必ず負ける手
    else:
        cpu = random.choice(["rock", "scissor", "paper"])
        is_win = False
    # じゃんけん処理
    if hand == cpu:
        result_message = "あいこ"
    else:
        if hand == "rock":
            if cpu == "scissor":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        elif hand == "scissor":
            if cpu == "paper":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        elif hand == "paper":
            if cpu == "rock":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        else:
            result_message = "後出しはダメです。"

    # 渡したいデータを先に定義しておいてもいいし、テンプレートを先に作っておいても良い
        return render_template('janken_play.html',
                           result_message=result_message,
                           name=name,
                           hand=hand,
                           cpu=cpu,
                           is_win=is_win)

ROKUSEI_STARS = ["土星人", "金星人", "火星人", "天王星人", "木星人", "水星人"]
# 星人ごとの大殺界1年目（陰影）の十二支番号（子=0, 丑=1, ..., 亥=11）
DAISAKKAI_START = {"土星人": 9, "金星人": 7, "火星人": 5, "天王星人": 3, "木星人": 1, "水星人": 11}

def year_branch(year):
    # 西暦から十二支の番号を求める（2020年=子=0）
    return (year - 4) % 12

def get_rokusei(birth, today):
    # 星数 = 生まれた日の六十干支番号（1949年10月1日が甲子=1）
    seisu = (birth - date(1949, 10, 1)).days % 60 + 1
    star = ROKUSEI_STARS[(seisu - 1) // 10]
    sign = "+" if year_branch(birth.year) % 2 == 0 else "-"
    start = DAISAKKAI_START[star]
    # 生まれ年が自分の星の「停止」「減退」の十二支なら霊合星人
    reigou = year_branch(birth.year) in ((start + 1) % 12, (start + 2) % 12)

    # 今年以前で一番近い「陰影」の年を探す
    y = today.year
    while year_branch(y) != start:
        y -= 1
    in_daisakkai = today.year - y <= 2   # 今年が大殺界の3年間に入っているか
    if not in_daisakkai:
        y += 12                          # 入っていなければ次の周期
    return {"seisu": seisu, "star": star, "sign": sign, "reigou": reigou,
            "years": [y, y + 1, y + 2], "in_daisakkai": in_daisakkai}

# 4. 占いアプリの入力フォーム
@app.route('/uranai')
def uranai():
    return render_template('uranai_form.html')



URANAI_MESSAGES = {
    5: "最高の一日！やりたかったことに挑戦してみよう。",
    4: "いい流れが来ています。人に話しかけると吉。",
    3: "おだやかな一日。いつものペースでOK。",
    2: "ちょっと慎重に。持ち物と予定を再確認しよう。",
    1: "今日は充電の日。無理せず早めに休もう。",
}

# 5. 占い結果の表示
@app.route('/uranai/play', methods=["POST"])
def uranai_play():
    name = request.form.get("name", "").strip()
    birthday_str = request.form.get("birthday", "").strip()
    try:
        if not name:
            raise ValueError("名前が未入力")
        birth_date = datetime.strptime(birthday_str, "%Y-%m-%d")  # 未入力・不正な日付もValueError
    except ValueError:
        return render_template('uranai_play.html', name=name, rank=1,
                               message="入力不備で占えませんでした", is_error=True,
                               rokusei=None)
    today_int = int(datetime.now().strftime("%Y%m%d"))
    birth_int = int(birth_date.strftime("%Y%m%d"))
    index = (abs(today_int - birth_int) * len(name)) % 5
    rank = [5, 1, 3, 2, 4][index]
    return render_template('uranai_play.html', name=name, rank=rank,
                           message=URANAI_MESSAGES[rank], is_error=False,
                           rokusei=get_rokusei(birth_date.date(), datetime.now().date()))

if __name__ == '__main__':
    # portは適宜書き換えてください
    app.run(host="0.0.0.0", port=8888, debug=True)