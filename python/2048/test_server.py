import importlib
import threading
import unittest
from unittest.mock import patch

import pygame

server = importlib.import_module("2048_server")


class ServerTests(unittest.TestCase):
    def test_quitting_window_does_not_keep_server_alive(self):
        # Simulate a long-running HTTP server without binding a port.
        started = threading.Event()
        stop = threading.Event()
        workers = []

        def serve():
            workers.append(threading.current_thread())
            started.set()
            stop.wait(5)

        def close_window():
            self.assertTrue(started.wait(2))
            return [pygame.event.Event(pygame.QUIT)]

        try:
            with patch.object(server, "run_flask", serve), patch.object(
                pygame.event, "get", close_window
            ):
                server.main()
            self.assertTrue(workers[0].daemon)
            self.assertFalse(pygame.get_init())
        finally:
            stop.set()
            for worker in workers:
                worker.join(2)
            pygame.quit()

    def test_api_uses_engine_and_preserves_response_fields(self):
        with server.app.test_client() as client:
            start = client.post("/start")
            self.assertEqual(start.status_code, 201)
            self.assertEqual(set(start.json), {"game_id", "score", "state", "status", "total_moves"})
            game = server.game_instance
            game.grid = [[2, 2, 0, 0]] + [[0]*4 for _ in range(3)]
            response = client.post("/move", query_string={"game_id": game.game_id},
                                   json={"direction": "LEFT"})
            self.assertTrue(response.json["moved"])
            self.assertEqual(response.json["score"], 4)
            self.assertEqual(response.json["total_moves"], 1)
            self.assertEqual(client.get("/state").json["state"], game.grid)
            self.assertEqual(client.get("/state?game_id=bad").status_code, 404)
