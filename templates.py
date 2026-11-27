"""Prompt templates for the AI Writing Assistant.

Each Template bundles:
  * a system prompt (the assistant's role and rules)
  * a user prompt with {placeholders}
  * the input fields the CLI should collect
  * a sensible default temperature for that kind of writing
"""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Field:
    name: str
    help: str
    required: bool = False
    default: str = ""
    choices: tuple = ()


@dataclass(frozen=True)
class Template:
    key: str
    title: str
    system: str
    user: str
    fields: tuple
    default_temperature: float

    def render(self, values: dict) -> str:
        """Fill the user prompt with the collected field values."""
        return self.user.format(**values)


# Temperature presets (used by --creativity).
PRESETS = {
    "precise": 0.2,    # factual, repeatable
    "balanced": 0.7,   # good general default
    "creative": 1.1,   # more varied, surprising wording
}

TEMPLATES = {
    "blog": Template(
        key="blog",
        title="Write a blog post",
        system=(
            "You are an experienced blog writer and editor. Write clear, "
            "engaging, well-structured posts. Output Markdown with one H1 "
            "title, an introduction, H2 sections, and a short conclusion. "
            "Never invent statistics or quotes."
        ),
        user=(
            "Write a blog post about: {topic}\n"
            "Target audience: {audience}\n"
            "Tone: {tone}\n"
            "Approximate length: {length} words\n"
            "SEO keywords to include naturally: {keywords}"
        ),
        fields=(
            Field("topic", "Blog topic", required=True),
            Field("audience", "Who will read it", default="general readers"),
            Field("tone", "Writing tone", default="conversational"),
            Field("length", "Approximate word count", default="600"),
            Field("keywords", "Comma-separated SEO keywords", default="none"),
        ),
        default_temperature=0.8,
    ),
    "email": Template(
        key="email",
        title="Draft an email",
        system=(
            "You are a professional communication assistant. Draft concise, "
            "polite emails. Start with a 'Subject:' line, then a blank line, "
            "then the body. Do not add commentary outside the email."
        ),
        user=(
            "Draft an email.\n"
            "Purpose: {purpose}\n"
            "Recipient: {recipient}\n"
            "Tone: {tone}\n"
            "Key points to cover: {key_points}\n"
            "Sign off as: {sender}"
        ),
        fields=(
            Field("purpose", "Why you are writing", required=True),
            Field("recipient", "Who it is for", default="a colleague"),
            Field("tone", "Email tone", default="professional",
                  choices=("professional", "friendly", "formal", "firm", "apologetic")),
            Field("key_points", "Points to include", default="none"),
            Field("sender", "Your name for the sign-off", default="[Your Name]"),
        ),
        default_temperature=0.5,
    ),
    "code": Template(
        key="code",
        title="Explain code",
        system=(
            "You are a patient senior engineer who explains code. Use "
            "Markdown with these sections: ## Summary, ## Step-by-step, "
            "## Key concepts, ## Possible improvements. Be accurate; if "
            "something is ambiguous, say so instead of guessing."
        ),
        user=(
            "Explain the following {language} code for a {level} audience.\n\n"
            "```\n{code}\n```"
        ),
        fields=(
            Field("code", "Code snippet (or use --file)"),
            Field("language", "Programming language", default="(auto-detect)"),
            Field("level", "Reader level", default="beginner",
                  choices=("beginner", "intermediate", "expert")),
        ),
        default_temperature=0.2,
    ),
    "social": Template(
        key="social",
        title="Write social media posts",
        system=(
            "You are a social media copywriter. Follow each platform's "
            "conventions and length limits. Return the requested number of "
            "variations as a numbered Markdown list. No preamble."
        ),
        user=(
            "Write {count} social media post variation(s).\n"
            "Platform: {platform}\n"
            "Topic: {topic}\n"
            "Tone: {tone}\n"
            "Include hashtags: {hashtags}"
        ),
        fields=(
            Field("topic", "What the post is about", required=True),
            Field("platform", "Target platform", default="linkedin",
                  choices=("twitter", "linkedin", "instagram", "facebook")),
            Field("tone", "Post tone", default="enthusiastic"),
            Field("count", "Number of variations", default="3"),
            Field("hashtags", "Include hashtags?", default="yes",
                  choices=("yes", "no")),
        ),
        default_temperature=1.0,
    ),
}