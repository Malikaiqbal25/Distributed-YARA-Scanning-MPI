from pathlib import Path
import argparse

MARKER = "SUSPICIOUS_TEST_PATTERN"


def generate_dataset(output_dir, matched_count=50, clean_count=950):
    output_dir = Path(output_dir)

    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(
            f"{output_dir} already contains files. "
            "Choose another output folder."
        )

    matched_dir = output_dir / "matched"
    clean_dir = output_dir / "clean"

    matched_dir.mkdir(parents=True, exist_ok=True)
    clean_dir.mkdir(parents=True, exist_ok=True)

    for i in range(1, matched_count + 1):
        content = (
            "Synthetic YARA test file.\n"
            f"{MARKER}\n"
            f"Test file number: {i}\n"
        )
        (matched_dir / f"match_{i:03}.txt").write_text(
            content, encoding="utf-8"
        )

    for i in range(1, clean_count + 1):
        content = (
            "This is a harmless synthetic clean test file.\n"
            f"Test file number: {i}\n"
            "No detection marker is included.\n"
        )
        (clean_dir / f"clean_{i:03}.txt").write_text(
            content, encoding="utf-8"
        )

    print("\nTest dataset generated successfully!")
    print(f"Output folder: {output_dir}")
    print(f"MATCH files: {matched_count}")
    print(f"NO MATCH files: {clean_count}")
    print(f"Total files: {matched_count + clean_count}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate harmless synthetic YARA test files."
    )
    parser.add_argument(
        "--output",
        default="dataset/generated_test",
        help="Output directory"
    )
    parser.add_argument("--matched", type=int, default=50)
    parser.add_argument("--clean", type=int, default=950)

    args = parser.parse_args()

    if args.matched < 0 or args.clean < 0:
        parser.error("File counts cannot be negative.")

    if args.matched + args.clean == 0:
        parser.error("At least one test file must be generated.")

    generate_dataset(args.output, args.matched, args.clean)
