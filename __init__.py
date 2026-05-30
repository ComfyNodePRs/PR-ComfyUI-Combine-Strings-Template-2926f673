"""Replace String Literals — positional placeholder substitution for ComfyUI graphs.

Template syntax: $0, $1, ... or ${0}, ${1}, ... reference connected string sockets
by index. Unmatched placeholders are kept literal in the output.
"""

import re

from typing_extensions import override

from comfy_api.latest import ComfyExtension, io


_PLACEHOLDER_RE = re.compile(r"\$(?:\{(\d+)\}|(\d+))")


def substitute(template: str, values_by_index: dict[int, str]) -> str:
    def _replace(match: re.Match) -> str:
        index = int(match.group(1) or match.group(2))
        if index in values_by_index:
            return values_by_index[index]
        return match.group(0)

    return _PLACEHOLDER_RE.sub(_replace, template)


class ReplaceStringLiterals(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        autogrow_template = io.Autogrow.TemplatePrefix(
            io.String.Input("string"),
            prefix="string",
            min=1,
            max=50,
        )
        return io.Schema(
            node_id="ReplaceStringLiterals",
            display_name="Replace String Literals",
            category="utils/string",
            search_aliases=[
                "template", "format", "interpolate", "substitute",
                "placeholder", "string format", "$0",
            ],
            inputs=[
                io.String.Input(
                    "template",
                    multiline=True,
                    default="$0",
                    tooltip=(
                        "Template string. Use $0, $1, ... or ${0}, ${1}, ... "
                        "to reference connected string inputs by index. "
                        "Unmatched placeholders are kept literally."
                    ),
                ),
                io.Autogrow.Input("strings", template=autogrow_template),
            ],
            outputs=[io.String.Output()],
        )

    @classmethod
    def execute(cls, template: str, strings: io.Autogrow.Type) -> io.NodeOutput:
        values_by_index: dict[int, str] = {}
        for key, value in strings.items():
            index = int(key[len("string"):])
            values_by_index[index] = value
        return io.NodeOutput(substitute(template, values_by_index))


class ReplaceStringLiteralsExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[io.ComfyNode]]:
        return [ReplaceStringLiterals]


async def comfy_entrypoint() -> ReplaceStringLiteralsExtension:
    return ReplaceStringLiteralsExtension()
