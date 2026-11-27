# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Corax CoLAB

"""
Report APIrouting
Provides simulation report generation, acquisition, dialogue and other interfaces
"""

import os
import traceback
import threading
from flask import request, jsonify, send_file

from . import report_bp
from ..utils.security import is_safe_id
from ..services.report_agent import ReportAgent, ReportManager, ReportStatus
from ..services.simulation_manager import SimulationManager
from ..models.project import ProjectManager
from ..models.task import TaskManager, TaskStatus
from ..utils.logger import get_logger

logger = get_logger("hivemind.api.report")


# ============== Report generation interface ==============


@report_bp.route("/generate", methods=["POST"])
def generate_report():
    """
    Generate simulation analysis report (asynchronous task)

    This is a time-consuming operation and the interface will return immediatelytask_id
    use GET /api/report/generate/status Query progress

    ask(JSON
        {
            "simulation_id": "<simulation_id>",    // Required, simulateID
            "force_regenerate": false        // Optional, force a regeneration
        }

    return:
        {
            "success": true,
            "data": {
                "simulation_id": "<simulation_id>",
                "task_id": "<task_id>",
                "status": "generating",
                "message": "Report generation task started"
            }
        }
    """
    try:
        data = request.get_json() or {}

        simulation_id = data.get("simulation_id")
        if not simulation_id:
            return jsonify(
                {"success": False, "error": "please provide simulation_id"}
            ), 400

        force_regenerate = data.get("force_regenerate", False)

        # Get simulation information
        manager = SimulationManager()
        state = manager.get_simulation(simulation_id)

        if not state:
            return jsonify(
                {
                    "success": False,
                    "error": f"Simulation does not exist: {simulation_id}",
                }
            ), 404

        # Check if there is already a report
        if not force_regenerate:
            existing_report = ReportManager.get_report_by_simulation(simulation_id)
            if existing_report and existing_report.status == ReportStatus.COMPLETED:
                return jsonify(
                    {
                        "success": True,
                        "data": {
                            "simulation_id": simulation_id,
                            "report_id": existing_report.report_id,
                            "status": "completed",
                            "message": "Report already exists",
                            "already_generated": True,
                        },
                    }
                )

        # Get project information
        project = ProjectManager.get_project(state.project_id)
        if not project:
            return jsonify(
                {
                    "success": False,
                    "error": f"Project does not exist: {state.project_id}",
                }
            ), 404

        graph_id = state.graph_id or project.graph_id
        if not graph_id:
            return jsonify(
                {
                    "success": False,
                    "error": "missing mapID, please make sure you have built the graph",
                }
            ), 400

        simulation_requirement = project.simulation_requirement
        if not simulation_requirement:
            return jsonify(
                {
                    "success": False,
                    "error": "Missing simulation requirement description",
                }
            ), 400

        # Generate in advance report_id, so that it can be returned to the front end immediately
        import uuid

        report_id = f"report_{uuid.uuid4().hex[:12]}"

        # Create an asynchronous task
        task_manager = TaskManager()
        task_id = task_manager.create_task(
            task_type="report_generate",
            metadata={
                "simulation_id": simulation_id,
                "graph_id": graph_id,
                "report_id": report_id,
            },
        )

        # Define background tasks
        def run_generate():
            try:
                task_manager.update_task(
                    task_id,
                    status=TaskStatus.PROCESSING,
                    progress=0,
                    message="initializationReport Agent...",
                )

                # createReport Agent
                agent = ReportAgent(
                    graph_id=graph_id,
                    simulation_id=simulation_id,
                    simulation_requirement=simulation_requirement,
                )

                # Progress callback
                def progress_callback(stage, progress, message):
                    task_manager.update_task(
                        task_id, progress=progress, message=f"[{stage}] {message}"
                    )

                # Generate a report (passing in a pre-generated report_id
                report = agent.generate_report(
                    progress_callback=progress_callback, report_id=report_id
                )

                # save report
                ReportManager.save_report(report)

                if report.status == ReportStatus.COMPLETED:
                    task_manager.complete_task(
                        task_id,
                        result={
                            "report_id": report.report_id,
                            "simulation_id": simulation_id,
                            "status": "completed",
                        },
                    )
                else:
                    task_manager.fail_task(
                        task_id, report.error or "Report generation failed"
                    )

            except Exception as e:
                logger.error(f"Report generation failed: {str(e)}")
                task_manager.fail_task(task_id, str(e))

        # Start background thread
        thread = threading.Thread(target=run_generate, daemon=True)
        thread.start()

        return jsonify(
            {
                "success": True,
                "data": {
                    "simulation_id": simulation_id,
                    "report_id": report_id,
                    "task_id": task_id,
                    "status": "generating",
                    "message": "The report generation task has been started, please pass /api/report/generate/status Query progress",
                    "already_generated": False,
                },
            }
        )

    except Exception as e:
        logger.error(f"Failed to start report generation task: {str(e)}")
        return jsonify(
            {"success": False, "error": str(e), "traceback": traceback.format_exc()}
        ), 500


