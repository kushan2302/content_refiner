import json
import logging
import os
from typing import Dict

import pandas as pd

from content_validator import ContentValidator
from llm import centralize_chat
from platform_config import PlatformConfig
from prompt_builder import PromptBuilder


class ProductContentPipeline:

    def __init__(self, platform_config: PlatformConfig):
        self.config = platform_config
        self.validator = ContentValidator(platform_config)
        self.prompt_builder = PromptBuilder(platform_config)
        self.products_df = None
        self.results = []

    def load_products(self, file_path: str):
        try:
            # Check if file exists before attempting to read
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Input file not found: {file_path}")

            # Load CSV using pandas
            self.products_df = pd.read_csv(file_path)

            # cleanup
            self.products_df.dropna(how='all', inplace=True)
            self.products_df.fillna('', inplace=True)

        except FileNotFoundError as e:
            print(f"ERROR: {e}")
            raise

    def extract_json(self, text):
        try:
            json_arrays = []
            stack = []
            start_idx = None

            for i, char in enumerate(text):
                if char == '{':
                    if not stack:
                        start_idx = i
                    stack.append('{')
                elif char == '}':
                    if stack:
                        stack.pop()
                        if not stack:
                            candidate = text[start_idx:i + 1]
                            try:
                                parsed = json.loads(candidate)
                                json_arrays.append(parsed)
                            except json.JSONDecodeError:
                                pass  # Not a valid JSON array
            return json_arrays
        except Exception as e:
            logging.error(f"JSON extraction failed: {e}")
            return []

    def generate_content(self):
        for _, row in self.products_df.iterrows():
            self.results.append(self._process_single_product(row))

    def _process_single_product(self, row: pd.Series) -> Dict[str, str]:
        for _ in range(3):
            try:
                user_prompt = self.prompt_builder.build_user_prompt(row.to_dict())
                system_prompt = self.prompt_builder.build_system_prompt()
                product_content = ""
                for response_chunk in centralize_chat(task='generate_product_content', history=[],
                                                      system_prompt=system_prompt, user_prompt=user_prompt):
                    product_content += response_chunk['chunk']
                # Extract JSON
                json_output = self.extract_json(product_content)[0]
                return json_output
            except Exception as e:
                logging.error(f"LLM failed to generate valid json: {e}")
        return {} # fallback content can be returned here

    def validate_results(self):
        # validate each generated content and add violation column
        for result, (_, row) in zip(self.results, self.products_df.iterrows()):
            violations = self._validate_single_product(result, row.to_dict())
            result['violations'] = violations

    def _validate_single_product(self, content: Dict, product_data: Dict):
        return self.validator.validate(content, product_data)

    def export_results(self, output_path: str):
        output_df = pd.DataFrame(self.results)
        output_df.to_csv(output_path, index=False)
