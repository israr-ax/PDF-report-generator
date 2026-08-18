import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from app.queries import get_report_data
from app.render import render_pdf
from app import reports_store

app = FastAPI(title="PDF Report Generator")

REPORTS_DIR = "reports"
os.makedirs(REPORTS_DIR, exist_ok=True)


@app.get("/health")
def health():
    return {"status": "ok"}


class GenerateReportBody(BaseModel):
    force: bool = False


@app.post("/reports", status_code=201)
def generate_report(body: GenerateReportBody = GenerateReportBody()):
    """
    Runs the whole pipeline right here in the endpoint - query, render,
    save - and answers with the file's link. This takes a few seconds
    (the model call in A17 was the same story: the request just waits).

    Idempotency: unless force=true, a second request on the same day
    returns the ALREADY-generated report (200, not 201) instead of making
    a duplicate file. Same request twice -> one effect, one file.
    """
    if not body.force:
        existing = reports_store.find_todays_report()
        if existing:
            return JSONResponse(
                status_code=200,
                content={
                    "id": existing["id"],
                    "file": f"/reports/{existing['id']}/file",
                    "created_at": existing["created_at"],
                    "note": "A report was already generated today - returning it instead of making a duplicate.",
                },
            )

    data = get_report_data()
    # placeholder path; we need the real id first, so render after insert
    report = reports_store.insert_report(path="")
    output_path = os.path.join(REPORTS_DIR, f"{report['id']}.pdf")
    render_pdf(data, output_path)

    # now that the file actually exists, record its real path
    reports_store.update_report_path(report["id"], output_path)

    return {"id": report["id"], "file": f"/reports/{report['id']}/file"}


@app.get("/reports/{report_id}")
def get_report(report_id: int):
    report = reports_store.get_report(report_id)
    if report is None:
        raise HTTPException(status_code=404, detail=f"Report {report_id} not found")
    return {
        "id": report["id"],
        "created_at": report["created_at"],
        "file": f"/reports/{report_id}/file",
    }


@app.get("/reports/{report_id}/file")
def download_report(report_id: int):
    """
    The only endpoint that moves bytes - every other response here is a
    few bytes of JSON with a link. That's "store and link" in practice.
    """
    report = reports_store.get_report(report_id)
    if report is None:
        raise HTTPException(status_code=404, detail=f"Report {report_id} not found")
    if not os.path.exists(report["path"]):
        raise HTTPException(status_code=404, detail="Report file missing on disk")
    return FileResponse(report["path"], media_type="application/pdf",
                         filename=f"report-{report_id}.pdf")
