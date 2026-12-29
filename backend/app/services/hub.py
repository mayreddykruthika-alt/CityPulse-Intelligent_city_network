"""Connected dashboards (WebSocket clients)."""


class Hub:
    def __init__(self):
        self.clients = set()

    async def broadcast(self, message):
        for client in list(self.clients):
            try:
                await client.send_json(message)
            except Exception:      # a closed browser tab must not stop the others
                self.clients.discard(client)
