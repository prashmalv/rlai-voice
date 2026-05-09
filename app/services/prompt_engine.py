# prompt_engine.py
from typing import Dict, Any
import os
import json
from jinja2 import Template

class PromptEngine:
    """
    Responsible for:
    - Loading prompt templates per use-case (intent)
    - Injecting context, caller metadata
    - Managing prompt localization and safety (max tokens, system instructions)
    """
    def __init__(self, templates_dir="app/prompt_templates"):
        self.templates_dir = templates_dir

    def _load_template(self, template_name: str) -> str:
        path = f"{self.templates_dir}/{template_name}.j2"
        with open(path, "r", encoding="utf-8") as fh:
            return fh.read()

    def render(self, template_name: str, context: Dict[str, Any]) -> str:
        raw = self._load_template(template_name)
        t = Template(raw)
        return t.render(**context)

    def create_system_message(self, tenant_name: str):
        # Per-tenant system instruction
        return f"You are RLAI voice assistant for {tenant_name}. Keep answers concise, polite."

# Example prompt (create file app/prompt_templates/faq.j2):
# System: {{system_message}}
# User: "{{user_text}}"
# Additional context: {{extra_context}}
