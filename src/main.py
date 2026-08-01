"""Main entry point script executing the submission pipeline and generating output.csv."""

import sys
from pathlib import Path

# Ensure root directory is in sys.path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from src.pipelines.submission_pipeline import SubmissionPipeline
from src.utils.logger import get_logger

logger = get_logger("MainEntry")


def main():
    """Main execution function."""
    logger.info("Initializing WhatsApp Notification Router Pipeline...")
    try:
        pipeline = SubmissionPipeline()
        results = pipeline.run()

        print("\n" + "=" * 70)
        print(" PIPELINE EXECUTION SUMMARY")
        print("=" * 70)
        print(f"Run ID:                  {results.get('run_id')}")
        print(f"Messages Processed:      {results.get('total_messages_processed')}")
        print(f"Execution Duration:      {results.get('duration_seconds')}s")
        print(f"Validation Passed:       {results.get('validation_passed')}")
        print(f"Written Files:           {results.get('written_files')}")
        print("=" * 70 + "\n")

        if not results.get("validation_passed"):
            print("WARNING: Pipeline completed with validation warnings/errors. Check logs/execution_report.json")
            sys.exit(1)

        print("SUCCESS: Pipeline completed successfully. output.csv ready for competition submission.")
        sys.exit(0)

    except Exception as e:
        logger.error(f"Main execution failed: {str(e)}", exc_info=True)
        print(f"\nFATAL ERROR: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
