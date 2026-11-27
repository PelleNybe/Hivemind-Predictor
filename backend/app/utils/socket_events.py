# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Corax CoLAB

from flask_socketio import SocketIO

socketio = SocketIO()


def init_app(app):
    socketio.init_app(app, cors_allowed_origins=app.config.get("CORS_ORIGINS", []))


# Basic event handler
@socketio.on("connect")
def test_connect():
    print("Client connected to real-time collaboration")


@socketio.on("disconnect")
def test_disconnect():
    print("Client disconnected")


def broadcast_simulation_update(data):
    """Broadcast simulation state updates to all connected clients."""
    socketio.emit("simulation_update", data)
