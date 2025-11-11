import os

from platform_config import PlatformConfig
from product_content_pipeline import ProductContentPipeline

from dotenv import load_dotenv
load_dotenv()

walmart_config = PlatformConfig(
    platform_name="Walmart",

    # Banned words from assignment requirements
    banned_words=[
        'cosplay', 'weapon', 'knife', 'uv', 'premium', 'perfect',
        # Medical claims related words
        'cure', 'treat', 'heal', 'medical', 'therapy', 'disease',
        'diagnosis', 'prescription', 'clinical', 'guaranteed', 'miracle',
        'doctor', 'medicine', 'pharmaceutical', 'treatment'
    ],

    # Bullet requirements
    bullet_count=8,
    bullet_max_length=85,

    # Description requirements (120-160 words)
    description_min_words=120,
    description_max_words=160,

    # Meta field requirements
    meta_title_max_length=70,
    meta_description_max_length=160
)

pipeline = ProductContentPipeline(walmart_config)

# Load products from a CSV file
input_file_path = os.getenv('INPUT_FILE_PATH', 'walmart_content_refiner_input.csv')
pipeline.load_products(input_file_path)

# start the processing
pipeline.generate_content()

# start validation
pipeline.validate_results()

# export the results to a CSV file
output_file_path = os.getenv('OUTPUT_FILE_PATH', 'result.csv')
pipeline.export_results(output_file_path)