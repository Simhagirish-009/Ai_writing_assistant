# Ai_writing_assistant

A command-line writing assistant powered by the **OpenAI** or **Google Gemini** API. It ships with four prompt templates (blog posts, emails, code explanations and social media posts), adjustable temperature, and four output formats.

## Features

- **Two providers:** OpenAI and Gemini behind one interface, chosen with `--provider`
- **Four prompt templates:**
  - `blog`: structured blog posts with audience, tone, length and SEO keywords
  - `email`: emails with a subject line, tone and key points
  - `code`: explanations of code snippets or files for a chosen reader level
  - `social`: multiple post variations for Twitter, LinkedIn, Instagram or Facebook
- **Temperature controls:** an exact value (`--temperature`), a preset (`--creativity`), or a sensible default per template
- **Output formatting:** Markdown, plain text, HTML or JSON, with optional saving to a file
- **Dry-run mode:** preview the prompt and settings without calling the API
- **Automatic retries:** temporary overloads (503 and similar) are retried with a growing delay

## Project structure

```text
ai-writing-assistant/
├── app.py            # command-line interface (entry point)
├── templates.py      # prompt templates and temperature presets
├── providers.py      # OpenAI and Gemini wrappers
├── formatter.py      # markdown / text / html / json output
├── requirements.txt
├── .env.example      # copy to .env and add your keys
└── .gitignore
```

## Getting started

### Prerequisites

- Python 3.9 or newer
- An API key for at least one provider:
  - OpenAI: <https://platform.openai.com/api-keys>
  - Gemini: <https://aistudio.google.com/apikey>

### Installation

```bash
git clone https://github.com/<your-username>/ai-writing-assistant.git
cd ai-writing-assistant

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### Configuration

Copy the example file and add your key(s):

```bash
cp .env.example .env            # Windows: copy .env.example .env
```

```text
OPENAI_API_KEY=your-openai-key
GEMINI_API_KEY=your-gemini-key

# Optional
WRITER_PROVIDER=openai
WRITER_OPENAI_MODEL=gpt-4o-mini
WRITER_GEMINI_MODEL=gemini-3.8-flash
```

Never commit `.env`; it is already listed in `.gitignore`.

## Usage

```bash
python app.py <template> [options]
```

Templates: `blog`, `email`, `code`, `social`. Run `python app.py <template> --help` for every option.

### Blog post

```bash
python app.py blog \
  --topic "Five habits for productive remote work" \
  --audience "freelancers" --tone friendly --length 800 \
  --keywords "remote work, productivity" \
  --creativity creative --save auto
```

### Email

```bash
python app.py email \
  --purpose "Request a one-week extension on the project deadline" \
  --recipient "my manager" --tone formal \
  --key-points "API delays, testing needs two more days" \
  --sender "Ravi" --format text
```

### Code explanation

```bash
python app.py code --file app.py --level beginner
python app.py code --code "print([x*x for x in range(5)])" --language Python
```

### Social media posts

```bash
python app.py social \
  --topic "Launching our new budgeting app" \
  --platform twitter --count 3 --tone playful --temperature 1.2
```

### Preview without calling the API

```bash
python app.py blog --topic "Remote work habits" --dry-run
```

## Options

### Template inputs

| Template | Options |
|---|---|
| `blog` | `--topic` (required), `--audience`, `--tone`, `--length`, `--keywords` |
| `email` | `--purpose` (required), `--recipient`, `--tone`, `--key-points`, `--sender` |
| `code` | `--code` or `--file` (one required), `--language`, `--level` |
| `social` | `--topic` (required), `--platform`, `--tone`, `--count`, `--hashtags` |

### Shared options

| Option | Description | Default |
|---|---|---|
| `--provider` | `openai` or `gemini` | `openai` (or `WRITER_PROVIDER`) |
| `--model` | Override the model name | Provider default |
| `--temperature` | Exact value from 0.0 to 2.0 | Template default |
| `--creativity` | `precise`, `balanced` or `creative` | None |
| `--format` | `markdown`, `text`, `html` or `json` | `markdown` |
| `--max-tokens` | Maximum length of the reply | `1500` |
| `--save PATH` | Save the output to a file (`auto` picks a name) | Off |
| `--dry-run` | Show the prompt and settings, make no API call | Off |

## Temperature

Temperature controls how random the model's word choices are. The app resolves it in this order: `--temperature`, then `--creativity`, then the template default.

| Preset | Value | Best for |
|---|---|---|
| `precise` | 0.2 | Code explanations, factual text |
| `balanced` | 0.7 | Emails, most blog posts |
| `creative` | 1.1 | Social posts, brainstorming |

Template defaults: `blog` 0.8, `email` 0.5, `code` 0.2, `social` 1.0.

## Output formats

| Format | Result |
|---|---|
| `markdown` | Raw Markdown (default) |
| `text` | Markdown symbols stripped, ready to paste |
| `html` | A complete HTML page |
| `json` | Template, provider, model, temperature, word count and the output text |

## Adding your own template

1. Open `templates.py`.
2. Add a new `Template(...)` entry to `TEMPLATES` with a system prompt, a user prompt with `{placeholders}`, its `Field`s and a default temperature.
3. Run `python app.py <your-key> --help`. The command is generated automatically.

## Troubleshooting

| Problem | Fix |
|---|---|
| `OPENAI_API_KEY is not set` | Add the key to `.env` in the folder where you run the command |
| `Run: pip install openai` | Activate your virtual environment and run `pip install -r requirements.txt` |
| `429 ... no credits remaining` | Add credits to your OpenAI account, or use `--provider gemini` |
| `404 ... model is no longer available` | Set a current model with `--model` or `WRITER_*_MODEL` in `.env` |
| `503 UNAVAILABLE` | The provider is busy. The app retries automatically; try again later if it keeps failing |
| Output cut off mid-sentence | Raise `--max-tokens` |

Model names change often. If a provider retires one, the error message usually names its replacement.

## Contributing

Issues and pull requests are welcome. For larger changes, please open an issue first to discuss what you would like to change.

## License

Add a license of your choice (for example MIT) as a `LICENSE` file, then name it here.