@report_bp.route("/generate/status", methods=["POST"])
def get_generate_status():
    """
    Query report generation task progress

    ask(JSON
        {
            "task_id": "<task_id>",         // Optional,generatereturnedtask_id
            "simulation_id": "<simulation_id>"     // Optional, simulateID
        }

    return:
        {
            "success": true,
            "data": {
                "task_id": "<task_id>",
                "status": "processing|completed|failed",
                "progress": 45,
                "message": "..."
            }
        }
    """
    try:
        data = request.get_json() or {}

        task_id = data.get("task_id")
        simulation_id = data.get("simulation_id")

        # if providedsimulation_id, first check whether there is a completed report
        if simulation_id:
            existing_report = ReportManager.get_report_by_simulation(simulation_id)
            if existing_report and existing_report.status == ReportStatus.COMPLETED:
                return jsonify(
                    {
                        "success": True,
                        "data": {
                            "simulation_id": simulation_id,
                            "report_id": existing_report.report_id,
                            "status": "completed",
                            "progress": 100,
                            "message": "Report generated",
                            "already_completed": True,
                        },
                    }
                )

        if not task_id:
            return jsonify(
                {"success": False, "error": "please provide task_id or simulation_id"}
            ), 400

        task_manager = TaskManager()
        task = task_manager.get_task(task_id)

        if not task:
            return jsonify(
                {"success": False, "error": f"Task does not exist: {task_id}"}
            ), 404

        return jsonify({"success": True, "data": task.to_dict()})

    except Exception as e:
        logger.error(f"Failed to query task status: {str(e)}")
        return jsonify({"success": False, "error": str(e)}), 500


# ============== Report acquisition interface ==============


@report_bp.route("/<report_id>", methods=["GET"])
def get_report(report_id: str):
    if not is_safe_id(report_id):
        return jsonify({"success": False, "error": "Invalid ID format"}), 400

    """
    Get report details

    return:
        {
            "success": true,
            "data": {
                "report_id": "<report_id>",
                "simulation_id": "<simulation_id>",
                "status": "completed",
                "outline": {...},
                "markdown_content": "...",
                "created_at": "...",
                "completed_at": "..."
            }
        }
    """
    try:
        report = ReportManager.get_report(report_id)

        if not report:
            return jsonify(
                {"success": False, "error": f"Report does not exist: {report_id}"}
            ), 404

        return jsonify({"success": True, "data": report.to_dict()})

    except Exception as e:
        logger.error(f"Failed to get report: {str(e)}")
        return jsonify(
            {"success": False, "error": str(e), "traceback": traceback.format_exc()}
        ), 500


@report_bp.route("/by-simulation/<simulation_id>", methods=["GET"])
def get_report_by_simulation(simulation_id: str):
    if not is_safe_id(simulation_id):
        return jsonify({"success": False, "error": "Invalid ID format"}), 400

    """
    According to simulationIDGet report

    return:
        {
            "success": true,
            "data": {
                "report_id": "<report_id>",
                ...
            }
        }
    """
    try:
        report = ReportManager.get_report_by_simulation(simulation_id)

        if not report:
            return jsonify(
                {
                    "success": False,
                    "error": f"There is no report yet for this simulation: {simulation_id}",
                    "has_report": False,
                }
            ), 404

        return jsonify({"success": True, "data": report.to_dict(), "has_report": True})

    except Exception as e:
        logger.error(f"Failed to get report: {str(e)}")
        return jsonify(
            {"success": False, "error": str(e), "traceback": traceback.format_exc()}
        ), 500


