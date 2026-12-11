
import threading
import pyttsx3
import flet as ft

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# ==============================
# CHATGPT SELENIUM
# ==============================

class ChatGPT:

    def __init__(self):
        options = webdriver.ChromeOptions()
        options.add_argument("--start-maximized")

        self.driver = webdriver.Chrome(options=options)
        self.wait = WebDriverWait(self.driver, 120)

        self.driver.get("https://chatgpt.com/")

        input("Log in to ChatGPT, then press Enter...")

    def chat(self, message):

        textarea = self.wait.until(
            EC.element_to_be_clickable(
                (By.ID, "prompt-textarea")
            )
        )

        old_messages = self.driver.find_elements(
            By.CSS_SELECTOR,
            '[data-message-author-role="assistant"]'
        )

        old_count = len(old_messages)

        textarea.send_keys(message)
        textarea.send_keys(Keys.ENTER)

        # Wait for a new answer
        self.wait.until(
            lambda driver: len(
                driver.find_elements(
                    By.CSS_SELECTOR,
                    '[data-message-author-role="assistant"]'
                )
            ) > old_count
        )

        # Wait until generation finishes
        self.wait.until(
            EC.presence_of_element_located(
                (
                    By.CSS_SELECTOR,
                    '[data-message-author-role="assistant"]'
                )
            )
        )

        self.wait.until(
            lambda driver: not driver.find_elements(
                By.CSS_SELECTOR,
                'button[data-testid="stop-button"]'
            )
        )

        messages = self.driver.find_elements(
            By.CSS_SELECTOR,
            '[data-message-author-role="assistant"]'
        )

        return messages[-1].text

    def close(self):
        self.driver.quit()


# ==============================
# TEXT TO SPEECH
# ==============================

def speak_text(text):

    if not text.strip():
        return

    def worker():
        try:
            engine = pyttsx3.init()
            engine.setProperty("rate", 170)
            engine.say(text)
            engine.runAndWait()
            engine.stop()

        except Exception as exc:
            print("Voice error:", exc)

    threading.Thread(
        target=worker,
        daemon=True
    ).start()


# ==============================
# FLET APPLICATION
# ==============================

def main(page: ft.Page):

    page.title = "FaciAI"
    page.window.width = 360
    page.window.height = 640
    page.padding = 10
    page.bgcolor = "#100b36"

    assistant = {"instance": None}

    # ==========================
    # APP BAR
    # ==========================

    page.appbar = ft.CupertinoAppBar(
        leading=ft.IconButton(
            icon=ft.Icons.PERSON,
            icon_color="#100b36",
        ),
        title=ft.Text(
            "Welcome to FaciAI",
            color="#100b36",
        ),
        bgcolor="white",
        automatic_background_visibility=False,
        brightness=ft.Brightness.LIGHT,
    )

    # ==========================
    # CHAT AREA
    # ==========================

    chat_area = ft.Column(
        scroll=ft.ScrollMode.ALWAYS,
        expand=True,
    )

    def add_user_message(message):

        chat_area.controls.append(
            ft.Row(
                [
                    ft.Icon(
                        ft.Icons.PERSON,
                        color="white",
                    ),
                    ft.Text(
                        message,
                        color="white",
                        selectable=True,
                        expand=True,
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.START,
                rtl=True,
            )
        )

    def add_answer_message(message):

        answer_text = ft.Text(
            message,
            color="white",
            selectable=True,
            expand=True,
        )

        voice_button = ft.IconButton(
            icon=ft.Icons.VOLUME_UP,
            tooltip="Read answer aloud",
            icon_color="white",
            on_click=lambda e: speak_text(message),
        )

        chat_area.controls.append(
            ft.Row(
                [
                    ft.Icon(
                        ft.Icons.SMART_TOY,
                        color="white",
                    ),
                    ft.Container(
                        content=ft.Column(
                            [
                                answer_text,
                                ft.Row(
                                    [voice_button],
                                    alignment=ft.MainAxisAlignment.END,
                                ),
                            ],
                            spacing=4,
                        ),
                        border_radius=20,
                        padding=10,
                        bgcolor="#35304f",
                        expand=True,
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.START,
            )
        )

    # ==========================
    # CHATGPT CONNECTION
    # ==========================

    def get_answer(question):

        if assistant["instance"] is None:
            assistant["instance"] = ChatGPT()

        return assistant["instance"].chat(question)

    # ==========================
    # SEND MESSAGE
    # ==========================

    def chat(e):

        question = user_input.value.strip()

        if not question:
            return

        add_user_message(question)

        user_input.value = ""
        user_input.disabled = True
        send_button.disabled = True

        page.update()

        def worker():

            try:
                answer = get_answer(question)

            except Exception as exc:
                answer = f"ChatGPT error: {exc}"

            def finish():

                add_answer_message(answer)

                user_input.disabled = False
                send_button.disabled = False

                page.update()
                user_input.focus()

            page.run_thread(finish)

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    # ==========================
    # INPUT
    # ==========================

    user_input = ft.TextField(
        hint_text="Ask anything...",
        hint_style=ft.TextStyle(color="grey"),
        expand=True,
        border_radius=30,
        border_color="white",
        color="white",
        border_width=2,
        on_submit=chat,
    )

    send_button = ft.IconButton(
        icon=ft.Icons.SEND,
        on_click=chat,
        bgcolor="white",
        icon_color="black",
    )

    # ==========================
    # PAGE LAYOUT
    # ==========================

    page.add(
        chat_area,
        ft.Row(
            controls=[
                user_input,
                send_button,
            ],
            margin=ft.Margin.only(bottom=25),
        ),
    )


# ==============================
# START APPLICATION
# ==============================

if __name__ == "__main__":
    ft.run(main)
