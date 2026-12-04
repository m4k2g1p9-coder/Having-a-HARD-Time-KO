init 907 python in haht_handle_review:
    _constant = True
    import json
    from builtins import list as native_list
    from renpy.text.text import Text, TAG, TEXT

    with renpy.file("haht_ko/review_handles.json") as stream:
        definitions = json.loads(stream.read().decode("utf-8"))
    approved = {entry["en"]: entry for entry in definitions}
    ordinary_update = Text.update
    open_color = (TAG, "color=#00a0e6")
    close_color = (TAG, "/color")

    def review_update(widget):
        if (renpy.game.preferences.language != "korean" or widget.tokenized
                or widget.start is not None or widget.ctc is not None or widget.last_ctc is not None):
            return ordinary_update(widget)

        source = widget.text_parameter
        if not isinstance(source, native_list) or len(source) != 1 or not isinstance(source[0], str):
            return ordinary_update(widget)
        entry = approved.get(source[0])
        if entry is None or widget.text != [entry["new"]]:
            return ordinary_update(widget)

        raw = widget.tokenize(widget.text)
        positions = {
            i: token for i, token in enumerate(raw[1:-1], 1)
            if token[0] == TEXT and token[1] in entry["preserve"]
            and raw[i - 1] == open_color and raw[i + 1] == close_color
        }
        if sorted(token[1] for token in positions.values()) != sorted(entry["preserve"]):
            return ordinary_update(widget)

        tokens = Text.apply_custom_tags(native_list(raw))
        if len(tokens) != len(raw) or any(
            tokens[i][0] != TEXT or tokens[i - 1] != open_color or tokens[i + 1] != close_color
            for i in positions
        ):
            return ordinary_update(widget)
        for i, original in positions.items():
            tokens[i] = original

        previous = widget.text
        widget.text = tokens
        widget.tokenized = True
        try:
            return ordinary_update(widget)
        finally:
            widget.tokenized = False
            widget.text = previous

    Text.update = review_update