@report_bp.route("/list", methods=["GET"])
def list_reports():
    """
    list all reports

    Queryparameter:
        simulation_id: Press AnalogIDFilter (optional)
        limit: Return quantity limit (default50

    return:
        {
            "success": true,
            "data": [...],
            "count": 10
        }
    """
    try:
        simulation_id = request.args.get("simulation_id")
        limit = request.args.get("limit", 50, type=int)

        reports = ReportManager.list_reports(simulation_id=simulation_id, limit=limit)

        return jsonify(
            {
                "success": True,
                "data": [r.to_dict() for r in reports],
                "count": len(reports),
            }
        )

    except Exception as e:
        logger.error(f"Listing reports failed: {str(e)}")
        return jsonify(
            {"success": False, "error": str(e), "traceback": traceback.format_exc()}
        ), 500


@report_bp.route("/<report_id>/download", methods=["GET"])
def download_report(report_id: str):
    """
    Download report (MarkdownFormat)

    returnMarkdowndocument
    """
    try:
        if not is_safe_id(report_id):
            return jsonify(
                {"success": False, "message": "Invalid report_id format"}
            ), 400

        report = ReportManager.get_report(report_id)

        if not report:
            return jsonify(
                {"success": False, "error": f"Report does not exist: {report_id}"}
            ), 404

        md_path = ReportManager._get_report_markdown_path(report_id)

        if not os.path.exists(md_path):
            # ifMDThe file does not exist and a temporary file is generated.
            import tempfile

            with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
                f.write(report.markdown_content)
                temp_path = f.name

            return send_file(
                temp_path, as_attachment=True, download_name=f"{report_id}.md"
            )

        return send_file(md_path, as_attachment=True, download_name=f"{report_id}.md")

    except Exception as e:
        logger.error(f"Download report failed: {str(e)}")
        return jsonify(
            {"success": False, "error": str(e), "traceback": traceback.format_exc()}
        ), 500


@report_bp.route("/<report_id>", methods=["DELETE"])
def delete_report(report_id: str):
    if not is_safe_id(report_id):
        return jsonify({"success": False, "error": "Invalid ID format"}), 400

    """Delete report"""
    try:
        success = ReportManager.delete_report(report_id)

        if not success:
            return jsonify(
                {"success": False, "error": f"Report does not exist: {report_id}"}
            ), 404

        return jsonify({"success": True, "message": f"Report deleted: {report_id}"})

    except Exception as e:
        logger.error(f"Delete report failed: {str(e)}")
        return jsonify(
            {"success": False, "error": str(e), "traceback": traceback.format_exc()}
        ), 500


# ============== Report Agentconversational interface ==============


