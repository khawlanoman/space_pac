import json
from pydantic import ValidationError
from .models import Game_config
from typing import Any


def remove_comments(file) -> str:
    clean_data = ""
    lines = file.splitlines(keepends=True)

    for line in lines:
        line_t = line

        if "//" in line_t:
            position = line_t.find("//")
            line_t = line_t[:position]

        if "#" in line_t:
            position = line_t.find("#")
            line_t = line_t[:position]

        if ":" in line_t:
            key, value = line_t.split(":", 1)
            if not value.strip() or value.strip() == ",":
                line_t = key + ': "a",' + "\n"
                print("hna ",line_t)

        if not line_t.rstrip().endswith(",") and  not line.startswith("{") and not  len(lines) - 1:
                line_t += ","

        clean_data += line_t
    print(clean_data)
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
