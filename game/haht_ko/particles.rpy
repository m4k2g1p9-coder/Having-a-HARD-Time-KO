init 910 python in haht_particles:
    _constant = True

    import re
    import unicodedata
    from functools import lru_cache

    # These fields are names or forms of address in characters.rpy and the scripts.
    name_fields = frozenset("""
        mc mc_t ann mar pet lis him rac han jak viv chri luc lat ryu gre mel lenn
        oli far noa lar darl tif sei gab lyn neigh wil eli ada eve who que1 que2
        nar tit rando rando2 prof1 ber pho1 unk1 pen lui joa eth sen abi aug nor
        zur olg alv dar tyr jos dad que tan jes ver homeless joe amy jas pop rud
        goat mean ever lect zoe jad rya copf copm finn waitr vye isa bak ken granny
        rando3 rando4 nigel que3 announ ale sam anders jan cow
        MCname MCdom ann_name ann_nameOG ann_nameREL ann_nameRELy eli_nameEVE
        verSUB mc_last ann_last vye_last finn_last uni bistro name
    """.split())

    # Each entry is (consonant, vowel). Shared-final forms such as 입니다 and 인데
    # require no change. Stem-like words such as 이름 are not particle tokens.
    endings = {}
    for consonant, vowel in (
        ("이", "가"), ("은", "는"), ("을", "를"), ("과", "와"),
        ("과는", "와는"), ("과도", "와도"), ("과의", "와의"), ("과만", "와만"),
        ("이랑", "랑"), ("이랑은", "랑은"), ("이랑도", "랑도"), ("이랑만", "랑만"),
        ("이나", "나"), ("이든", "든"), ("이든지", "든지"),
        ("이야", "야"), ("이에요", "예요"), ("이었어", "였어"),
        ("이었나", "였나"), ("이었지", "였지"), ("이었네", "였네"),
        ("이었어요", "였어요"), ("이었다", "였다"), ("이었는데", "였는데"),
        ("이라", "라"), ("이라고", "라고"), ("이라는", "라는"), ("이란", "란"),
        ("이라서", "라서"), ("이라면", "라면"), ("이라도", "라도"),
        ("이라니", "라니"), ("이라며", "라며"), ("이라니까", "라니까"),
    ):
        endings[consonant] = endings[vowel] = (consonant, vowel, False)

    for ending in ("로", "로는", "로도", "로만", "로의", "로부터", "로서", "로써"):
        consonant = "으" + ending
        endings[consonant] = endings[ending] = (consonant, ending, True)

    transparent = r'(?:\{/(?:a|alpha|b|color|cps|font|i|k|outlinecolor|plain|s|size|u)\}|[”’」』])'
    candidate = re.compile(r'\]' + transparent + r'*[가-힣]')
    particle = re.compile(transparent + r'*([가-힣]+)(?![가-힣ㄱ-ㆎᄀ-ᇿ\w])')
    markup = re.compile(r'(?<!\{)\{/?[a-z_][a-z_0-9]*(?:=[^{}]*)?\}')
    uppercase = re.compile(r'[A-Z][A-Z.]*\Z')
    call_prefix = re.compile(r'(?:^|[!.?…\n])\s*(?:안녕[,!]\s*)?\Z')
    call_punctuation = re.compile(r'\s*[,!！]')
    trailing_marks = " \t\r\n.,…!?:;。！？、，．'\"’”」』）〉》)]}"

    native_interpolate = renpy.substitutions.interpolate
    native_parse = renpy.substitutions.parse

    @lru_cache(maxsize=2048)
    def parse_names(source):
        pieces = tuple(native_parse(source))
        routes = {}
        for index in range(len(pieces) - 1):
            preceding, expression, conversion, formatting = pieces[index]
            if expression is None or expression.strip() not in name_fields or formatting or (conversion and "r" in conversion):
                continue
            following = pieces[index + 1][0]
            match = particle.match(following)
            if match is None:
                continue
            word = match.group(1)
            entry = endings.get(word)
            if word in ("아", "야") and call_prefix.search(preceding) and call_punctuation.match(following[match.end():]):
                entry = ("아", "야", False)
            if entry is not None:
                routes[index] = (match.start(1), match.end(1), entry)
        return pieces, routes

    def final_sound(field, rendered):
        # Official aliases are applied later by the text renderer. Use that same
        # function for pronunciation, then leave the rendered name itself alone.
        replace = renpy.config.replace_text
        reading = (replace(rendered) if replace is not None else rendered)
        if field == "MCname" and reading.strip().casefold() == "jane":
            reading = "제인"
        return name_reading_sound(reading)

    def name_reading_sound(reading):
        reading = unicodedata.normalize("NFC", markup.sub("", reading)).rstrip(trailing_marks)
        if not reading:
            return None
        last = reading[-1]
        if "가" <= last <= "힣":
            final = (ord(last) - ord("가")) % 28
            if final == 8:
                return "rieul"
            return "consonant" if final else "vowel"
        if last in "ㄹᆯᄅ178":
            return "rieul"
        if last in "ㄱㄲㄳㄴㄵㄶㄷㄺㄻㄼㄽㄾㄿㅀㅁㅂㅃㅄㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ036" or "ᆨ" <= last <= "ᇂ" or "ᄀ" <= last <= "ᄒ":
            return "consonant"
        if last in "2459" or "ㅏ" <= last <= "ㅣ" or "ᅡ" <= last <= "ᅵ":
            return "vowel"
        if uppercase.fullmatch(reading):
            if last in "LR":
                return "rieul"
            return "consonant" if last in "MN" else "vowel"
        # Without a localized name or a known pronunciation, use the authored form.
        return None

    def choose_particle(entry, sound):
        consonant, vowel, rieul_exception = entry
        return vowel if sound == "vowel" or (rieul_exception and sound == "rieul") else consonant

    def original_field(expression, conversion, formatting):
        field = "[" + expression
        if conversion is not None:
            field += "!" + conversion
        if formatting is not None:
            field += ":" + formatting
        return field + "]"

    def interpolate(source, scope):
        if renpy.game.preferences.language != "korean" or not candidate.search(source):
            return native_interpolate(source, scope)
        pieces, routes = parse_names(source)
        if not routes:
            return native_interpolate(source, scope)

        result = []
        pending = None
        for index, (literal, expression, conversion, formatting) in enumerate(pieces):
            if pending is not None:
                start, end, replacement = pending
                literal = literal[:start] + replacement + literal[end:]
                pending = None
            result.append(literal)
            if expression is None:
                continue
            rendered = native_interpolate(original_field(expression, conversion, formatting), scope)
            result.append(rendered)
            route = routes.get(index)
            if route is not None:
                start, end, entry = route
                sound = final_sound(expression.strip(), rendered)
                if sound is not None:
                    pending = (start, end, choose_particle(entry, sound))
        return "".join(result)

    renpy.substitutions.interpolate = interpolate