@report_bp.route("/chat", methods=["POST"])
def chat_with_report_agent():
    """
    andReport Agentdialogue

    Report AgentSearch tools can be used to answer questions during conversations

    ask(JSON
        {
            "simulation_id": "<simulation_id>",        // Required, simulateID
            "message": "Please explain the trend of public opinion",    // Required, user message
            "chat_history": [                   // Optional, conversation history
                {"role": "user", "content": "..."},
                {"role": "assistant", "content": "..."}
            ]
        }

    return:
        {
            "success": true,
            "data": {
                "response": "Agentreply...",
                "tool_calls": [List of tools called],
                "sources": [Source of information]
            }
        }
    """
    try:
        data = request.get_json() or {}

        simulation_id = data.get("simulation_id")
        message = data.get("message")
        chat_history = data.get("chat_history", [])

        if not simulation_id:
            return jsonify(
                {"success": False, "error": "please provide simulation_id"}
            ), 400

        if not message:
            return jsonify({"success": False, "error": "please provide message"}), 400

        # Get simulation and project information
        manager = SimulationManager()
        state = manager.get_simulation(simulation_id)

        if not state:
            return jsonify(
                {
                    "success": False,
                    "error": f"Simulation does not exist: {simulation_id}",
                }
            ), 404

        project = ProjectManager.get_project(state.project_id)
        if not project:
            return jsonify(
                {
                    "success": False,
                    "error": f"Project does not exist: {state.project_id}",
                }
            ), 404

        graph_id = state.graph_id or project.graph_id
        if not graph_id:
            return jsonify({"success": False, "error": "missing mapID"}), 400

        simulation_requirement = project.simulation_requirement or ""

        # createAgentand have a conversation
        agent = ReportAgent(
            graph_id=graph_id,
            simulation_id=simulation_id,
            simulation_requirement=simulation_requirement,
        )

        result = agent.chat(message=message, chat_history=chat_history)

        return jsonify({"success": True, "data": result})

    except Exception as e:
        logger.error(f"Conversation failed: {str(e)}")
        return jsonify(
            {"success": False, "error": str(e), "traceback": traceback.format_exc()}
        ), 500


# ============== Report progress and chapter interface ==============


@report_bp.route("/<report_id>/progress", methods=["GET"])
def get_report_progress(report_id: str):
    if not is_safe_id(report_id):
        return jsonify({"success": False, "error": "Invalid ID format"}), 400

    """
    Get report generation progress (real-time)

    return:
        {
            "success": true,
            "data": {
                "status": "generating",
                "progress": 45,
                "message": "Generating chapters: Key findings",
                "current_section": "Key findings",
                "completed_sections": ["executive summary", "Analog background"],
                "updated_at": "2025-12-09T..."
            }
        }
    """
    try:
        progress = ReportManager.get_progress(report_id)

        if not progress:
            return jsonify(
                {
                    "success": False,
                    "error": f"Report does not exist or progress information is not available: {report_id}",
                }
            ), 404

        return jsonify({"success": True, "data": progress})

    except Exception as e:
        logger.error(f"Failed to get report progress: {str(e)}")
        return jsonify(
            {"success": False, "error": str(e), "traceback": traceback.format_exc()}
        ), 500


@report_bp.route("/<report_id>/sections", methods=["GET"])
def get_report_sections(report_id: str):
    if not is_safe_id(report_id):
        return jsonify({"success": False, "error": "Invalid ID format"}), 400

    """
    Get the generated chapter list (output in chapters)

    The front end can poll this interface to obtain the generated chapter content without waiting for the entire report to complete.

    return:
        {
            "success": true,
            "data": {
                "report_id": "<report_id>",
                "sections": [
                    {
                        "filename": "section_01.md",
                        "section_index": 1,
                        "content": "## executive summary\\n\\n..."
                    },
                    ...
                ],
                "total_sections": 3,
                "is_complete": false
            }
        }
    """
    try:
        sections = ReportManager.get_generated_sections(report_id)

        # Get report status
        report = ReportManager.get_report(report_id)
        is_complete = report is not None and report.status == ReportStatus.COMPLETED

        return jsonify(
            {
                "success": True,
                "data": {
                    "report_id": report_id,
                    "sections": sections,
                    "total_sections": len(sections),
                    "is_complete": is_complete,
                },
            }
        )

    except Exception as e:
        logger.error(f"Failed to get chapter list: {str(e)}")
        return jsonify(
            {"success": False, "error": str(e), "traceback": traceback.format_exc()}
        ), 500


