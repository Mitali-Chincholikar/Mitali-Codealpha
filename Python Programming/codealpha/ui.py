"""Terminal presentation layer.

Every task talks to this module instead of calling print() directly, so the
output looks consistent across all four tasks and can be swapped out. If rich
is installed you get colour, panels and real tables; if it isn't, the plain
implementation produces the same information in plain ASCII.
"""

import sys

try:  # optional dependency
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table

    HAS_RICH = True
except ImportError:  # pragma: no cover - exercised on machines without rich
    HAS_RICH = False


class PlainUI:
    """No-dependency fallback. Same public methods as RichUI."""

    def __init__(self, stream=None):
        self.stream = stream or sys.stdout

    def _write(self, text=""):
        print(text, file=self.stream)

    def blank(self):
        self._write()

    def title(self, text, subtitle=None):
        width = max(len(text), len(subtitle) if subtitle else 0) + 4
        self._write("=" * width)
        self._write("  " + text)
        if subtitle:
            self._write("  " + subtitle)
        self._write("=" * width)

    def info(self, text):
        self._write(text)

    def success(self, text):
        self._write("[ok] " + text)

    def warn(self, text):
        self._write("[!] " + text)

    def error(self, text):
        self._write("[x] " + text)

    def dim(self, text):
        self._write(text)

    def table(self, headers, rows, title=None):
        if title:
            self._write(title)
        widths = [len(str(h)) for h in headers]
        for row in rows:
            for i, cell in enumerate(row):
                widths[i] = max(widths[i], len(str(cell)))

        line = "  ".join(str(h).ljust(widths[i]) for i, h in enumerate(headers))
        self._write(line)
        self._write("  ".join("-" * w for w in widths))
        for row in rows:
            self._write("  ".join(str(c).ljust(widths[i])
                                  for i, c in enumerate(row)))

    def ask(self, prompt, default=None):
        suffix = " [%s]" % default if default else ""
        try:
            answer = input("%s%s: " % (prompt, suffix))
        except (EOFError, KeyboardInterrupt):
            return None          # caller treats None as "no more input"
        answer = answer.strip()
        return answer if answer else (default or "")

    def pause(self, message="Press Enter to continue"):
        try:
            input(message + " ")
        except (EOFError, KeyboardInterrupt):
            pass


class RichUI(PlainUI):
    """Same interface, rendered with rich."""

    def __init__(self, stream=None):
        super().__init__(stream)
        self.console = Console()

    def _write(self, text=""):
        self.console.print(text)

    def title(self, text, subtitle=None):
        body = text if not subtitle else "%s\n[dim]%s[/dim]" % (text, subtitle)
        self.console.print(Panel(body, expand=False, border_style="cyan"))

    def info(self, text):
        self.console.print(text)

    def success(self, text):
        self.console.print("[green]OK[/green]  " + text)

    def warn(self, text):
        self.console.print("[yellow]![/yellow]   " + text)

    def error(self, text):
        self.console.print("[red]x[/red]   " + text)

    def dim(self, text):
        self.console.print("[dim]%s[/dim]" % text)

    def table(self, headers, rows, title=None):
        table = Table(title=title, header_style="bold cyan", show_lines=False)
        for header in headers:
            table.add_column(str(header))
        for row in rows:
            table.add_row(*[str(c) for c in row])
        self.console.print(table)

    def ask(self, prompt, default=None):
        suffix = " [dim](%s)[/dim]" % default if default else ""
        try:
            answer = self.console.input("[bold]%s[/bold]%s: " % (prompt, suffix))
        except (EOFError, KeyboardInterrupt):
            return None
        answer = answer.strip()
        return answer if answer else (default or "")

    def pause(self, message="Press Enter to continue"):
        try:
            self.console.input("[dim]%s[/dim] " % message)
        except (EOFError, KeyboardInterrupt):
            pass


def make_ui(use_rich=True):
    """Pick the best available implementation."""
    if use_rich and HAS_RICH:
        return RichUI()
    return PlainUI()
