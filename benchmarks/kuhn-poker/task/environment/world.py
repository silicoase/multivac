"""Serve one match over three slot-specific sockets."""

import asyncio
import json
import os
from functools import partial
from pathlib import Path

from kuhn import HANDS, SEATS, Hand, deal_match


class Table:
    def __init__(self, deals):
        if len(deals) != HANDS:
            raise ValueError(f"Expected {HANDS} deals")
        self.hands = [Hand(i, deal) for i, deal in enumerate(deals, 1)]
        self.completed = []
        self.changed = asyncio.Condition()

    async def play(self, seat, command):
        async with self.changed:
            index = len(self.completed)
            if index == HANDS:
                if command != "wait":
                    raise ValueError("Match over")
                return {"type": "match_end", "seat": seat, **self.completed[-1]}

            hand = self.hands[index]
            if command != "wait":
                hand.act(seat, command)
                if not hand.pending:
                    self.completed.append(hand.result())
                    if len(self.completed) == HANDS:
                        # Never expose the full deal to a player, even after a fold.
                        records = [
                            dict(h, cards=src.cards) for h, src in zip(self.completed, self.hands)
                        ]
                        Path("match.json").write_text(json.dumps(records) + "\n")
                self.changed.notify_all()

            await self.changed.wait_for(lambda: not hand.pending or hand.pending[0] == seat)
            if hand.pending:
                return hand.observe(seat)
            event = "match_end" if index + 1 == HANDS else "hand_end"
            return {"type": event, "seat": seat, **self.completed[index]}

    async def handle(self, seat, reader, writer):
        try:
            command = (await reader.readline()).decode().strip()
            if not command:
                return
            try:
                response = await self.play(seat, command)
            except ValueError as error:
                response = {"error": str(error)}
            writer.write((json.dumps(response) + "\n").encode())
            await writer.drain()
        finally:
            writer.close()


async def main():
    fixed = os.getenv("KUHN_DEALS", "").split()
    table = Table(fixed or deal_match())
    async with asyncio.TaskGroup() as group:
        for seat in SEATS:
            path = Path(f"/{seat}/table")
            server = await asyncio.start_unix_server(partial(table.handle, seat), path)
            path.chmod(0o666)
            group.create_task(server.serve_forever())


if __name__ == "__main__":
    asyncio.run(main())
