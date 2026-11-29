import json
from pydantic import ValidationError
from .models import Game_config
from typing import Any


def remove_comments(file: str) -> str:
    """ this function is for  handle the comments in  config file """
    clean_data = ""
    lines = file.splitlines()

    for idx, line in enumerate(lines):
        line_t = line
        in_str = False
        cut = len(line_t)
        i = 0
        while i < len(line_t):
            c = line_t[i]
            if c == '"' and (i == 0 or line_t[i-1] != '\\'):
                in_str = not in_str
            elif not in_str and (c == '#' or (c == '/'
                                 and line_t[i:i+2] == '//')):
                cut = i
                break
            i += 1
        line_t = line_t[:cut]

        if ":" in line_t:
            key, value = line_t.split(":", 1)
            if not value.strip() or value.strip() == ",":
                line_t = key + ': "a",'

        if (
            cut < len(line)
            and line_t.strip()
            and not line_t.rstrip().endswith((',', '{', '[', ':'))
           ):
            nxt = next((s for s in (line.strip()
                        for line in lines[idx + 1:]) if s), "")
            if nxt.startswith('"'):
                line_t = line_t.rstrip() + ","

        clean_data += line_t + "\n"

    return clean_data


def pars_config(file: str) -> Any:

    try:
        with open(file, "r") as f:
            content = f.read()
        clean_content = remove_comments(content)
        data = json.loads(clean_content)
    except json.JSONDecodeError as e:
        print("invalid json syntax:", e)
        return

    try:
        data_arr = data
        pop_list = []
        for k, v in data_arr.items():
            if k.startswith("#"):
                pop_list.append(k)

        for i in pop_list:
            data_arr.pop(i)

        t_check = Game_config.model_validate(data_arr)
        return t_check
    except ValidationError as er:
        print(f"invalid config:{er}")
