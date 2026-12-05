#!/usr/bin/env python3
"""Run Kodi's official add-on checker without downloading remote catalogs."""
import kodi_addon_checker.check_addon as checker
from kodi_addon_checker import ValidKodiVersions
from kodi_addon_checker.__main__ import main


class EmptyRepository:
    """Empty catalogue because dependency availability is resolved by Kodi."""

    def __contains__(self, addon_id):
        return False

    def find(self, addon_id):
        return None

    def rdepends(self, addon_id):
        return []


# Upstream checker downloads every official branch's catalogue before running
# local checks. Preserve all branch keys, but skip those network downloads.
checker.get_all_repo_addons = lambda: {
    branch: EmptyRepository() for branch in ValidKodiVersions
}

if __name__ == "__main__":
    main()
