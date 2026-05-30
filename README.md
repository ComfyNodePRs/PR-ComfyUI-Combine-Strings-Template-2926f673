# ComfyUI Replace String Literals

A ComfyUI custom node that performs positional placeholder substitution on a template string — `str.format()` for ComfyUI graphs.

Author a template with `$0`, `$1`, `$2`, … placeholders and the node replaces each with the matching connected string input. Unmatched placeholders are kept literal.

## Install

Clone into your ComfyUI `custom_nodes` directory:

```
cd ComfyUI/custom_nodes
git clone https://github.com/SergeBekenkamp/ComfyUI-Combine-Strings-Template.git comfyui_replace_string_literals
```

Restart ComfyUI. No extra dependencies.

## Node: Replace String Literals

- **Category:** `utils/string`
- **Search aliases:** template, format, interpolate, substitute, placeholder, string format, `$0`

### Inputs

| Input | Type | Notes |
|---|---|---|
| `template` | string (multiline) | The template text. Default `$0`. |
| `strings` | autogrow string sockets | Connect string inputs; sockets `string0`, `string1`, … appear on demand (1–50). |

### Output

| Output | Type |
|---|---|
| (string) | The template with placeholders substituted. |

## Placeholder syntax

Reference connected string inputs by index:

- `$N` — bare form, e.g. `$0`, `$1`, `$10`
- `${N}` — braced form, e.g. `${0}`, `${1}` (use when a digit follows, e.g. `${1}000`)

Index `N` maps to socket `stringN`. Indices are greedy: `$10` means index 10, not `$1` followed by `0`.

### Example

Template:

```
A $0 photo of a $1, ${1} style.
```

With `string0 = "cinematic"` and `string1 = "cat"`:

```
A cinematic photo of a cat, cat style.
```

## Semantics

- **Single pass.** Values are not re-expanded — a `$1` inside `string0`'s value stays literal.
- **Unmatched stays literal.** Placeholder with no connected socket (or an index gap) is left unchanged in the output. Same for non-matches like `$x`, `${abc}`, trailing `$`.
- **Sparse indices OK.** Connecting only `string0` and `string3` works; the gap stays literal.

### Edge cases

| Input | Result |
|---|---|
| Empty template | Empty string |
| No placeholders | Returned unchanged |
| `$x` (non-digit) | Stays literal |
| `${abc}` / unclosed `${5` | Stays literal |
| `$` at end | Stays literal |

## Non-features (deliberate)

No named placeholders, no escape syntax (`$$`), no recursive substitution, no per-slot defaults, no configurable on-missing behavior. Unmatched-stays-literal covers the common cases without the complexity.

## Implementation

Single-file node (`__init__.py`) using the modern `comfy_api.latest` `io.ComfyNode` API. Substitution is one regex pass: `\$(?:\{(\d+)\}|(\d+))`. See `DESIGN.md` for full design notes.
