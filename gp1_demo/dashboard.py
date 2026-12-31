"""Installed dashboard. Read only the collector's public projection."""
from . import projection, web


def main():
    with web.server(projection.VIEW, 8765, projection_only=True) as server:
        server.serve_forever()


if __name__ == "__main__":
    main()
