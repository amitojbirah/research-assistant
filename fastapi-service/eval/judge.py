"""LLM-as-judge. The judge is a different, larger model than the generator."""
import json

from main import client
from eval.llm import cached_call

JUDGE_MODEL = "openai/gpt-oss-120b"
JUDGE_PROMPT_VERSION = "v1"

_FORMAT = (
    'Respond with JSON only, in exactly this shape and key order: '
    '{{"reason": "<one or two sentences explaining your judgment>", "score": <integer 1-5>}}. '
    "Write the reason BEFORE deciding the score."
)

FAITHFULNESS_PROMPT = (
    "You are a strict evaluator. Judge whether every claim in the ANSWER is supported by the CONTEXT. "
    "Do not use outside knowledge, even if the claim is true in the real world.\n"
    "Scoring: 5 = every claim is supported; 4 = one minor unsupported detail; "
    "3 = some claims unsupported; 2 = mostly unsupported; 1 = contradicts or ignores the context.\n\n"
    "CONTEXT:\n{context}\n\nANSWER:\n{answer}\n\n" + _FORMAT
)

RELEVANCE_PROMPT = (
    "You are a strict evaluator. Judge whether the ANSWER directly addresses the QUESTION that was asked. "
    "Ignore whether the answer is factually correct; judge only whether it responds to what was asked.\n"
    "Scoring: 5 = fully and directly answers; 4 = answers with some irrelevant material; "
    "3 = partially answers; 2 = mostly off-topic; 1 = does not answer, or says it cannot.\n\n"
    "QUESTION:\n{question}\n\nANSWER:\n{answer}\n\n" + _FORMAT
)

SUMMARY_FAITHFULNESS_PROMPT = (
    "You are a strict evaluator. Judge whether every claim in the SUMMARY is supported by the ABSTRACT it "
    "summarizes. Do not use outside knowledge. Leaving details out is fine; adding or distorting them is not.\n"
    "Scoring: 5 = every claim is supported; 4 = one minor unsupported detail; "
    "3 = some claims unsupported; 2 = mostly unsupported; 1 = contradicts the abstract.\n\n"
    "ABSTRACT:\n{abstract}\n\nSUMMARY:\n{summary}\n\n" + _FORMAT
)


def _judge(prompt):
    def call():
        response = client.chat.completions.create(
            model=JUDGE_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            response_format={"type": "json_object"},
        )
        data = json.loads(response.choices[0].message.content)
        score = int(data["score"])
        if not 1 <= score <= 5:
            raise ValueError(f"judge score out of range: {score}")
        return {"reason": str(data["reason"]).strip(), "score": score}

    # The rendered prompt contains the rubric, the question/context/answer, so any change to them re-judges.
    return cached_call("judge", [JUDGE_MODEL, JUDGE_PROMPT_VERSION, 0, prompt], call)


def judge_faithfulness(context, answer):
    return _judge(FAITHFULNESS_PROMPT.format(context=context, answer=answer))


def judge_relevance(question, answer):
    return _judge(RELEVANCE_PROMPT.format(question=question, answer=answer))


def judge_summary_faithfulness(abstract, summary):
    return _judge(SUMMARY_FAITHFULNESS_PROMPT.format(abstract=abstract, summary=summary))
