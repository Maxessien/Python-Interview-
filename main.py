import argparse
from pathlib import Path
from typing import List

from utils import (
    analyze_data,
    fibonacci_sum,
    parse_html_file,
    postgres_connection_settings,
    random_binary_conversion,
    recursive_search,
    save_frequencies_to_postgres,
)


def _format_colors(colors: List[str]) -> str:
    return ", ".join(colors) if colors else "none"


def main() -> None:
    default_html = Path(__file__).with_name("python_class_question.html")
    argument_parser = argparse.ArgumentParser(
        description="Analyze the weekly dress-color table."
    )
    argument_parser.add_argument(
        "--html",
        type=Path,
        default=default_html,
        help="HTML file containing the weekly color table",
    )
    argument_parser.add_argument(
        "--interactive-search",
        action="store_true",
        help="prompt for a list of integers and a target to search for",
    )
    args = argument_parser.parse_args()

    data = parse_html_file(args.html)
    analysis = analyze_data(data)

    print("Weekly color frequencies:")
    for color, frequency in analysis["frequencies"].items():
        print("  {}: {}".format(color, frequency))

    print(
        "Mean color frequency: {:.2f}; matching colors: {}".format(
            analysis["mean_frequency"], _format_colors(analysis["mean_colors"])
        )
    )
    print("Most worn color(s): {}".format(_format_colors(analysis["mode_colors"])))
    print(
        "Median color frequency: {:.2f}; matching colors: {}".format(
            analysis["median_frequency"], _format_colors(analysis["median_colors"])
        )
    )
    print("Population variance of color frequencies: {:.4f}".format(analysis["variance"]))
    print(
        "Probability of red: {:.4f} ({:.2f}%)".format(
            analysis["red_probability"], analysis["red_probability"] * 100
        )
    )

    binary, decimal = random_binary_conversion()
    print("Random 4-bit binary number: {} (base 10: {})".format(binary, decimal))
    print("Sum of the first 50 Fibonacci numbers: {}".format(fibonacci_sum()))

    if args.interactive_search:
        raw_numbers = input("Enter integers separated by commas: ")
        numbers = [int(value.strip()) for value in raw_numbers.split(",") if value.strip()]
        target = int(input("Enter the number to search for: "))
        result = recursive_search(numbers, target)
        if result is None:
            print("{} was not found.".format(target))
        else:
            print("{} was found at index {}.".format(target, result))

    settings = postgres_connection_settings()
    if settings is not None:
        save_frequencies_to_postgres(data, settings)
        print("Saved daily color frequencies to PostgreSQL.")


if __name__ == "__main__":
    main()
