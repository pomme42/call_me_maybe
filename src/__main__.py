import sys

if __name__ == "__main__":
    try:
        from .main_helper import main

        main()
    except Exception as e:
        print(f"error while executing: {e}", file=sys.stderr)
        exit(1)
    except KeyboardInterrupt:
        print("KeyboardInterrupt", file=sys.stderr)
        exit(1)
