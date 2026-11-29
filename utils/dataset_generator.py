from pathlib import Path
import argparse


def generate_dataset(output_dir, file_count):
    output_dir = Path(output_dir)

    matched_dir = output_dir / "matched"
    clean_dir = output_dir / "clean"

    matched_dir.mkdir(parents=True, exist_ok=True)
    clean_dir.mkdir(parents=True, exist_ok=True)

    matched_count = 0
    clean_count = 0

    for i in range(1, file_count + 1):

        # Har 10th file mein harmless test pattern
        if i % 10 == 0:
            file_path = matched_dir / f"matched_{i:06d}.txt"
            content = (
                f"Training sample {i}\n"
                "SUSPICIOUS_TEST_PATTERN\n"
                "Synthetic YARA benchmark file.\n"
            )
            matched_count += 1

        else:
            file_path = clean_dir / f"clean_{i:06d}.txt"
            content = (
                f"Training sample {i}\n"
                "This is a normal synthetic training file.\n"
            )
            clean_count += 1

        file_path.write_text(content, encoding="utf-8")

    print("\n===== DATASET GENERATION REPORT =====")
    print("Dataset:", output_dir)
    print("Total Files:", file_count)
    print("Expected MATCH files:", matched_count)
    print("Expected CLEAN files:", clean_count)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate harmless synthetic YARA benchmark files"
    )

    parser.add_argument("--count", type=int, required=True)
    parser.add_argument("--output", type=str, required=True)

    args = parser.parse_args()

    if args.count < 1:
        parser.error("--count must be greater than zero")

    generate_dataset(args.output, args.count)
