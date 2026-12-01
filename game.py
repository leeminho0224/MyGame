
import customtkinter as ctk
import random
import time

# ==================================
# 기본 설정
# ==================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

window = ctk.CTk()
window.title("GUESS THE NUMBER")
window.geometry("760x720")
window.resizable(False, False)
window.configure(fg_color="#0B1120")

answer = 0
attempts = 0
score = 0
best_score = 0
start_time = 0
game_over = False
is_spinning = False
time_id = None

# 난이도 설정
difficulty_data = {
    "EASY": (50, 0),
    "NORMAL": (100, 10),
    "HARD": (200, 7)
}

max_number = 100
max_attempts = 10


# ==================================
# 게임 초기화
# ==================================

def reset():
    global answer, attempts, score
    global start_time, game_over, is_spinning
    global max_number, max_attempts, time_id

    if time_id is not None:
        window.after_cancel(time_id)
        time_id = None

    difficulty = difficultyMenu.get()
    max_number, max_attempts = difficulty_data[difficulty]

    answer = random.randint(1, max_number)
    attempts = 0
    score = 0
    start_time = time.time()
    game_over = False
    is_spinning = True

    guessEntry.delete(0, "end")
    historyLabel.configure(text="아직 기록이 없습니다.")

    numberLabel.configure(
        text="READY",
        text_color="#38BDF8"
    )

    statusLabel.configure(
        text="숫자를 생성하고 있습니다...",
        text_color="#A78BFA"
    )

    guessButton.configure(state="disabled")
    progressBar.set(0)

    attemptLabel.configure(text="0")
    scoreLabel.configure(text="0")
    timerLabel.configure(text="00:00")

    spin_number()


# ==================================
# 숫자 애니메이션
# ==================================

def spin_number(count=0):
    global is_spinning

    if count < 20:
        numberLabel.configure(
            text=str(random.randint(1, max_number))
        )

        window.after(
            70,
            lambda: spin_number(count + 1)
        )

    else:
        numberLabel.configure(text="???")
        statusLabel.configure(
            text="숫자가 결정되었습니다! 도전하세요.",
            text_color="#38BDF8"
        )

        is_spinning = False
        guessButton.configure(state="normal")
        guessEntry.focus()

        update_timer()


# ==================================
# 타이머
# ==================================

def update_timer():
    global time_id

    if game_over:
        return

    elapsed = int(time.time() - start_time)

    minutes = elapsed // 60
    seconds = elapsed % 60

    timerLabel.configure(
        text=f"{minutes:02d}:{seconds:02d}"
    )

    time_id = window.after(1000, update_timer)


# ==================================
# 정답 확인
# ==================================

def guessing(event=None):
    global attempts, score, game_over, best_score

    if game_over or is_spinning:
        return

    try:
        guess = int(guessEntry.get())

    except ValueError:
        statusLabel.configure(
            text="숫자를 입력해주세요!",
            text_color="#F87171"
        )
        return

    if guess < 1 or guess > max_number:
        statusLabel.configure(
            text=f"1부터 {max_number} 사이의 숫자를 입력하세요.",
            text_color="#F87171"
        )
        return

    attempts += 1
    attemptLabel.configure(text=str(attempts))

    guessEntry.delete(0, "end")

    # 정답
    if guess == answer:
        game_over = True

        elapsed = int(time.time() - start_time)

        score = max(
            100,
            1000 - attempts * 50 - elapsed * 5
        )

        best_score = max(best_score, score)

        scoreLabel.configure(text=str(score))

        numberLabel.configure(
            text=str(answer),
            text_color="#FBBF24"
        )

        statusLabel.configure(
            text="PERFECT! 정답입니다!",
            text_color="#34D399"
        )

        guessButton.configure(state="disabled")

        show_victory()

        return

    # 높거나 낮은 경우
    if guess > answer:
        message = "TOO HIGH!  ↓ 숫자를 낮춰보세요."
        color = "#F87171"

    else:
        message = "TOO LOW!  ↑ 숫자를 높여보세요."
        color = "#38BDF8"

    statusLabel.configure(
        text=message,
        text_color=color
    )

    historyLabel.configure(
        text=f"{historyLabel.cget('text')}\n{attempts}.  {guess}  →  {message}"
    )

    # 남은 기회 확인
    if max_attempts > 0:
        remaining = max_attempts - attempts
        progressBar.set(attempts / max_attempts)

        if remaining <= 0:
            game_over = True

            numberLabel.configure(
                text=str(answer),
                text_color="#F87171"
            )

            statusLabel.configure(
                text="GAME OVER!",
                text_color="#F87171"
            )

            guessButton.configure(state="disabled")

            show_gameover()

            return

    attemptLabel.configure(text=str(attempts))