@report_bp.route("/<report_id>/section/<int:section_index>", methods=["GET"])
def get_single_section(report_id: str, section_index: int):
    if not is_safe_id(report_id):
        return jsonify({"success": False, "error": "Invalid ID format"}), 400

    """
    Get the content of a single chapter

    return:
        {
            "success": true,
            "data": {
                "filename": "section_01.md",
                "content": "## executive summary\\n\\n..."
            }
        }
    """
    try:
        section_path = ReportManager._get_section_path(report_id, section_index)

        if not os.path.exists(section_path):
            return jsonify(
                {
                    "success": False,
                    "error": f"Chapter does not exist: section_{section_index:02d}.md",
                }
            ), 404

        with open(section_path, "r", encoding="utf-8") as f:
            content = f.read()

        return jsonify(
            {
                "success": True,
                "data": {
                    "filename": f"section_{section_index:02d}.md",
                    "section_index": section_index,
                    "content": content,
                },
            }
        )

    except Exception as e:
        logger.error(f"Failed to obtain chapter content: {str(e)}")
        return jsonify(
            {"success": False, "error": str(e), "traceback": traceback.format_exc()}
        ), 500


# ============== Report status check interface ==============


@report_bp.route("/check/<simulation_id>", methods=["GET"])
def check_report_status(simulation_id: str):
    if not is_safe_id(simulation_id):
        return jsonify({"success": False, "error": "Invalid ID format"}), 400

    """
    Check if the simulation has reports, and the reporting status

    Used by the front end to determine whether to unlockInterviewFunction

    return:
        {
            "success": true,
            "data": {
                "simulation_id": "<simulation_id>",
                "has_report": true,
                "report_status": "completed",
                "report_id": "<report_id>",
                "interview_unlocked": true
            }
        }
    """
    try:
        report = ReportManager.get_report_by_simulation(simulation_id)

        has_report = report is not None
        report_status = report.status.value if report else None
        report_id = report.report_id if report else None

        # Unlocked only after report is completedinterview
        interview_unlocked = has_report and report.status == ReportStatus.COMPLETED

        return jsonify(
            {
                "success": True,
                "data": {
                    "simulation_id": simulation_id,
                    "has_report": has_report,
                    "report_status": report_status,
                    "report_id": report_id,
                    "interview_unlocked": interview_unlocked,
                },
            }
        )

    except Exception as e:
        logger.error(f"Check report status failed: {str(e)}")
        return jsonify(
            {"success": False, "error": str(e), "traceback": traceback.format_exc()}
        ), 500


# ============== Agent Log interface ==============


@report_bp.route("/<report_id>/agent-log", methods=["GET"])
def get_agent_log(report_id: str):
    if not is_safe_id(report_id):
        return jsonify({"success": False, "error": "Invalid ID format"}), 400

    """
    get Report Agent detailed execution log

    Get real-time access to every step of the report generation process, including:
    - Reporting begins, planning begins/Finish
    - The beginning of each chapter, tool call,LLMresponse, completion
    - Report completion or failure

    Queryparameter:
        from_line: Which line to start reading from (optional, default0, for incremental acquisition)

    return:
        {
            "success": true,
            "data": {
                "logs": [
                    {
                        "timestamp": "2025-12-13T...",
                        "elapsed_seconds": 12.5,
                        "report_id": "<report_id>",
                        "action": "tool_call",
                        "stage": "generating",
                        "section_title": "executive summary",
                        "section_index": 1,
                        "details": {
                            "tool_name": "insight_forge",
                            "parameters": {...},
                            ...
                        }
                    },
                    ...
                ],
                "total_lines": 25,
                "from_line": 0,
                "has_more": false
            }
        }
    """
    try:
        from_line = request.args.get("from_line", 0, type=int)

        log_data = ReportManager.get_agent_log(report_id, from_line=from_line)

        return jsonify({"success": True, "data": log_data})

    except Exception as e:
        logger.error(f"getAgentLog failed: {str(e)}")
        return jsonify(
            {"success": False, "error": str(e), "traceback": traceback.format_exc()}
        ), 500


@report_bp.route("/<report_id>/agent-log/stream", methods=["GET"])
def stream_agent_log(report_id: str):
    if not is_safe_id(report_id):
        return jsonify({"success": False, "error": "Invalid ID format"}), 400

    """
    get complete Agent Log (get all at once)

    return:
        {
            "success": true,
            "data": {
                "logs": [...],
                "count": 25
            }
        }
    """
    try:
        logs = ReportManager.get_agent_log_stream(report_id)

        return jsonify({"success": True, "data": {"logs": logs, "count": len(logs)}})

    except Exception as e:
        logger.error(f"getAgentLog failed: {str(e)}")
        return jsonify(
            {"success": False, "error": str(e), "traceback": traceback.format_exc()}
        ), 500


