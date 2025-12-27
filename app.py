from flask import Flask, render_template, request
from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os

# ----------------------------------------------------
# Load environment variables
# ----------------------------------------------------
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY")

if not GROQ_API_KEY:
    raise RuntimeError("❌ GROQ_API_KEY not found in .env file")

# ----------------------------------------------------
# FIXED & STABLE MODEL (no auto-fetch)
# ----------------------------------------------------
# ✅ Use ONE known supported model
GROQ_MODEL = "llama-3.1-8b-instant"

# ----------------------------------------------------
# Flask app setup
# ----------------------------------------------------
app = Flask(__name__)
app.secret_key = FLASK_SECRET_KEY or "dev-secret-key"

# ----------------------------------------------------
# Helper: Parse LLM response safely
# ----------------------------------------------------
# def parse_llm_response(text: str) -> dict:
#     """
#     Converts LLM plain text into structured sections
#     """
#     sections = {
#         "bottlenecks": "",
#         "optimized": "",
#         "recommendations": ""
#     }

#     current = None
#     for line in text.splitlines():
#         l = line.lower().strip()

#         if l.startswith("bottlenecks"):
#             current = "bottlenecks"
#             continue
#         elif l.startswith("optimized"):
#             current = "optimized"
#             continue
#         elif l.startswith("recommended") or l.startswith("expected"):
#             current = "recommendations"
#             continue

#         if current:
#             sections[current] += line + "\n"

#     return sections

# ----------------------------------------------------
# Route
# ----------------------------------------------------
@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None

    if request.method == "POST":
        sql_query = request.form.get("sql_query", "").strip()
        explain_plan = request.form.get("explain_plan", "").strip()
        additional_info = request.form.get("additional_info", "").strip()

        if not sql_query:
            error = "SQL Query is required."
            return render_template("index.html", result=None, error=error)

        try:
            llm = ChatGroq(
                groq_api_key=GROQ_API_KEY,
                model=GROQ_MODEL,
                temperature=0.1,
                max_tokens=512  # ✅ Safe across Groq models
            )

            prompt = f"""
You are a senior Oracle SQL performance tuning expert with 20+ years of experience.

Rules:
- Do NOT change result set
- Preserve business logic
- Prefer CTEs, NOT EXISTS, proper hints
- Output must be human readable

=====================
SQL QUERY
=====================
{sql_query}

=====================
EXPLAIN PLAN
=====================
{explain_plan if explain_plan else "Not provided"}

=====================
ADDITIONAL CONTEXT
=====================
{additional_info if additional_info else "None"}

=====================
RESPONSE FORMAT
=====================

Bottlenecks:
- Explain 2–3 key issues

Optimized Query:
- Full optimized SQL

Recommendations:
- Indexes, hints, statistics
- Expected performance gain
"""

            response = llm.invoke(prompt)
            #result = parse_llm_response(response.content)
            result = response.content


        except Exception as e:
            error = f"API Error: {str(e)}"

    return render_template("index.html", result=result, error=error)

# ----------------------------------------------------
# Run app
# ----------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
