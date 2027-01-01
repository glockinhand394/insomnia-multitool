RESET = "\033[0m"


def horizontal(color, text):
    if not text:
        return text

    if isinstance(color, str) and color.startswith("\033"):
        return f"{color}{text}{RESET}"

    if isinstance(color, (list, tuple)) and color:
        chars = list(text)
        if not chars:
            return text

        rendered = []
        last = len(chars) - 1
        for index, char in enumerate(chars):
            color_index = 0 if last == 0 else round(index * (len(color) - 1) / last)
            rgb = color[color_index]
            if isinstance(rgb, str):
                rgb = rgb.split(";")
            rendered.append(f"\033[38;2;{int(rgb[0])};{int(rgb[1])};{int(rgb[2])}m{char}")
        return "".join(rendered) + RESET

    return text
