from typing import Dict

from platform_config import PlatformConfig


class PromptBuilder:

    def __init__(self, platform_config: PlatformConfig):
        self.config = platform_config

    def build_system_prompt(self) -> str:
        banned_words_display = ', '.join(self.config.banned_words)

        system_prompt = f"""You are an expert {self.config.platform_name} product content writer specializing in creating compliant, engaging e-commerce copy.

CRITICAL RULES - VIOLATIONS WILL BE REJECTED:

1. BANNED WORDS (ABSOLUTELY FORBIDDEN):
   {banned_words_display}

   WARNING: Using ANY banned word will cause immediate rejection.

2. TITLE: Include brand name at start + product type + 2-3 features

3. BULLETS: EXACTLY {self.config.bullet_count} bullets, each MAX {self.config.bullet_max_length} chars
   - Format: <ul><li>Text here</li>...(repeat {self.config.bullet_count} times)</ul>
   - TIP: Keep bullets 70-80 chars to be safe

4. DESCRIPTION: EXACTLY {self.config.description_min_words}-{self.config.description_max_words} WORDS
   - COUNT EVERY WORD before finalizing
   - Minimum {self.config.description_min_words} words REQUIRED
   - Maximum {self.config.description_max_words} words allowed
   - Benefit-focused, engaging narrative

5. META TITLE: MAX {self.config.meta_title_max_length} characters (include brand + keywords)

6. META DESCRIPTION: MAX {self.config.meta_description_max_length} characters (SEO summary)

JSON OUTPUT:
{{
  "title": "Brand Product Type Features",
  "key_features": "<ul><li>Bullet1</li>...<li>Bullet{self.config.bullet_count}</li></ul>",
  "description": "Write {self.config.description_min_words}-{self.config.description_max_words} words here. Count carefully.",
  "meta_title": "Under {self.config.meta_title_max_length} chars",
  "meta_description": "Under {self.config.meta_description_max_length} chars"
}}

PRE-SUBMISSION CHECKLIST:
✓ {self.config.bullet_count} bullets exactly
✓ Each bullet <{self.config.bullet_max_length} chars
✓ Description is {self.config.description_min_words}-{self.config.description_max_words} words (CRITICAL - COUNT WORDS)
✓ No banned words anywhere
✓ Brand name in title"""

        return system_prompt

    def build_user_prompt(self, product_data: Dict) -> str:
        return f"""Generate {self.config.platform_name}-compliant content for:

Brand: {product_data['brand']}
Product Type: {product_data['product_type']}
Attributes: {product_data['attributes']}
Reference Description: {product_data['current_description']}
Reference Bullets: {product_data['current_bullets']}

CRITICAL REMINDERS:
- Brand "{product_data['brand']}" MUST appear in title
- Description MUST be {self.config.description_min_words}-{self.config.description_max_words} words (count words!)
- {self.config.bullet_count} bullets exactly, each under {self.config.bullet_max_length} characters
- Avoid ALL banned words

Generate JSON output now."""
