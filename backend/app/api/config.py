# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Corax CoLAB

from flask import Blueprint, jsonify
from app.config import AVAILABLE_LLMS

bp = Blueprint("config", __name__, url_prefix="/api/v1/config")


@bp.route("/llm_providers", methods=["GET"])
def get_llm_providers():
    providers = []
    for provider_id, provider_info in AVAILABLE_LLMS.items():
        providers.append({"id": provider_id, "name": provider_info["name"]})
    return jsonify({"status": "success", "data": {"providers": providers}})