# ============== Console log interface ==============


@report_bp.route("/<report_id>/console-log", methods=["GET"])
def get_console_log(report_id: str):
    if not is_safe_id(report_id):
        return jsonify({"success": False, "error": "Invalid ID format"}), 400

    """
    get Report Agent console output log

    Get console output during report generation in real time (INFOWARNINGwait),
    This is related to agent-log The structure returned by the interface JSON The logs are different,
    It is a console style log in plain text format.

    Queryparameter:
        from_line: Which line to start reading from (optional, default0, for incremental acquisition)

    return:
        {
            "success": true,
            "data": {
                "logs": [
                    "[19:46:14] INFO: Search completed: turn up 15 relevant facts",
                    "[19:46:14] INFO: Graph search: graph_id=xxx, query=...",
                    ...
                ],
                "total_lines": 100,
                "from_line": 0,
                "has_more": false
            }
        }
    """
    try:
        from_line = request.args.get("from_line", 0, type=int)

        log_data = ReportManager.get_console_log(report_id, from_line=from_line)

        return jsonify({"success": True, "data": log_data})

    except Exception as e:
        logger.error(f"Failed to get console log: {str(e)}")
        return jsonify(
            {"success": False, "error": str(e), "traceback": traceback.format_exc()}
        ), 500


@report_bp.route("/<report_id>/console-log/stream", methods=["GET"])
def stream_console_log(report_id: str):
    if not is_safe_id(report_id):
        return jsonify({"success": False, "error": "Invalid ID format"}), 400

    """
    Get the complete console log (get it all at once)

    return:
        {
            "success": true,
            "data": {
                "logs": [...],
                "count": 100
            }
        }
    """
    try:
        logs = ReportManager.get_console_log_stream(report_id)

        return jsonify({"success": True, "data": {"logs": logs, "count": len(logs)}})

    except Exception as e:
        logger.error(f"Failed to get console log: {str(e)}")
        return jsonify(
            {"success": False, "error": str(e), "traceback": traceback.format_exc()}
        ), 500


# ============== Tool calling interface (for debugging)==============


@report_bp.route("/tools/search", methods=["POST"])
def search_graph_tool():
    """
    Graph search tool interface (for debugging)

    ask(JSON
        {
            "graph_id": "<graph_id>",
            "query": "search query",
            "limit": 10
        }
    """
    try:
        data = request.get_json() or {}

        graph_id = data.get("graph_id")
        query = data.get("query")
        limit = data.get("limit", 10)

        if not graph_id or not query:
            return jsonify(
                {"success": False, "error": "please provide graph_id and query"}
            ), 400

        from ..services.zep_tools import ZepToolsService

        tools = ZepToolsService()
        result = tools.search_graph(graph_id=graph_id, query=query, limit=limit)

        return jsonify({"success": True, "data": result.to_dict()})

    except Exception as e:
        logger.error(f"Graph search failed: {str(e)}")
        return jsonify(
            {"success": False, "error": str(e), "traceback": traceback.format_exc()}
        ), 500


@report_bp.route("/tools/statistics", methods=["POST"])
def get_graph_statistics_tool():
    """
    Graph statistics tool interface (for debugging)

    ask(JSON
        {
            "graph_id": "<graph_id>"
        }
    """
    try:
        data = request.get_json() or {}

        graph_id = data.get("graph_id")

        if not graph_id:
            return jsonify({"success": False, "error": "please provide graph_id"}), 400

        from ..services.zep_tools import ZepToolsService

        tools = ZepToolsService()
        result = tools.get_graph_statistics(graph_id)

        return jsonify({"success": True, "data": result})

    except Exception as e:
        logger.error(f"Failed to obtain graph statistics: {str(e)}")
        return jsonify(
            {"success": False, "error": str(e), "traceback": traceback.format_exc()}
        ), 500
