"""CLI utility to generate a recipe image directly from the terminal.

Usage:
    python generate_image_cli.py "Recipe Name" "Ingredient 1, Ingredient 2, ..." [--output output.png]
"""

import argparse
import asyncio
import base64
import sys
from pathlib import Path

from gemini_service import GeminiServiceError, generate_recipe_image


async def main():
    parser = argparse.ArgumentParser(
        description="Generate food image with Gemini directly from the CLI."
    )
    parser.add_argument("recipe", type=str, help="Name of the recipe (e.g. 'Creamy tomato pasta')")
    parser.add_argument("ingredients", type=str, help="List of ingredients (e.g. 'Tomatoes, basil, cream, pasta')")
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        default=None,
        help="Path to save the output image file (e.g. 'output.png'). If omitted, saved automatically.",
    )
    args = parser.parse_args()

    print(f"Generating image for: '{args.recipe}'...")
    try:
        data_uri = await generate_recipe_image(args.recipe, args.ingredients)
    except GeminiServiceError as exc:
        print(f"Error ({exc.status_code}): {exc.message}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print(f"Unexpected error: {exc}", file=sys.stderr)
        sys.exit(1)

    # Format is data:image/<type>;base64,<encoded>
    header, encoded = data_uri.split(",", 1)
    mime_type = header.split(";")[0].split(":")[1]
    ext = "jpg" if "jpeg" in mime_type else "webp" if "webp" in mime_type else "png"

    output_path = args.output
    if not output_path:
        safe_name = "".join(c if c.isalnum() else "-" for c in args.recipe.lower()).strip("-")
        output_path = f"{safe_name}.{ext}"

    image_bytes = base64.b64decode(encoded)
    Path(output_path).write_bytes(image_bytes)
    print(f"Success! Image saved to: {output_path}")


if __name__ == "__main__":
    asyncio.run(main())
