
import os
import random
import streamlit as st

st.set_page_config(page_title="Character Language Learning Demo", page_icon="💬", layout="wide")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

IMAGE_FILES = {
    "mika_happy": os.path.join(BASE_DIR, "mika_happy.png"),
    "mika_smile": os.path.join(BASE_DIR, "mika_smile.png"),
    "mika_surprised": os.path.join(BASE_DIR, "mika_surprised.png"),
    "hachiware": os.path.join(BASE_DIR, "hachiware.png"),
}

defaults = {
    "chat": [],
    "character": "미카",
    "pose": "mika_happy",
    "points": 0,
    "last_output": "",
    "place": "집",
    "time_slot": "아침",
    "current_question": "",
    "mode": "한국어 → 일본어",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

JP_QUESTION_BANK = {
    "집": {
        "아침": ["오늘 아침엔 뭐 했어?", "오늘 몇 시에 일어났어?", "아침에 바로 준비했어, 아니면 좀 뒹굴었어?"],
        "점심": ["점심 뭐 먹었어?", "집에서 먹었어, 밖에서 먹었어?", "오늘 점심은 만족스러웠어?"],
        "저녁": ["오늘 집에 와서 뭐 했어?", "오늘 하루 어땠어?", "오늘은 일찍 잘 것 같아?"],
    },
    "학교": {
        "아침": ["오늘 학교 가는 길 어땠어?", "오늘 첫 수업 몇 시였어?", "학교 가기 전에 좀 피곤했어?"],
        "점심": ["학교에서 점심 뭐 먹었어?", "오늘 누구랑 밥 먹었어?", "학식 괜찮았어?"],
        "저녁": ["오늘 수업 어땠어?", "오늘 학교에서 제일 기억에 남는 일 뭐였어?", "과제 많아?"],
    },
    "여행": {
        "아침": ["오늘 어디 갈 예정이야?", "아침부터 많이 돌아다녔어?", "오늘 일정 빡빡해?"],
        "점심": ["여행 가서 점심 뭐 먹었어?", "오늘 제일 기대한 장소 어디야?", "길 찾기 어렵지 않았어?"],
        "저녁": ["오늘 여행 어땠어?", "오늘 사진 많이 찍었어?", "오늘 제일 좋았던 순간 뭐였어?"],
    },
    "카페": {
        "아침": ["오늘 카페에서 뭐 마셨어?", "아침에 커피 마셨어?", "오늘 카페 분위기 어땠어?"],
        "점심": ["점심 먹고 카페 갔어?", "디저트도 먹었어?", "오늘 카페에서 뭐 했어?"],
        "저녁": ["저녁에도 카페 갔어?", "오늘 카페에서 제일 좋았던 거 뭐였어?", "또 가고 싶은 곳이야?"],
    },
}

JP_CHOICES = {
    "집": {
        "아침": ["늦잠 잤어", "바로 씻었어", "아침 안 먹었어"],
        "점심": ["집밥 먹었어", "라면 먹었어", "아직 안 먹었어"],
        "저녁": ["집에서 쉬었어", "오늘 피곤했어", "재밌는 하루였어"],
    },
    "학교": {
        "아침": ["학교 갔어", "지각할 뻔했어", "첫 수업 들었어"],
        "점심": ["학식 먹었어", "친구랑 먹었어", "대충 때웠어"],
        "저녁": ["수업 힘들었어", "과제 많아", "오늘 재밌었어"],
    },
    "여행": {
        "아침": ["일찍 나왔어", "아직 숙소야", "오늘 많이 걸을 것 같아"],
        "점심": ["현지 음식 먹었어", "편의점에서 먹었어", "아직 못 먹었어"],
        "저녁": ["오늘 바빴어", "사진 많이 찍었어", "진짜 재밌었어"],
    },
    "카페": {
        "아침": ["아아 마셨어", "라떼 마셨어", "아직 안 마셨어"],
        "점심": ["디저트 먹었어", "친구랑 갔어", "과제했어"],
        "저녁": ["분위기 좋았어", "조금 시끄러웠어", "또 가고 싶어"],
    },
}

JP_MAP = {
    "늦잠 잤어": "寝坊したよ。",
    "바로 씻었어": "すぐにシャワーしたよ。",
    "아침 안 먹었어": "朝ごはん食べなかったよ。",
    "집밥 먹었어": "家でごはんを食べたよ。",
    "라면 먹었어": "ラーメンを食べたよ。",
    "아직 안 먹었어": "まだ食べてないよ。",
    "집에서 쉬었어": "家で休んだよ。",
    "오늘 피곤했어": "今日は疲れたよ。",
    "재밌는 하루였어": "楽しい一日だったよ。",
    "학교 갔어": "学校に行ったよ。",
    "지각할 뻔했어": "遅刻しそうだったよ。",
    "첫 수업 들었어": "一限の授業を聞いたよ。",
    "학식 먹었어": "学食を食べたよ。",
    "친구랑 먹었어": "友だちと食べたよ。",
    "대충 때웠어": "適当に済ませたよ。",
    "수업 힘들었어": "授業が大変だったよ。",
    "과제 많아": "課題が多いよ。",
    "오늘 재밌었어": "今日は楽しかったよ。",
    "일찍 나왔어": "早く出たよ。",
    "아직 숙소야": "まだ宿にいるよ。",
    "오늘 많이 걸을 것 같아": "今日はたくさん歩きそう。",
    "현지 음식 먹었어": "現地の料理を食べたよ。",
    "편의점에서 먹었어": "コンビニで食べたよ。",
    "아직 못 먹었어": "まだ食べてないよ。",
    "오늘 바빴어": "今日は忙しかったよ。",
    "사진 많이 찍었어": "写真をたくさん撮ったよ。",
    "진짜 재밌었어": "本当に楽しかったよ。",
    "아아 마셨어": "アイスアメリカーノを飲んだよ。",
    "라떼 마셨어": "ラテを飲んだよ。",
    "아직 안 마셨어": "まだ飲んでないよ。",
    "디저트 먹었어": "デザートを食べたよ。",
    "친구랑 갔어": "友だちと行ったよ。",
    "과제했어": "課題をしたよ。",
    "분위기 좋았어": "雰囲気がよかったよ。",
    "조금 시끄러웠어": "ちょっとうるさかったよ。",
    "또 가고 싶어": "また行きたいよ。",
}

EN_QUESTION_BANK = {
    "Home": {
        "Morning": ["What did you do this morning?", "What time did you wake up today?", "Did you get ready right away, or stay in bed a bit longer?"],
        "Lunch": ["What did you eat for lunch?", "Did you eat at home or outside?", "Were you satisfied with your lunch today?"],
        "Evening": ["What did you do after coming home?", "How was your day today?", "Do you think you'll sleep early tonight?"],
    },
    "School": {
        "Morning": ["How was your way to school today?", "What time was your first class?", "Were you sleepy before class?"],
        "Lunch": ["What did you eat at school?", "Who did you have lunch with?", "How was the cafeteria food today?"],
        "Evening": ["How were your classes today?", "What was the most memorable thing at school today?", "Do you have a lot of assignments?"],
    },
    "Travel": {
        "Morning": ["Where are you going today?", "Have you been moving around a lot since morning?", "Is your schedule busy today?"],
        "Lunch": ["What did you eat while traveling?", "Which place were you looking forward to the most today?", "Was it hard to find your way around?"],
        "Evening": ["How was your trip today?", "Did you take a lot of photos today?", "What was the best moment today?"],
    },
    "Cafe": {
        "Morning": ["What did you drink at the cafe today?", "Did you drink coffee this morning?", "How was the atmosphere at the cafe?"],
        "Lunch": ["Did you go to a cafe after lunch?", "Did you have dessert too?", "What did you do at the cafe today?"],
        "Evening": ["Did you go to a cafe in the evening too?", "What did you like most about the cafe today?", "Would you like to go there again?"],
    },
}

EN_CHOICES = {
    "Home": {
        "Morning": ["I overslept", "I washed up right away", "I skipped breakfast"],
        "Lunch": ["I ate home-cooked food", "I ate ramen", "I still haven't eaten"],
        "Evening": ["I rested at home", "I was tired today", "It was a fun day"],
    },
    "School": {
        "Morning": ["I went to school", "I almost got late", "I had my first class"],
        "Lunch": ["I ate cafeteria food", "I ate with my friend", "I just ate something quick"],
        "Evening": ["Classes were hard", "I have a lot of assignments", "Today was fun"],
    },
    "Travel": {
        "Morning": ["I left early", "I'm still at the hotel", "I think I'll walk a lot today"],
        "Lunch": ["I had local food", "I ate at a convenience store", "I haven't eaten yet"],
        "Evening": ["I was busy today", "I took a lot of photos", "It was really fun"],
    },
    "Cafe": {
        "Morning": ["I drank iced Americano", "I drank a latte", "I haven't had anything yet"],
        "Lunch": ["I had dessert", "I went with a friend", "I worked on my assignment"],
        "Evening": ["The atmosphere was nice", "It was a little noisy", "I want to go again"],
    },
}

KR_MAP = {
    "I overslept": "늦잠 잤어.",
    "I washed up right away": "바로 씻었어.",
    "I skipped breakfast": "아침 안 먹었어.",
    "I ate home-cooked food": "집밥 먹었어.",
    "I ate ramen": "라면 먹었어.",
    "I still haven't eaten": "아직 안 먹었어.",
    "I rested at home": "집에서 쉬었어.",
    "I was tired today": "오늘 피곤했어.",
    "It was a fun day": "재밌는 하루였어.",
    "I went to school": "학교 갔어.",
    "I almost got late": "지각할 뻔했어.",
    "I had my first class": "첫 수업 들었어.",
    "I ate cafeteria food": "학식 먹었어.",
    "I ate with my friend": "친구랑 먹었어.",
    "I just ate something quick": "대충 때웠어.",
    "Classes were hard": "수업 힘들었어.",
    "I have a lot of assignments": "과제 많아.",
    "Today was fun": "오늘 재밌었어.",
    "I left early": "일찍 나왔어.",
    "I'm still at the hotel": "아직 숙소야.",
    "I think I'll walk a lot today": "오늘 많이 걸을 것 같아.",
    "I had local food": "현지 음식 먹었어.",
    "I ate at a convenience store": "편의점에서 먹었어.",
    "I haven't eaten yet": "아직 못 먹었어.",
    "I was busy today": "오늘 바빴어.",
    "I took a lot of photos": "사진 많이 찍었어.",
    "It was really fun": "진짜 재밌었어.",
    "I drank iced Americano": "아아 마셨어.",
    "I drank a latte": "라떼 마셨어.",
    "I haven't had anything yet": "아직 안 마셨어.",
    "I had dessert": "디저트 먹었어.",
    "I went with a friend": "친구랑 갔어.",
    "I worked on my assignment": "과제했어.",
    "The atmosphere was nice": "분위기 좋았어.",
    "It was a little noisy": "조금 시끄러웠어.",
    "I want to go again": "또 가고 싶어.",
}

Mika_react_jp = {
    "학교 갔어": ("아 학교 갔구나~ 오늘 어땠어? 💕", "mika_happy"),
    "라면 먹었어": ("라면 먹었구나~ 맛있었겠다 🍜", "mika_smile"),
    "오늘 피곤했어": ("피곤했구나… 오늘 힘들었겠다.", "mika_surprised"),
    "학식 먹었어": ("아 학식 먹었구나! 뭐 먹었어? 🍚", "mika_happy"),
    "오늘 재밌었어": ("오 재밌었구나! 뭐가 제일 좋았어? ✨", "mika_happy"),
    "오늘 바빴어": ("아 오늘 바빴구나… 고생했네.", "mika_smile"),
}
Hachi_react_jp = {
    "학교 갔어": ("학교 갔구나. 오늘 어땠어?", "hachiware"),
    "라면 먹었어": ("라면 먹었구나. 맛있었겠다.", "hachiware"),
    "오늘 피곤했어": ("오늘 피곤했구나. 무리했나 보다.", "hachiware"),
    "학식 먹었어": ("학식 먹었구나. 뭐 먹었어?", "hachiware"),
    "오늘 재밌었어": ("오늘 재밌었구나. 다행이다.", "hachiware"),
    "오늘 바빴어": ("오늘 바빴구나. 고생했어.", "hachiware"),
}

Mika_react_en = {
    "I went to school": ("Oh, you went to school~ How was it? 💕", "mika_happy"),
    "I ate ramen": ("Oh, you had ramen~ That sounds tasty 🍜", "mika_smile"),
    "I was tired today": ("You were tired today… sounds like a rough day.", "mika_surprised"),
    "I ate cafeteria food": ("Oh, you had cafeteria food! What did you eat? 🍚", "mika_happy"),
    "Today was fun": ("Aww, today was fun? What was the best part? ✨", "mika_happy"),
    "I was busy today": ("Oh, you were busy today… good job getting through it.", "mika_smile"),
}
Hachi_react_en = {
    "I went to school": ("You went to school. How was it?", "hachiware"),
    "I ate ramen": ("You had ramen. That sounds good.", "hachiware"),
    "I was tired today": ("You were tired today. You must have had a hard day.", "hachiware"),
    "I ate cafeteria food": ("You ate cafeteria food. What did you eat?", "hachiware"),
    "Today was fun": ("Today was fun. That's good.", "hachiware"),
    "I was busy today": ("You were busy today. Good work.", "hachiware"),
}

GENERIC_MIKA_JP = ["아~ 그렇구나 😊", "오, 그런 하루였구나~", "그랬구나! 조금 더 말해줘도 좋아 ✨"]
GENERIC_HACHI_JP = ["그렇구나.", "아, 그랬구나.", "좋네. 조금 더 들려줘."]
GENERIC_MIKA_EN = ["Oh~ I see 😊", "That sounds like your kind of day~", "I get it! Tell me a little more if you want ✨"]
GENERIC_HACHI_EN = ["I see.", "Oh, that happened.", "That sounds nice."]

PLACE_MAP = {
    "한국어 → 일본어": ["집", "학교", "여행", "카페"],
    "영어 → 한국어": ["Home", "School", "Travel", "Cafe"],
}
TIME_MAP = {
    "한국어 → 일본어": ["아침", "점심", "저녁"],
    "영어 → 한국어": ["Morning", "Lunch", "Evening"],
}

def image_exists(key: str) -> bool:
    path = IMAGE_FILES.get(key, "")
    return bool(path and os.path.exists(path))

def render_character():
    char = st.session_state.character
    if char in ["미카", "Mika"]:
        pose = st.session_state.pose
        if image_exists(pose):
            st.image(IMAGE_FILES[pose], width=320)
        else:
            st.markdown(
                """
                <div style="width:320px;height:320px;margin:auto;border-radius:24px;
                display:flex;align-items:center;justify-content:center;
                background:linear-gradient(135deg,#fff1f7,#eef2ff);
                font-size:42px;font-weight:700;">💖 Mika</div>
                """,
                unsafe_allow_html=True,
            )
    else:
        if image_exists("hachiware"):
            st.image(IMAGE_FILES["hachiware"], width=320)
        else:
            st.markdown(
                """
                <div style="width:320px;height:320px;margin:auto;border-radius:24px;
                display:flex;align-items:center;justify-content:center;
                background:linear-gradient(135deg,#eefaf1,#eef2ff);
                font-size:42px;font-weight:700;">🐾 Hachiware</div>
                """,
                unsafe_allow_html=True,
            )

def refresh_question():
    if st.session_state.mode == "한국어 → 일본어":
        st.session_state.current_question = random.choice(JP_QUESTION_BANK[st.session_state.place][st.session_state.time_slot])
    else:
        st.session_state.current_question = random.choice(EN_QUESTION_BANK[st.session_state.place][st.session_state.time_slot])

def get_output(text: str) -> str:
    if st.session_state.mode == "한국어 → 일본어":
        return JP_MAP.get(text, f"{text} (일본어 변환)")
    return KR_MAP.get(text, f"{text} (Korean translation)")

def get_reaction(text: str):
    if st.session_state.mode == "한국어 → 일본어":
        if st.session_state.character == "미카":
            if text in Mika_react_jp:
                return Mika_react_jp[text]
            return (random.choice(GENERIC_MIKA_JP), "mika_smile")
        else:
            if text in Hachi_react_jp:
                return Hachi_react_jp[text]
            return (random.choice(GENERIC_HACHI_JP), "hachiware")
    else:
        if st.session_state.character == "Mika":
            if text in Mika_react_en:
                return Mika_react_en[text]
            return (random.choice(GENERIC_MIKA_EN), "mika_smile")
        else:
            if text in Hachi_react_en:
                return Hachi_react_en[text]
            return (random.choice(GENERIC_HACHI_EN), "hachiware")

def process_input(user_text: str):
    if not user_text:
        return
    st.session_state.chat.append(("user", user_text))
    reaction, pose = get_reaction(user_text)
    st.session_state.pose = pose
    st.session_state.chat.append(("bot", reaction))
    output = get_output(user_text)
    if st.session_state.mode == "한국어 → 일본어":
        st.session_state.chat.append(("bot", f"그건 일본어로 이렇게 말해!\n👉 {output}"))
    else:
        st.session_state.chat.append(("bot", f"In Korean, you can say:\n👉 {output}"))
    st.session_state.last_output = output

# Initialize defaults based on mode
if st.session_state.mode == "한국어 → 일본어":
    if st.session_state.place not in PLACE_MAP[st.session_state.mode]:
        st.session_state.place = "집"
    if st.session_state.time_slot not in TIME_MAP[st.session_state.mode]:
        st.session_state.time_slot = "아침"
    if st.session_state.character not in ["미카", "하치와레"]:
        st.session_state.character = "미카"
else:
    if st.session_state.place not in PLACE_MAP[st.session_state.mode]:
        st.session_state.place = "Home"
    if st.session_state.time_slot not in TIME_MAP[st.session_state.mode]:
        st.session_state.time_slot = "Morning"
    if st.session_state.character not in ["Mika", "Hachiware"]:
        st.session_state.character = "Mika"

if not st.session_state.current_question:
    refresh_question()

st.title("💬 Character Language Learning Demo")

mode_prev = st.session_state.mode
st.session_state.mode = st.segmented_control("모드 선택", ["한국어 → 일본어", "영어 → 한국어"], default=st.session_state.mode)
if st.session_state.mode != mode_prev:
    st.session_state.chat = []
    st.session_state.last_output = ""
    if st.session_state.mode == "한국어 → 일본어":
        st.session_state.character = "미카"
        st.session_state.place = "집"
        st.session_state.time_slot = "아침"
    else:
        st.session_state.character = "Mika"
        st.session_state.place = "Home"
        st.session_state.time_slot = "Morning"
    st.session_state.pose = "mika_happy"
    refresh_question()
    st.rerun()

left, right = st.columns([1, 1], gap="large")

with left:
    st.subheader("캐릭터" if st.session_state.mode == "한국어 → 일본어" else "Character")
    char_options = ["미카", "하치와레"] if st.session_state.mode == "한국어 → 일본어" else ["Mika", "Hachiware"]
    prev_char = st.session_state.character
    st.session_state.character = st.radio("선택" if st.session_state.mode == "한국어 → 일본어" else "Choose", char_options, index=char_options.index(st.session_state.character))
    if st.session_state.character != prev_char:
        st.session_state.pose = "mika_happy" if st.session_state.character in ["미카", "Mika"] else "hachiware"
        st.session_state.chat = []
        st.session_state.last_output = ""
        st.rerun()
    render_character()

with right:
    st.subheader("상황 설정" if st.session_state.mode == "한국어 → 일본어" else "Context Settings")

    c1, c2 = st.columns(2)
    with c1:
        prev_place = st.session_state.place
        st.session_state.place = st.selectbox("장소" if st.session_state.mode == "한국어 → 일본어" else "Place", PLACE_MAP[st.session_state.mode], index=PLACE_MAP[st.session_state.mode].index(st.session_state.place))
    with c2:
        prev_time = st.session_state.time_slot
        st.session_state.time_slot = st.selectbox("시간대" if st.session_state.mode == "한국어 → 일본어" else "Time", TIME_MAP[st.session_state.mode], index=TIME_MAP[st.session_state.mode].index(st.session_state.time_slot))

    if prev_place != st.session_state.place or prev_time != st.session_state.time_slot:
        refresh_question()

    top1, top2 = st.columns([3, 1])
    with top1:
        st.markdown(
            f"""
            <div style="background:white;padding:12px 16px;border-radius:16px;
            box-shadow:0 2px 8px rgba(0,0,0,.08);margin-bottom:12px;font-size:20px;">
                {st.session_state.place} · {st.session_state.time_slot}<br><br>
                {st.session_state.current_question}
            </div>
            """,
            unsafe_allow_html=True
        )
    with top2:
        if st.button("질문 바꾸기" if st.session_state.mode == "한국어 → 일본어" else "Change", use_container_width=True):
            refresh_question()
            st.rerun()

    st.subheader("빠른 선택" if st.session_state.mode == "한국어 → 일본어" else "Quick Choices")
    if st.session_state.mode == "한국어 → 일본어":
        current_choices = JP_CHOICES[st.session_state.place][st.session_state.time_slot]
    else:
        current_choices = EN_CHOICES[st.session_state.place][st.session_state.time_slot]

    cols = st.columns(3)
    for i, ch in enumerate(current_choices):
        if cols[i].button(ch, use_container_width=True):
            process_input(ch)
            st.rerun()

    st.markdown("### 직접 입력" if st.session_state.mode == "한국어 → 일본어" else "### Type Your Own Sentence")
    placeholder = "예: 친구랑 카페 갔어" if st.session_state.mode == "한국어 → 일본어" else "e.g. I went to a cafe with my friend"
    user_input = st.text_input("하고 싶은 말을 입력" if st.session_state.mode == "한국어 → 일본어" else "Type what you want to say", placeholder=placeholder, label_visibility="collapsed")

    if st.button("입력" if st.session_state.mode == "한국어 → 일본어" else "Submit", use_container_width=True):
        if user_input:
            process_input(user_input)
            st.rerun()

st.markdown("---")
st.subheader("대화창" if st.session_state.mode == "한국어 → 일본어" else "Chat")
chat_col1, chat_col2 = st.columns([1, 1])

with chat_col1:
    for role, msg in st.session_state.chat[-8:]:
        if role == "bot":
            st.markdown(
                f"""
                <div style="background:#fff6fb;border:1px solid #ffd7e5;border-radius:14px;
                padding:10px 12px;margin:8px 0;max-width:95%;white-space:pre-line;">
                    💬 {msg}
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f"""
                <div style="background:#eef5ff;border:1px solid #d7e7ff;border-radius:14px;
                padding:10px 12px;margin:8px 0 8px auto;max-width:95%;">
                    👉 {msg}
                </div>
                """,
                unsafe_allow_html=True
            )

with chat_col2:
    st.subheader("학습 문장" if st.session_state.mode == "한국어 → 일본어" else "Learning Sentence")
    if st.session_state.last_output:
        st.write(f"👉 **{st.session_state.last_output}**")
        btn = "따라 말했어요" if st.session_state.mode == "한국어 → 일본어" else "I said it aloud"
        if st.button(btn, use_container_width=True):
            st.session_state.points += 10
            st.success("포인트 +10" if st.session_state.mode == "한국어 → 일본어" else "Points +10")
    else:
        st.caption("먼저 선택하거나 직접 입력해봐." if st.session_state.mode == "한국어 → 일본어" else "Choose an answer or type your own sentence first.")

st.sidebar.metric("포인트" if st.session_state.mode == "한국어 → 일본어" else "Points", st.session_state.points)
st.sidebar.caption("이미지 파일 이름:" if st.session_state.mode == "한국어 → 일본어" else "Image file names:")
st.sidebar.code("mika_happy.png\nmika_smile.png\nmika_surprised.png\nhachiware.png")
st.sidebar.caption("이 버전은 AI 없이 자연스럽게 반응하는 통합 데모 버전이야." if st.session_state.mode == "한국어 → 일본어" else "This is a combined demo version without real AI.")
