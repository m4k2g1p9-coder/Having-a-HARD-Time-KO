translate korean style say_dialogue:
    line_spacing 7
    language "korean-with-spaces"
    ypos (gui.dialogue_ypos - 10)

init 930 python in haht_dialogue_spacing:
    from renpy.text.text import Text

    original_render = Text.render

    class DialogueRenderStyle:
        def __init__(self, base, overrides):
            self.base = base
            self.__dict__.update(overrides)

        def __getattr__(self, name):
            return getattr(self.base, name)

    def render_with_style(widget, width, height, st, at, overrides):
        original_style = widget.style
        widget.style = DialogueRenderStyle(original_style, overrides)
        widget.kill_layout()
        try:
            return original_render(widget, width, height, st, at)
        finally:
            widget.style = original_style

    def render_dialogue(widget, width, height, st, at):
        rendered = original_render(widget, width, height, st, at)
        if renpy.game.preferences.language != "korean" or widget.style.language != "korean-with-spaces":
            return rendered

        # Ren'Py leaves an oversized unbroken Korean word on a single line in this mode.
        overrides = {}
        if rendered.width > width:
            overrides["language"] = "unicode"
            rendered = render_with_style(widget, width, height, st, at, overrides)

        # Keep the last line inside the dialogue window when an unusually tall message needs it.
        if rendered.height > renpy.store.gui.textbox_height - widget.style.ypos:
            overrides["line_spacing"] = 0
            rendered = render_with_style(widget, width, height, st, at, overrides)
        return rendered

    Text.render = render_dialogue
