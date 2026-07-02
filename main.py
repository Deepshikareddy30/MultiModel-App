import os
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.environ["OPENROUTER_API_KEY"],
    base_url="https://openrouter.ai/api/v1",
    timeout=30.0,  # seconds before giving up on a single request
)

QUESTION = "What is the capital of France, and why is it historically significant?"

MODELS = [
    "microsoft/phi-4",
    "qwen/qwen3-235b-a22b",
    "google/gemma-3-27b-it",
    "meta-llama/llama-4-scout",
]

# Price per million tokens (input, output) in USD
PRICES = {
    "microsoft/phi-4":           {"in": 0.07,  "out": 0.14},
    "qwen/qwen3-235b-a22b":      {"in": 0.13,  "out": 0.60},
    "google/gemma-3-27b-it":     {"in": 0.10,  "out": 0.20},
    "meta-llama/llama-4-scout":  {"in": 0.11,  "out": 0.34},
}


def ask(question, model):
    start = time.perf_counter()
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": question}],
    )
    latency = time.perf_counter() - start

    answer = response.choices[0].message.content
    in_tokens = response.usage.prompt_tokens
    out_tokens = response.usage.completion_tokens

    price = PRICES[model]
    cost = (in_tokens * price["in"] + out_tokens * price["out"]) / 1_000_000

    return answer, latency, in_tokens, out_tokens, cost


# Only run the CLI comparison when executed directly, not when imported
if __name__ == "__main__":
    # Collect results, recording errors without stopping the loop
    results = []
    for model in MODELS:
        try:
            answer, latency, in_tok, out_tok, cost = ask(QUESTION, model)
            results.append({
                "model": model,
                "answer": answer,
                "latency": latency,
                "in_tok": in_tok,
                "out_tok": out_tok,
                "cost": cost,
                "error": None,
            })
        except Exception as e:
            results.append({"model": model, "error": str(e)})

    # --- Output formatting ---
    COL = 30        # preview characters per answer
    SEP = "-" * 80

    print(SEP)
    print(f"{'MODEL':<30}  {'PREVIEW':<30}  {'LATENCY':>8}  {'TOKENS':>12}  {'COST':>10}")
    print(SEP)

    for r in results:
        name = r["model"].split("/")[-1]          # short name, e.g. "deepseek-r1"
        if r["error"]:
            print(f"{name:<30}  {'ERROR: ' + r['error'][:28]:<30}  {'—':>8}  {'—':>12}  {'—':>10}")
        else:
            preview = r["answer"].replace("\n", " ")[:COL]
            tok = f"{r['in_tok']}in/{r['out_tok']}out"
            print(
                f"{name:<30}  {preview:<30}  {r['latency']:>7.2f}s"
                f"  {tok:>12}  ${r['cost']:>9.6f}"
            )

    print(SEP)
