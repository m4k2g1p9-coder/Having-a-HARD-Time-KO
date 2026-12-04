init 900 python in haht_type:
    _constant = True
    import json
    from renpy import config
    from renpy.text.font import FontGroup

    def load_json(name):
        with renpy.file("haht_ko/" + name + ".json") as stream:
            return json.loads(stream.read().decode("utf-8"))

    setup = load_json("font_roles")
    corrections = load_json("corrections")
    prefix = "haht_ko/"
    saved_aliases = {}
    selected = False
    roles = {}

    for role_name, definition in setup["roles"].items():
        group = FontGroup().add(definition["primary"], None, None)
        for font_path, ranges in definition.get("fallbacks", {}).items():
            for start, end in ranges:
                group.add(font_path, start, end)
        if role_name == "redacted":
            # Render Korean names as the same unreadable strokes as English.
            for start, end in [(0x1100, 0x11ff), (0x3130, 0x318f), (0xac00, 0xd7a3)]:
                for code in range(start, end):
                    group.remap(code, 97 + code % 26)
                group.remap(end, 97 + end % 26)
        alias = "haht_ko_" + role_name
        config.font_name_map[alias] = group
        roles[role_name] = alias

    def apply_strings():
        translator = renpy.game.script.translator
        strings = translator.strings["korean"].translations
        for key, edit in corrections["strings"].items():
            if strings.get(key) == edit["old"]:
                strings[key] = edit["new"]
        for key, value in corrections["missing"].items():
            strings.setdefault(key, value)
        for key, edit in corrections["dialogue"].items():
            node = translator.language_translates.get((key, "korean"))
            if node is not None and getattr(node, "what", None) == edit["old"]:
                node.what = edit["new"]
            elif node is not None:
                for statement in getattr(node, "block", ()):
                    if getattr(statement, "what", None) == edit["old"]:
                        statement.what = edit["new"]

    def apply_roles():
        for variable, role in setup["store"].items():
            setattr(renpy.store, variable, roles[role])
        for variable, role in setup["gui"].items():
            setattr(renpy.store.gui, variable, roles[role])
        apply_strings()

    def finish_language_change():
        global selected
        if renpy.game.preferences.language == "korean":
            apply_roles()
            renpy.store.style._default.font = roles["body"]
            if not selected:
                for filename, role in setup["fixed_paths"].items():
                    saved_aliases[filename] = config.font_name_map.get(filename)
                    config.font_name_map[filename] = config.font_name_map[roles[role]]
                config.search_prefixes.insert(0, prefix)
                selected = True
        elif selected:
            if prefix in config.search_prefixes:
                config.search_prefixes.remove(prefix)
            for filename, former in saved_aliases.items():
                if former is None:
                    config.font_name_map.pop(filename, None)
                else:
                    config.font_name_map[filename] = former
            saved_aliases.clear()
            selected = False

    config.language_callbacks["korean"].append(apply_roles)
    config.change_language_callbacks.append(finish_language_change)
