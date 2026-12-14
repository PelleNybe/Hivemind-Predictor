# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Corax CoLAB

"""
HiveMind Predictor Backend - Flask
"""

import hmac
import os
import warnings

# inhibition multiprocessing resource_tracker warnings (from third-party libraries such as transformers
# Needs to be set before all other imports
warnings.filterwarnings("ignore", message=".*resource_tracker.*")

from flask import Flask, jsonify, request  # noqa: E402
from app.utils.socket_events import init_app as init_socketio  # noqa: E402
from flask_cors import CORS  # noqa: E402

from .config import Config  # noqa: E402
from .utils.logger import setup_logger, get_logger  # noqa: E402
from .utils.security import redact_sensitive_data  # noqa: E402


def create_app(config_class=Config):
    """FlaskApply factory function"""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # set upJSONEncoding: Make sure Western is displayed directly (instead of \uXXXX Format)
    # Flask >= 2.3 use app.json.ensure_ascii, older versions use JSON_AS_ASCII Configuration
    if hasattr(app, "json") and hasattr(app.json, "ensure_ascii"):
        app.json.ensure_ascii = False

    # Setup log
    logger = setup_logger("hivemind")

    # only in reloader Print startup information in child processes (avoid debug mode (print twice)
    is_reloader_process = os.environ.get("WERKZEUG_RUN_MAIN") == "true"
    debug_mode = app.config.get("DEBUG", False)
    should_log_startup = not debug_mode or is_reloader_process

    if should_log_startup:
        logger.info("=" * 50)
        logger.info("HiveMind Predictor Backend...")
        logger.info("=" * 50)

    # enableCORS - Securing origins to localhost frontend and specific domains to mitigate unauthorized cross-origin requests
    CORS(
        app,
        resources={r"/api/*": {"origins": app.config.get("CORS_ORIGINS", [])}},
    )

    # Register simulation process cleanup function (ensures all simulation processes are terminated when the server is shut down)
    from .services.simulation_runner import SimulationRunner

    SimulationRunner.register_cleanup()
    if should_log_startup:
        logger.info("Registered simulation process cleanup function")

    # Optional API access token guard for public/production deployments
    @app.before_request
    def enforce_access_token():
        expected = app.config.get("APP_ACCESS_TOKEN")
        if not expected or request.method == "OPTIONS" or not request.path.startswith("/api/"):
            return None
        auth_header = request.headers.get("Authorization", "")
        bearer = auth_header[7:].strip() if auth_header.startswith("Bearer ") else ""
        provided = bearer or request.headers.get("X-Access-Token", "").strip()
        if not provided or not hmac.compare_digest(provided, expected):
            return jsonify({"success": False, "error": "Unauthorized"}), 401
        return None

    # Request log middleware
    @app.before_request
    def log_request():
        logger = get_logger("hivemind.request")
        logger.debug(f"ask: {request.method} {request.path}")
        if request.content_type and "json" in request.content_type:
            try:
                body = request.get_json(silent=True)
                if body:
                    redacted_body = redact_sensitive_data(body)
                    logger.debug(f"Request body: {redacted_body}")
            except Exception:
                pass

    @app.after_request
    def log_response(response):
        logger = get_logger("hivemind.request")
        logger.debug(f"response: {response.status_code}")
        return response

    # Registration blueprint
    from .api import graph_bp, simulation_bp, report_bp
    from .api.config import bp as config_bp

    app.register_blueprint(graph_bp, url_prefix="/api/graph")
    app.register_blueprint(simulation_bp, url_prefix="/api/simulation")
    app.register_blueprint(report_bp, url_prefix="/api/report")
    app.register_blueprint(config_bp)

    # health check
    @app.route("/health")
    def health():
        import psutil

        mem = psutil.virtual_memory()
        return {
            "status": "ok",
            "service": "HiveMind Predictor Backend",
            "system": {
                "cpu_percent": psutil.cpu_percent(),
                "memory": {
                    "total_mb": mem.total / (1024 * 1024),
                    "used_mb": mem.used / (1024 * 1024),
                    "percent": mem.percent,
                },
            },
        }

    if should_log_startup:
        logger.info("HiveMind Predictor Backend")

    init_socketio(app)

    # Initialize and start system resource monitor
    from .utils.system_monitor import system_monitor

    system_monitor.start()
    return app
