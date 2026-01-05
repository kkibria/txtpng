import argparse
from pathlib import Path
from render import render

def validate_path(value):
    """Helper to check if the path exists during argument parsing."""
    path = Path(value)
    if not path.exists():
        raise argparse.ArgumentTypeError(f"The path '{value}' does not exist.")
    return path


def main():
    parser = argparse.ArgumentParser(description="Process a PNG file path.")
    
    # 1. Add a required positional argument
    # 'type=validate_path' runs our check automatically
    parser.add_argument(
        "filepath", 
        help="The path to the input file",
        type=validate_path 
    )

    # 2. Parse arguments
    args = parser.parse_args()

    # 3. Call the function with the path
    render(args.filepath)

if __name__ == "__main__":
    main()