# ==================================
# 축하 창
# ==================================

def show_victory():
    popup = ctk.CTkToplevel(window)
    popup.title("VICTORY!")
    popup.geometry("380x340")
    popup.configure(fg_color="#111827")
    popup.resizable(False, False)
    popup.transient(window)
    popup.grab_set()

    ctk.CTkLabel(
        popup,
        text="🏆",
        font=("Arial", 65)
    ).pack(pady=(25, 5))

    ctk.CTkLabel(
        popup,
        text="CONGRATULATIONS!",
        font=("Arial", 23, "bold"),
        text_color="#FBBF24"
    ).pack(pady=5)

    ctk.CTkLabel(
        popup,
        text=f"정답은 {answer}였습니다!",
        font=("맑은 고딕", 16, "bold"),
        text_color="white"
    ).pack(pady=10)

    ctk.CTkLabel(
        popup,
        text=f"시도 횟수: {attempts}회\n획득 점수: {score}점",
        font=("맑은 고딕", 13),
        text_color="#CBD5E1"
    ).pack(pady=10)

    ctk.CTkButton(
        popup,
        text="다시 플레이하기",
        width=220,
        height=45,
        fg_color="#2563EB",
        hover_color="#1D4ED8",
        font=("맑은 고딕", 14, "bold"),
        command=lambda: [popup.destroy(), reset()]
    ).pack(pady=15)


# ==================================
# 게임 종료 창
# ==================================

def show_gameover():
    popup = ctk.CTkToplevel(window)
    popup.title("GAME OVER")
    popup.geometry("350x280")
    popup.configure(fg_color="#111827")
    popup.resizable(False, False)
    popup.transient(window)
    popup.grab_set()

    ctk.CTkLabel(
        popup,
        text="💔",
        font=("Arial", 55)
    ).pack(pady=15)

    ctk.CTkLabel(
        popup,
        text="GAME OVER",
        font=("Arial", 25, "bold"),
        text_color="#F87171"
    ).pack(pady=5)

    ctk.CTkLabel(
        popup,
        text=f"정답은 {answer}였습니다!",
        font=("맑은 고딕", 15),
        text_color="white"
    ).pack(pady=10)

    ctk.CTkButton(
        popup,
        text="다시 도전하기",
        width=200,
        height=45,
        command=lambda: [popup.destroy(), reset()]
    ).pack(pady=15)


# ==================================
# GUI 디자인
# ==================================

# 상단 제목
header = ctk.CTkFrame(
    window,
    fg_color="transparent"
)
header.pack(fill="x", padx=35, pady=(25, 15))

ctk.CTkLabel(
    header,
    text="🎯  GUESS THE NUMBER",
    font=("Arial", 27, "bold"),
    text_color="#38BDF8"
).pack(anchor="w")

ctk.CTkLabel(
    header,
    text="FIND THE SECRET NUMBER AND BECOME THE CHAMPION",
    font=("Arial", 10),
    text_color="#64748B"
).pack(anchor="w", pady=5)


# 통계 영역
statsFrame = ctk.CTkFrame(
    window,
    fg_color="transparent"
)
statsFrame.pack(fill="x", padx=35, pady=10)


def create_stat(parent, title, value, color):
    frame = ctk.CTkFrame(
        parent,
        fg_color="#172238",
        corner_radius=15
    )

    frame.pack(
        side="left",
        expand=True,
        fill="both",
        padx=6
    )

    ctk.CTkLabel(
        frame,
        text=title,
        font=("Arial", 11, "bold"),
        text_color="#94A3B8"
    ).pack(pady=(15, 3))

    label = ctk.CTkLabel(
        frame,
        text=value,
        font=("Arial", 25, "bold"),
        text_color=color
    )

    label.pack(pady=(0, 15))

    return label


