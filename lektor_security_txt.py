"""Generate /.well-known/security.txt (RFC 9116) for a Lektor site."""
import os
from datetime import datetime, timedelta, timezone

from lektor.pluginsystem import Plugin
from lektor.reporter import reporter

# (option in configs/security-txt.ini, field name in security.txt, is URI)
FIELDS = (
    ("contact", "Contact", True),
    ("encryption", "Encryption", True),
    ("acknowledgments", "Acknowledgments", True),
    ("preferred_languages", "Preferred-Languages", False),
    ("canonical", "Canonical", True),
    ("policy", "Policy", True),
    ("hiring", "Hiring", True),
)


def build_security_txt(options, now=None):
    """Return the file contents, or None when no contact is configured.

    Raises ValueError for values that would make the file invalid.
    """
    lines = []
    for option, field, is_uri in FIELDS:
        raw = str(options.get(option, "") or "")
        values = [raw.strip()] if option == "preferred_languages" else raw.split(",")
        for value in (v.strip() for v in values):
            if not value:
                continue
            if "\n" in value or "\r" in value:
                raise ValueError(f"{option}: line breaks are not allowed")
            if is_uri:
                if option == "contact" and "@" in value and ":" not in value:
                    value = "mailto:" + value
                if not value.startswith(("https://", "mailto:", "tel:", "openpgp4fpr:", "dns:")):
                    raise ValueError(f"{option}: {value!r} must be an https://, mailto: or tel: URI")
            lines.append(f"{field}: {value}")
    if not any(line.startswith("Contact: ") for line in lines):
        return None
    try:
        days = int(str(options.get("expires_days", "") or 180).strip())
    except ValueError:
        raise ValueError("expires_days: must be a whole number") from None
    if not 1 <= days <= 365:
        raise ValueError("expires_days: must be between 1 and 365")
    expires = (now or datetime.now(timezone.utc)) + timedelta(days=days)
    lines.append("Expires: " + expires.strftime("%Y-%m-%dT00:00:00Z"))
    return "\n".join(lines) + "\n"


class SecurityTxtPlugin(Plugin):
    name = "security-txt"
    description = "Generates /.well-known/security.txt (RFC 9116) for your Lektor site."

    # after-prune, not after-build-all: pruning removes files Lektor did not build.
    def on_after_prune(self, builder, **extra):
        options = self.get_config().section_as_dict("security")
        try:
            content = build_security_txt(options)
        except ValueError as error:
            reporter.report_generic(f"security-txt: {error}")
            return
        folder = os.path.join(builder.destination_path, ".well-known")
        target = os.path.join(folder, "security.txt")
        if content is None:
            reporter.report_generic("security-txt: no contact in configs/security-txt.ini, skipped")
            return
        os.makedirs(folder, exist_ok=True)
        with open(target, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
