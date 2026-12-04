init 906 python in haht_rule_review:
    _constant = True
    import json
    import re
    from functools import lru_cache

    with renpy.file("haht_ko/review_render_rules.json") as stream:
        definitions = json.loads(stream.read().decode("utf-8"))
    joins = {row["source"]: (row["loose"], row["tight"]) for row in definitions["complete_joins"]}
    entries = [
        (re.compile(key) if operation == "regex" else key, operation, old, condition, new)
        for operation, key, old, condition, new in definitions["rules"]
    ]
    official = renpy.store._hht_official_replace_text_kr

    @lru_cache(maxsize=4096)
    def proposed(text, party):
        before = after = text
        for pattern, operation, old, condition, replacement in entries:
            if (condition == "marty_party" and not party) or (condition == "not marty_party" and party):
                continue
            new = old if replacement is None else replacement
            if before == after and replacement is None:
                before = after = pattern.sub(old, before) if operation == "regex" else before.replace(pattern, old)
            elif operation == "regex":
                before = pattern.sub(old, before)
                after = pattern.sub(new, after)
            else:
                before = before.replace(pattern, old)
                after = after.replace(pattern, new)
        join = joins.get(text)
        if join is not None:
            loose, tight = join
            if after.count(loose) == 1:
                after = after.replace(loose, tight, 1)
        return before, after

    def replace(text):
        native = official(text)
        expected, improved = proposed(text, renpy.store.marty_party)
        return improved if native == expected else native

    renpy.store._hht_official_replace_text_kr = replace
