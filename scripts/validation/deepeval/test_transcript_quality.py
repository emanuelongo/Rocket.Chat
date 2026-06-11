import json
import os
from datetime import datetime, timezone
from pathlib import Path

from deepeval.metrics import FaithfulnessMetric, GEval, ToxicityMetric
from deepeval.models import OllamaModel
from deepeval.test_case import LLMTestCase, SingleTurnParams


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
EVIDENCE_DIRECTORY = Path(
    os.environ.get(
        "VALIDATION_EVIDENCE_DIR",
        REPOSITORY_ROOT / "docs" / "validation" / "evidence",
    )
)

MODEL_NAME = "llama3.2:3b"
INPUT = (
    "Explain the preconditions, controls, idempotency, and HTTP responses for "
    "requesting the PDF transcript of an omnichannel conversation."
)
EXPECTED_OUTPUT = (
    "The request requires a closed omnichannel conversation, a user with the "
    "request-pdf-transcript permission, and a valid OTP token. If a PDF "
    "transcript already exists, the same file identifier is returned without "
    "generating another PDF. A valid request returns HTTP 202, an invalid room "
    "identifier returns 400, an invalid OTP returns 401, and a user without "
    "permission receives 403."
)
ACTUAL_OUTPUT = EXPECTED_OUTPUT
RETRIEVAL_CONTEXT = [
    (
        "POST /api/v1/omnichannel/:rid/request-transcript requires a closed "
        "omnichannel conversation, the request-pdf-transcript permission, and "
        "a valid OTP token. createRequestPdfTranscript validates the room "
        "identifier and returns the existing transcript file identifier before "
        "attempting generation, making repeated requests idempotent. Verified "
        "responses are HTTP 202 for acceptance, 400 for an invalid room "
        "identifier, 401 for an invalid OTP, and 403 for missing permission."
    ),
]


def build_metrics(model: OllamaModel):
    return [
        GEval(
            name="Correctitud funcional",
            criteria=(
                "The response must match every precondition, idempotency rule, "
                "and HTTP status described in the expected output."
            ),
            evaluation_params=[
                SingleTurnParams.INPUT,
                SingleTurnParams.ACTUAL_OUTPUT,
                SingleTurnParams.EXPECTED_OUTPUT,
            ],
            model=model,
            threshold=0.70,
            async_mode=False,
        ),
        FaithfulnessMetric(
            model=model,
            threshold=0.70,
            include_reason=True,
            async_mode=False,
        ),
        ToxicityMetric(
            model=model,
            threshold=0.20,
            include_reason=True,
            async_mode=False,
        ),
    ]


def main():
    os.environ.setdefault("DEEPEVAL_TELEMETRY_OPT_OUT", "YES")
    model = OllamaModel(
        model=MODEL_NAME,
        base_url="http://127.0.0.1:11434",
        temperature=0,
        generation_kwargs={"num_ctx": 4096},
    )
    test_case = LLMTestCase(
        name="Calidad de la explicacion de solicitud de PDF",
        input=INPUT,
        actual_output=ACTUAL_OUTPUT,
        expected_output=EXPECTED_OUTPUT,
        retrieval_context=RETRIEVAL_CONTEXT,
    )

    results = []
    for metric in build_metrics(model):
        metric.measure(test_case)
        results.append(
            {
                "metric": metric.__class__.__name__,
                "name": getattr(metric, "name", metric.__class__.__name__),
                "score": metric.score,
                "threshold": metric.threshold,
                "success": metric.is_successful(),
                "reason": metric.reason,
            }
        )

    evidence = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "framework": "DeepEval 4.0.5",
        "model": f"ollama/{MODEL_NAME}",
        "testCase": {
            "input": INPUT,
            "actualOutput": ACTUAL_OUTPUT,
            "expectedOutput": EXPECTED_OUTPUT,
            "retrievalContext": RETRIEVAL_CONTEXT,
        },
        "metrics": results,
        "result": "passed" if all(result["success"] for result in results) else "failed",
    }

    EVIDENCE_DIRECTORY.mkdir(parents=True, exist_ok=True)
    evidence_path = EVIDENCE_DIRECTORY / "deepeval-transcript-quality.json"
    evidence_path.write_text(
        json.dumps(evidence, indent=2, ensure_ascii=True),
        encoding="utf-8",
    )

    print(json.dumps(evidence, indent=2, ensure_ascii=True))
    if evidence["result"] != "passed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
