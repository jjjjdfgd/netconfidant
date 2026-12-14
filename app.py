"""Flask Web Dashboard for NetConfidant — L1 Support Self-Service Portal."""

from flask import Flask, render_template, request
from netconfidant.config import AppConfig
from netconfidant.workflow import run_automation_workflow
from netconfidant.yang_builder import ChangeRequest

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    defaults = ChangeRequest(
        ticket_id="TKT-2026-1042",
        engineer_name="L1-SE Golpe",
    )
    selected_mode = AppConfig.from_env().mode
    result = None
    error = None

    if request.method == "POST":
        selected_mode = request.form.get("mode", "sim").strip().lower()
        defaults = ChangeRequest(
            ticket_id=request.form.get("ticket_id", "").strip(),
            engineer_name=request.form.get("engineer_name", "").strip(),
            primary_interface=request.form.get("primary_interface", "GigabitEthernet1").strip(),
            new_description=request.form.get("new_description", "").strip(),
            loopback_interface=request.form.get("loopback_interface", "Loopback100").strip(),
            loopback_ip=request.form.get("loopback_ip", "").strip(),
            loopback_netmask=request.form.get("loopback_netmask", "255.255.255.255").strip(),
            loopback_enabled=request.form.get("loopback_enabled") == "true",
        )
        try:
            cfg = AppConfig.from_env(mode_override=selected_mode)
            result = run_automation_workflow(defaults, cfg)
        except Exception as exc:
            error = str(exc)

    return render_template(
        "index.html",
        form=defaults,
        selected_mode=selected_mode,
        result=result,
        error=error,
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050, debug=False)
