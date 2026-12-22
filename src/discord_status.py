"""
discord_status.py
    Show the game on the player's Discord profile, if Discord is available.
    Author: Bryan-Sowanna Ing
"""

import os
import sys

try:
    from pypresence import Presence, baseclient
    from pypresence.exceptions import PyPresenceException
except ModuleNotFoundError:
    Presence = None

CLIENT_ID = "1111927811419164682"


def find_discord(pipe=None):
    """
    Return the path of the Discord pipe on Windows, or None.

    pypresence checks it with os.path.exists(), which can return False
    even though the pipe exists.
    """
    prefix = f"discord-ipc-{'' if pipe is None else pipe}"
    for entry in os.scandir("\\\\.\\pipe\\"):
        if entry.name.startswith(prefix):
            return entry.path
    return None


class DiscordStatus:
    """Discord Rich Presence. Does nothing when Discord is missing or closed."""

    def __init__(self):
        self._rpc = None
        self._last_status = None

        if Presence is None:
            print("Module pypresence not found so the Discord RPC is not working")
            return
        if sys.platform == "win32":
            baseclient.get_ipc_path = find_discord
        try:
            rpc = Presence(CLIENT_ID)
            rpc.connect()
            self._rpc = rpc
        except (PyPresenceException, OSError) as error:
            print(f"Discord RPC disabled: {error}")

    @property
    def connected(self) -> bool:
        """Whether the status can be sent to Discord."""
        return self._rpc is not None

    def update(self, score: int, largest_tile: int, start_time: int) -> None:
        """Send the status to Discord if it changed since the last call."""
        status = (score, largest_tile, start_time)
        if not self.connected or status == self._last_status:
            return
        try:
            self._rpc.update(
                details="Un jeu de puzzle numérique addictif",
                state=f"Score : {score}",
                start=start_time,
                large_image="logo",
                large_text="Python-2048",
                small_image=str(largest_tile),
                small_text=f"Plus grand nombre : {largest_tile}",
                buttons=[
                    {
                        "label": "GitHub",
                        "url": "https://github.com/HowlingByte/Python-2048",
                    }
                ],
            )
            self._last_status = status
        except (PyPresenceException, OSError) as error:
            # Discord was closed: keep playing without it
            self._rpc = None
            print(f"Discord RPC disabled: {error}")
