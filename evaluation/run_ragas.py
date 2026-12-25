"""Score the RAG answers with RAGAS.

Run:  python -m evaluation.run_ragas --limit 3   (quick trial)
      python -m evaluation.run_ragas             (all questions)
"""

import argparse
import json
from pathlib import Path

from langchain_openai import ChatOpenAI
from ragas import EvaluationDataset, RunConfig, evaluate
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.llms import LangchainLLMWrapper
from ragas.metrics import (
    Faithfulness,
    LLMContextPrecisionWithReference,
    LLMContextRecall,
    ResponseRelevancy,
)

from app.agents.graph import UNKNOWN
from app.config.settings import settings
from app.rag.chain import generate, get_embeddings, retrieve

FOLDER = Path(__file__).parent


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, help="number of questions of each kind")
    args = parser.parse_args()

    text = (FOLDER / "testset.jsonl").read_text(encoding="utf-8")
    rows = [json.loads(line) for line in text.splitlines() if line.strip()]
    answerable = [r for r in rows if r["reference"]][: args.limit]
    unanswerable = [r for r in rows if not r["reference"]][: args.limit]

    samples = []
    for row in answerable:
        docs = retrieve(row["question"])
        answer = generate(row["question"], docs).split("Retrieved:")[0].strip()
        samples.append(
            {
                "user_input": row["question"],
                "response": answer,
                "retrieved_contexts": [d.page_content for d in docs],
                "reference": row["reference"],
            }
        )

    judge = ChatOpenAI(
        model=settings.eval_model_name or settings.llm_model_name,
        api_key=settings.openrouter_api_key,
        base_url=settings.base_url,
        temperature=0,
        timeout=settings.llm_timeout,
    )
    result = evaluate(
        EvaluationDataset.from_list(samples),
        metrics=[
            Faithfulness(),
            ResponseRelevancy(strictness=1),
            LLMContextPrecisionWithReference(),
            LLMContextRecall(),
        ],
        llm=LangchainLLMWrapper(judge),
        embeddings=LangchainEmbeddingsWrapper(get_embeddings()),
        run_config=RunConfig(max_workers=1, timeout=180),
    )
    result.to_pandas().to_csv(FOLDER / "results.csv", index=False, encoding="utf-8-sig")

    refused = sum(
        bool(UNKNOWN.match(generate(r["question"], retrieve(r["question"]))))
        for r in unanswerable
    )
    print(result)
    print(f"Unanswerable questions refused: {refused}/{len(unanswerable)}")
    print(
        f"Details saved to {FOLDER / 'results.csv'} (empty scores mean the judge failed)"
    )


if __name__ == "__main__":
    main()
