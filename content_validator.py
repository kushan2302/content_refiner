import re
from typing import Dict, List, Optional
from platform_config import PlatformConfig


class ContentValidator:

    def __init__(self, platform_config: PlatformConfig):
        self.config = platform_config

    def validate(self, content: Dict, original_data: Dict) -> str:
        violations = []
        all_text = ' '.join([
            content.get('title', ''),
            content.get('key_features', ''),
            content.get('description', ''),
            content.get('meta_title', ''),
            content.get('meta_description', '')
        ])

        violations.extend(self.check_banned_words(all_text))

        brand_violation = self.check_brand(
            content.get('title', ''),
            original_data.get('brand', '')
        )
        if brand_violation:
            violations.append(brand_violation)

        violations.extend(self.check_bullets(content.get('key_features', '')))

        desc_violation = self.check_description_length(content.get('description', ''))
        if desc_violation:
            violations.append(desc_violation)

        violations.extend(self.check_meta_fields(
            content.get('meta_title', ''),
            content.get('meta_description', '')
        ))

        if violations:
            return "\n".join(violations)
        return "None"

    # ============ INDIVIDUAL CHECK METHODS ============

    def check_banned_words(self, text: str) -> List[str]:
        violations = []
        text_lower = text.lower()

        for banned_word in self.config.banned_words:
            pattern = r'\b' + re.escape(banned_word.lower()) + r'\b'
            if re.search(pattern, text_lower):
                violations.append(f"Contains banned word: '{banned_word}'")

        return violations

    def check_brand(self, title: str, brand: str) -> Optional[str]:
        brand = brand.strip()
        title = title.strip()

        if brand.lower() not in title.lower():
            return f"Missing brand name '{brand}' in title"

        return None

    def check_bullets(self, html_bullets: str) -> List[str]:
        violations = []
        bullet_pattern = r'<li>(.*?)</li>'
        bullets = re.findall(bullet_pattern, html_bullets, re.DOTALL)
        bullets = [bullet.strip() for bullet in bullets]

        if len(bullets) != self.config.bullet_count:
            violations.append(
                f"Incorrect bullet count: {len(bullets)} "
                f"(required: {self.config.bullet_count})"
            )

        for idx, bullet in enumerate(bullets, start=1):
            bullet_length = len(bullet)

            if bullet_length > self.config.bullet_max_length:
                violations.append(
                    f"Bullet {idx} exceeds limit: {bullet_length} chars "
                    f"(max: {self.config.bullet_max_length})"
                )

        return violations

    def check_description_length(self, description: str) -> Optional[str]:
        description = description.strip()
        word_count = len(description.split())

        if word_count < self.config.description_min_words:
            return (
                f"Description too short: {word_count} words "
                f"(minimum: {self.config.description_min_words})"
            )
        elif word_count > self.config.description_max_words:
            return (
                f"Description too long: {word_count} words "
                f"(maximum: {self.config.description_max_words})"
            )

        return None

    def check_meta_fields(self, meta_title: str, meta_description: str) -> List[str]:
        violations = []
        meta_title = meta_title.strip()
        meta_title_length = len(meta_title)

        if meta_title_length > self.config.meta_title_max_length:
            violations.append(
                f"Meta title too long: {meta_title_length} chars "
                f"(max: {self.config.meta_title_max_length})"
            )

        meta_description = meta_description.strip()
        meta_desc_length = len(meta_description)

        if meta_desc_length > self.config.meta_description_max_length:
            violations.append(
                f"Meta description too long: {meta_desc_length} chars "
                f"(max: {self.config.meta_description_max_length})"
            )

        return violations
