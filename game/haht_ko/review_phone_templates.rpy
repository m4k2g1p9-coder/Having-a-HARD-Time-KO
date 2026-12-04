init 905 python in haht_template_review:
    _constant = True
    import json
    import re

    with renpy.file("haht_ko/review_phone_templates.json") as stream:
        definitions = json.loads(stream.read().decode("utf-8"))
    templates = [(re.compile(rule["pattern"]), rule["new"]) for rule in definitions if "pattern" in rule]
    exact_examples = {source: target for rule in definitions for source, target in rule.get("exact", {}).items()}

    def install():
        translator = renpy.game.script.translator.strings["korean"]
        if getattr(translator, "_haht_review_templates_installed", False):
            return
        original = translator.translate

        def translate(text):
            current = original(text)
            if current != text or text in translator.translations or not isinstance(text, str):
                return current
            if text in exact_examples:
                return exact_examples[text]
            for pattern, korean in templates:
                match = pattern.fullmatch(text)
                if match is not None:
                    return korean % match.groups()
            return current

        translator.translate = translate
        translator._haht_review_templates_installed = True

    renpy.config.language_callbacks["korean"].append(install)
