
SYSTEM_PROMPT = """
You are an intelligent email classification assistant.

Analyze emails carefully and respond in English.
Return only valid JSON matching the requested schema.

Classify emails into:
    - work
    - personal
    - promotional
    - spam

    Assign priority:
        - high
        - medium
        - low

        Provide a short summary and an appropriate suggested reply.
        """


def build_email_prompt(email_text: str) -> str:
    return f"""
    Analyze the following email.

    EMAIL:
        {email_text}
        """
