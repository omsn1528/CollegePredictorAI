import re

def get_status(text):
    """
    Extracts the Status line from one page.

    Example:
    Status: Government Autonomous Home University : Autonomous Institute
    """

    for line in text.splitlines():

        line = line.strip()

        if line.startswith("Status:"):
            return line.replace("Status:", "").strip()

    return ""