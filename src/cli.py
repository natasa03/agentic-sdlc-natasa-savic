"""Interactive ASCII-grid rover demo session.

Entry point: ``python -m src.cli``
"""

INTRO = "Mars Rover interactive session. Enter an empty line to quit."


def run_session(read=input, write=print):
    """Run the interactive session; an empty command line ends it."""
    write(INTRO)
    read("Commands (empty to quit): ")


if __name__ == "__main__":
    run_session()