timerLabel = create_stat(
    statsFrame, "TIME", "00:00", "#38BDF8"
)

attemptLabel = create_stat(
    statsFrame, "ATTEMPTS", "0", "#A78BFA"
)

scoreLabel = create_stat(
    statsFrame, "SCORE", "0", "#FBBF24"
)


# 난이도 선택
difficultyFrame = ctk.CTkFrame(
    window,
    fg_color="transparent"
)
difficultyFrame.pack(fill="x", padx=45, pady=10)

ctk.CTkLabel(
    difficultyFrame,
    text="DIFFICULTY",
    font=("Arial", 12, "bold"),
    text_color="#CBD5E1"
).pack(side="left")

difficultyMenu = ctk.CTkOptionMenu(
    difficultyFrame,
    values=["EASY", "NORMAL", "HARD"],
    width=140,
    height=35,
    fg_color="#334155",
    button_color="#2563EB",
    button_hover_color="#1D4ED8",
    command=lambda choice: reset()
)

difficultyMenu.set("NORMAL")
difficultyMenu.pack(side="right")


# 메인 게임 카드
gameFrame = ctk.CTkFrame(
    window,
    fg_color="#172238",
    corner_radius=22
)
gameFrame.pack(
    fill="x",
    padx=35,
    pady=15
)

ctk.CTkLabel(
    gameFrame,
    text="SECRET NUMBER",
    font=("Arial", 12, "bold"),
    text_color="#94A3B8"
).pack(pady=(25, 5))


numberLabel = ctk.CTkLabel(
    gameFrame,
    text="READY",
    font=("Arial", 55, "bold"),
    text_color="#38BDF8"
)
numberLabel.pack(pady=5)


statusLabel = ctk.CTkLabel(
    gameFrame,
    text="게임을 준비하고 있습니다...",
    font=("맑은 고딕", 13, "bold"),
    text_color="#A78BFA"
)
statusLabel.pack(pady=(5, 20))


# 입력 영역
guessEntry = ctk.CTkEntry(
    window,
    width=280,
    height=50,
    font=("Arial", 20),
    justify="center",
    placeholder_text="숫자를 입력하세요",
    fg_color="#1E293B",
    border_color="#334155",
    text_color="white"
)
guessEntry.pack(pady=10)

guessEntry.bind("<Return>", guessing)


# 정답 확인 버튼
guessButton = ctk.CTkButton(
    window,
    text="GUESS NOW  →",
    width=280,
    height=48,
    corner_radius=12,
    fg_color="#2563EB",
    hover_color="#1D4ED8",
    font=("Arial", 15, "bold"),
    command=guessing,
    state="disabled"
)
guessButton.pack(pady=8)


# 진행도 표시
progressFrame = ctk.CTkFrame(
    window,
    fg_color="transparent"
)
progressFrame.pack(fill="x", padx=45, pady=8)

ctk.CTkLabel(
    progressFrame,
    text="ATTEMPT PROGRESS",
    font=("Arial", 10, "bold"),
    text_color="#64748B"
).pack(anchor="w")

progressBar = ctk.CTkProgressBar(
    progressFrame,
    height=8,
    progress_color="#38BDF8",
    fg_color="#263449"
)
progressBar.pack(fill="x", pady=7)
progressBar.set(0)


# 하단 버튼
bottomFrame = ctk.CTkFrame(
    window,
    fg_color="transparent"
)
bottomFrame.pack(pady=10)

ctk.CTkButton(
    bottomFrame,
    text="↻  NEW GAME",
    width=160,
    height=40,
    fg_color="#334155",
    hover_color="#475569",
    command=reset
).pack(side="left", padx=7)


# 게임 기록
historyLabel = ctk.CTkLabel(
    window,
    text="아직 기록이 없습니다.",
    font=("맑은 고딕", 10),
    text_color="#64748B",
    justify="left"
)
historyLabel.pack(pady=8)


# 시작
reset()

window.mainloop()
