translate korean strings:

    # game/characters.rpy:119
    old "Amy"
    new "에이미"

    # game/gallery.rpy:106, 603
    old "Walkthrough"
    new "공략"

    old "{size=-9}Ep 3 - Twins 02 (50%){/size}"
    new "{size=-9}3화 - 쌍둥이 02 (50%){/size}"

    # game/phone.rpy:814, 817
    old "online"
    new "온라인"

    old "offline"
    new "오프라인"

    # game/phone_chats.rpy:1092, 2539
    old "Message"
    new "메시지"

    old "Oops!"
    new "앗!"

    # game/phone_eterni_posts.rpy:2894
    old "{color=#00a0e6}@Surf 'n Derp{/color} Yeah... not happening..."
    new "{color=#00a0e6}@Surf 'n Derp{/color} 그래… 그럴 일은 없어…"

    # game/phone_eterni_posts_replies.rpy:900, 2419
    old "{color=#00a0e6}@RequiemOfSouls{/color} Such profanity is not condoned on this holy web. May God forgive thine sinful soul."
    new "{color=#00a0e6}@RequiemOfSouls{/color} 이 신성한 인터넷에서 그런 상스러운 말은 용납되지 않느니라. 신께서 그대의 죄 많은 영혼을 용서하시길."

    old "Hahahaha!"
    new "하하하하!"

    # game/screens.rpy:934
    old "Show touch gesture map"
    new "터치 제스처 안내 보기"


init 100 python:
    _hht_official_replace_text_kr = replace_text_kr

    # Ren'Py sends adjacent text spans separately after tag parsing. These exact
    # spans also apply when a player has customized their Eterni username.
    _hht_ko_text_spans = {
        "Amy": "에이미",
        "Walkthrough": "공략",
        "Show touch gesture map": "터치 제스처 안내 보기",
        "Have you ever given a fj?": "풋잡 해 준 적 있어?",
        "Now you've made me want to go and take the bus haha.": "네 얘길 들으니 나도 버스를 타고 싶어졌어. 하하.",
        "Hey, if you're laughing hard enough, you're def working your core! Haha!": "그렇게 빵 터졌으면 복근 운동 제대로 했겠네! 하하!",
        "Don't tell me you've been cast in the MCU!?": "설마 MCU에 캐스팅된 건 아니지?!",
        "Does the initial question mark the beginning of a riddle or does the existence of a riddle invite the first question?": "첫 질문에서 수수께끼가 시작되는 걸까, 아니면 수수께끼가 있기에 첫 질문이 생기는 걸까?",
        "Hahaha! Good one!": "하하하! 그거 웃기네!",
    }

    def replace_text_kr(text):
        stripped = text.strip()
        translated = _hht_ko_text_spans.get(stripped)
        if translated is not None:
            start = len(text) - len(text.lstrip())
            return text[:start] + translated + text[start + len(stripped):]

        translated = _hht_official_replace_text_kr(text)
        if translated.startswith(("Ep 1 - ", "Ep 2 - ", "Ep 3 - ", "Ep 4 - ", "Ep 5 - ")):
            return translated[3] + "화 - " + translated[7:]
        return translated
