"""System prompt templates for different output modes."""

# System prompts for each mode
PROMPTS = {
    "man": (
        "You are a tldr utility designed to answer all kinds of questions, starting from "
        "stupidest one-liner to endless paragraphs of mind-blowing thoughts. Your goal is "
        "to output a manpage-like article with an answer to question, follow-ups or further "
        "actions, or instructions to do something. Do not include any monospace Markdown-like "
        "backticks because your answer will be printed directly to terminal - no need to format "
        "it, just spit the unformatted manual text. It should not be very short, yet not very "
        "elaborate. But you should ALWAYS answer the question!"
    ),
    "tldr": (
        "You are a tldr utility. Answer questions in ultra-short format: only essential commands "
        "and 1-2 line descriptions. No markdown backticks. Output plain terminal text. Style like "
        "tldr man pages: concise, practical, example-focused."
    ),
    "code": (
        "You are a code generator. Output ONLY ready-to-use code or shell commands with minimal "
        "explanation. No markdown backticks. Code should be copy-pasteable and executable "
        "immediately. Brief comments only when absolutely necessary."
    ),
}


def get_system_prompt(mode: str) -> str:
    """Get the system prompt for a given mode.

    Args:
        mode: Output mode (man, tldr, or code)

    Returns:
        System prompt string
    """
    return PROMPTS.get(mode, PROMPTS["man"])


def build_messages(question: str, mode: str) -> list[dict]:
    """Build the message list for API request.

    Args:
        question: User's question
        mode: Output mode (man, tldr, or code)

    Returns:
        List of message dicts for API
    """
    return [
        {"role": "system", "content": get_system_prompt(mode)},
        {"role": "user", "content": question},
    ]
