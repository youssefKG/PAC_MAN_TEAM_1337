import json
from importlib import import_module
from typing import TYPE_CHECKING, TypeAlias, cast

if TYPE_CHECKING:
    from .fsm_parser import FSMJson
else:
    if __package__:
        _fsm_module = import_module(".fsm_parser", __package__)
    else:
        _fsm_module = import_module("fsm_parser")
    FSMJson = _fsm_module.FSMJson


JSONValue: TypeAlias = (
    str
    | int
    | float
    | bool
    | None
    | list["JSONValue"]
    | dict[str, "JSONValue"]
)


class JSONParser:
    """Parse JSON configuration text with full-line and trailing comments."""

    def __init__(self) -> None:
        self.previous_state: FSMJson = FSMJson.IN_START
        self.current_state: FSMJson = FSMJson.IN_START
        self.escape: bool = False
        self.cleaned_json: str = ''
        self.stack_brackets: list[str] = []

    def brackets_to_stack(self, character: str) -> None:
        if character in "{[":
            self.stack_brackets.append(character)
        elif character in "}]":
            if not len(self.stack_brackets):
                raise json.JSONDecodeError(
                    msg=f"Unexpected closing bracket '{character}'",
                    doc="darwin",
                    pos=1,
                )
            else:
                _ = self.stack_brackets.pop()
        else:
            raise json.JSONDecodeError(
                msg=(
                    "brackets_to_stack() requires a bracket character"
                ),
                doc="darwin",
                pos=1,
            )

    def loads_config(self, cleaned_json: str) -> dict[str, JSONValue]:
        return cast(dict[str, JSONValue], json.loads(cleaned_json))

    def parse_in_start(self, character: str) -> None:
        if character.isspace():
            ...

        elif character == '#':
            self.previous_state = FSMJson.IN_JSON
            self.current_state = FSMJson.IN_COMMENT

        elif character in '[{}]':
            self.cleaned_json += character
            self.previous_state = FSMJson.IN_JSON
            self.current_state = FSMJson.IN_JSON
            self.brackets_to_stack(character)

        else:
            raise json.JSONDecodeError(
                msg=(
                    f"Unexpected character '{character}'; "
                    "JSON must start with an opening brace"
                ),
                doc="darwin",
                pos=1,
            )

    def parse_in_comment(self, character: str) -> None:
        if character == '\n':
            self.current_state = self.previous_state

    def parse_in_json(self, character: str) -> None:  # " } # whitespace
        if character.isspace():
            ...

        elif character in '[{}]':
            self.cleaned_json += character
            self.brackets_to_stack(character)
            if not self.stack_brackets:
                self.current_state = FSMJson.IN_END

        elif character == '#':
            self.previous_state = self.current_state
            self.current_state = FSMJson.IN_COMMENT

        elif character == '"':
            self.cleaned_json += character
            self.previous_state = self.current_state
            self.current_state = FSMJson.IN_STRING

        else:
            self.cleaned_json += character

    def parse_in_string(self, character: str) -> None:
        if character == '"' and self.escape:
            self.cleaned_json += character
            self.escape = False

        elif character == '"' and not self.escape:
            self.cleaned_json += character
            self.current_state = FSMJson.IN_JSON
            self.escape = False

        elif character == '\\':
            self.cleaned_json += character
            self.escape = True

        else:
            self.cleaned_json += character
            self.escape = False

    def parse_in_end(self, character: str) -> None:
        if character.isspace():
            ...

        elif character == "#":
            self.previous_state = self.current_state
            self.current_state = FSMJson.IN_COMMENT

        else:
            raise json.JSONDecodeError(
                msg="Unexpected character after the closing JSON value",
                doc="darwin",
                pos=1,
            )

    def parse(self, content: str) -> str:
        for character in content:
            if self.current_state == FSMJson.IN_START:
                self.parse_in_start(character)

            elif self.current_state == FSMJson.IN_JSON:
                self.parse_in_json(character)

            elif self.current_state == FSMJson.IN_STRING:
                self.parse_in_string(character)

            elif self.current_state == FSMJson.IN_COMMENT:
                self.parse_in_comment(character)

            elif self.current_state == FSMJson.IN_END:
                self.parse_in_end(character)

        if self.current_state != FSMJson.IN_END or self.stack_brackets:
            raise json.JSONDecodeError(
                pos=1, msg="JSON input is incomplete", doc="darwin"
            )

        return self.cleaned_json
