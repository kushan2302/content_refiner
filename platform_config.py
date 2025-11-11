from typing import List


class PlatformConfig:

    def __init__(self, platform_name: str, banned_words: List[str], bullet_count: int,
                 bullet_max_length: int, description_min_words: int,
                 description_max_words: int, meta_title_max_length: int,
                 meta_description_max_length: int):
        self.platform_name = platform_name
        self.banned_words = banned_words
        self.bullet_count = bullet_count
        self.bullet_max_length = bullet_max_length
        self.description_min_words = description_min_words
        self.description_max_words = description_max_words
        self.meta_title_max_length = meta_title_max_length
        self.meta_description_max_length = meta_description_max_length
