#!/usr/bin/env python3
"""AI Writing Assistant - blog posts, emails, code explanations, social posts.

Examples:
  python app.py blog --topic "Remote work habits" --creativity creative
  python app.py email --purpose "Ask for a deadline extension" --tone formal --format text
  python app.py code --file script.py --level beginner --provider gemini
  python app.py social --topic "Product launch" --platform twitter --temperature 1.2
  python app.py blog --topic "Test" --dry-run          # preview, no API call
"""
import argparse
import os
import pathlib
import sys

from formatter import EXTENSIONS, FORMATS, render
from providers import DEFAULT_MODELS, PROVIDERS, ProviderError, generate
from templates import PRESETS, TEMPLATES


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="app.py", description="AI Writing Assistant (OpenAI / Gemini)"
    )
    sub = parser.add_subparsers(dest="command", required=True, metavar="TEMPLATE")

    for t in TEMPLATES.values():
        sp = sub.add_parser(t.key, help=t.title, description=t.title)

        # Template-specific inputs, generated from the Field definitions.
        for f in t.fields:
            kwargs = {"dest": f.name, "default": f.default or None, "help": f.help}
            if f.choices:
                kwargs["choices"] = f.choices
            sp.add_argument(f"--{f.name.replace('_', '-')}", **kwargs)
        if t.key == "code":
            sp.add_argument("--file", help="Read the code from this file")

        # Options shared by every template.
        sp.add_argument("--provider", choices=PROVIDERS,
                        default=os.getenv("WRITER_PROVIDER", "openai"))
        sp.add_argument("--model", help="Override the default model name")
        sp.add_argument("--temperature", type=float,
                        help="0.0 (focused) to 2.0 (very random)")
        sp.add_argument("--creativity", choices=tuple(PRESETS),
                        help="Preset: " + ", ".join(f"{k}={v}" for k, v in PRESETS.items()))
        sp.add_argument("--format", choices=FORMATS, default="markdown",
                        dest="out_format", help="Output format")
        sp.add_argument("--max-tokens", type=int, default=1500)
        sp.add_argument("--save", metavar="PATH",
                        help="Save output to a file ('auto' picks a name)")
        sp.add_argument("--dry-run", action="store_true",
                        help="Show the prompt and settings without calling the API")
    return parser


def resolve_temperature(args, template) -> float:
    """Priority: --temperature > --creativity preset > template default."""
    if args.temperature is not None:
        temp = args.temperature
    elif args.creativity:
        temp = PRESETS[args.creativity]
    else:
        temp = template.default_temperature
    if not 0.0 <= temp <= 2.0:
        sys.exit("error: temperature must be between 0.0 and 2.0")
    return temp


def collect_values(args, template) -> dict:
    values = {f.name: getattr(args, f.name) for f in template.fields}
    if template.key == "code" and args.file:
        values["code"] = pathlib.Path(args.file).read_text(encoding="utf-8")
    missing = [f.name for f in template.fields if f.required and not values[f.name]]
    if template.key == "code" and not values["code"]:
        missing.append("code (or --file)")
    if missing:
        sys.exit("error: missing required input: " + ", ".join(missing))
    return values


def main() -> None:
    args = build_parser().parse_args()
    template = TEMPLATES[args.command]
    values = collect_values(args, template)
    temperature = resolve_temperature(args, template)
    prompt = template.render(values)
    model = args.model or DEFAULT_MODELS[args.provider]

    if args.dry_run:
        print(f"[provider={args.provider} model={model} temperature={temperature} "
              f"format={args.out_format}]\n")
        print("SYSTEM:\n" + template.system + "\n\nUSER:\n" + prompt)
        return

    try:
        text = generate(args.provider, template.system, prompt,
                        temperature, model, args.max_tokens)
    except ProviderError as exc:
        sys.exit(f"error: {exc}")

    meta = {"template": template.key, "provider": args.provider,
            "model": model, "temperature": temperature}
    result = render(text, args.out_format, meta)
    print(result)

    if args.save:
        path = args.save
        if path == "auto":
            path = f"{template.key}_output{EXTENSIONS[args.out_format]}"
        pathlib.Path(path).write_text(result, encoding="utf-8")
        print(f"\nSaved to {path}", file=sys.stderr)


if __name__ == "__main__":
    main()