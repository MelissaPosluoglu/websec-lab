from websec_lab.assessment.engine import run_assessment


def main():
    report = run_assessment()

    print(report.model_dump_json(indent=2))


if __name__ == "__main__":
    main()