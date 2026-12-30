
import json
import re
import logging
import requests

from collectors.system_monitor import SystemMonitor
from diagnostics.rule_engine import RuleEngine
from diagnostics.health_score import HealthScore


logger = logging.getLogger(__name__)


class FixMateAssistant:

    MODEL = "qwen2.5:3b"

    OLLAMA_URL = "http://127.0.0.1:11434/api/chat"


    def __init__(self):

        self.monitor = SystemMonitor()

        self.engine = RuleEngine()

        self.scorer = HealthScore()


    # COLLECT REAL SYSTEM INFORMATION

    def get_system_context(self):

        metrics = self.monitor.get_all_metrics()

        diagnostics = self.engine.analyze(metrics)

        score = self.scorer.calculate(diagnostics)

        return {

            "cpu_usage":
                metrics["cpu"]["usage_percent"],

            "ram_usage":
                metrics["memory"]["usage_percent"],

            "available_ram_gb":
                metrics["memory"]["available_gb"],

            "storage_usage":
                metrics["disk"]["usage_percent"],

            "free_storage_gb":
                metrics["disk"]["free_gb"],

            "battery_charge":
                metrics["battery"].get("percentage"),

            "power_connected":
                metrics["battery"].get("charging"),

            "running_processes":
                metrics["processes"]["total_processes"],

            "system_condition_score": score,

            "diagnostic_results": diagnostics

        }


    # STANDARD RESPONSE FORMAT

    def create_response(
        self,
        success,
        answer,
        context,
        mode,
        model=None
    ):

        return {

            "success": success,

            "model": model or "Not used",

            "answer": answer,

            "system_context": context,

            "mode": mode

        }


    # FAST DIRECT RESPONSES
    # NO LLM REQUIRED

    def get_direct_answer(self, question, context):

        query = question.lower().strip()

        query = re.sub(
            r"[^\w\s]",
            "",
            query
        )

        query = re.sub(r"\s+", " ", query).strip()

        query = re.sub(
            r"\s+(answer in one sentence|answer briefly)$",
            "",
            query
        )


        # STORAGE SPACE

        storage_questions = {

            "how much free storage do i have",

            "how much storage is available",

            "how much storage is free",

            "how much free space do i have",

            "how much storage is available on my laptop",

            "how much storage is left",

            "check my free storage"

        }


        if query in storage_questions:

            free = context["free_storage_gb"]

            usage = context["storage_usage"]

            answer = (
                f"You have {free} GB of free storage "
                f"available. Storage utilization is "
                f"{usage}%."
            )

            if usage >= 95:

                answer += (
                    "\n\nStorage status: Critical. "
                    "Review large files and unused "
                    "applications. Back up important "
                    "files before cleanup."
                )

            elif usage >= 85:

                answer += (
                    "\n\nStorage status: Warning. "
                    "Available storage is becoming limited."
                )

            return answer


        # CPU USAGE

        cpu_questions = {

            "what is my cpu usage",

            "check my cpu usage",

            "how much cpu am i using",

            "show my cpu usage"

        }


        if query in cpu_questions:

            return (
                f"Your current CPU utilization is "
                f"{context['cpu_usage']}%."
            )


        # RAM USAGE

        ram_questions = {

            "what is my ram usage",

            "check my ram usage",

            "how much ram is available",

            "how much ram am i using",

            "show my ram usage"

        }


        if query in ram_questions:

            return (
                f"Your current RAM utilization is "
                f"{context['ram_usage']}%, with "
                f"{context['available_ram_gb']} GB "
                f"of available memory."
            )


        # BATTERY CHARGE

        battery_questions = {

            "what is my battery percentage",

            "check my battery percentage",

            "how much battery is left",

            "what is my battery charge"

        }


        if query in battery_questions:

            percentage = context["battery_charge"]

            plugged = context["power_connected"]

            if percentage is None:

                return (
                    "Battery charge information "
                    "is currently unavailable."
                )

            if plugged is None:

                status = "Power connection status unavailable."

            elif plugged:

                status = "Your laptop is connected to power."

            else:

                status = "Your laptop is running on battery."


            return (
                f"Your current battery charge is "
                f"{percentage}%.\n\n"
                f"{status}"
            )


        # SYSTEM CONDITION SCORE

        score_questions = {

            "what is my system condition score",

            "check my system score",

            "show my system condition score"

        }


        if query in score_questions:

            score = context["system_condition_score"]

            if score is None:

                return "System condition score is unavailable."


            return (
                f"Your current system condition score "
                f"is {score}/100.\n\n"
                "This score is calculated from resource "
                "utilization and diagnostic rules. "
                "It is not a measurement of physical "
                "hardware reliability."
            )


        return None


    # RULE-BASED FALLBACK

    def get_fallback_answer(self, question, context):

        query = question.lower()

        diagnostics = context["diagnostic_results"]


        relevant_components = set()


        if any(word in query for word in [

            "storage",

            "disk",

            "space",

            "files",

            "cleanup"

        ]):

            relevant_components.add("Storage")


        if any(word in query for word in [

            "ram",

            "memory"

        ]):

            relevant_components.add("Memory")


        if any(word in query for word in [

            "cpu",

            "processor"

        ]):

            relevant_components.add("CPU")


        if any(word in query for word in [

            "battery",

            "charging"

        ]):

            relevant_components.add("Battery")


        if relevant_components:

            results = [

                item for item in diagnostics

                if item["component"] in relevant_components

            ]

        else:

            results = [

                item for item in diagnostics

                if item["severity"] in (

                    "WARNING",

                    "CRITICAL"

                )

            ]


        if not results:

            return (
                "No immediate resource warnings were "
                "detected by the current diagnostic rules.\n\n"
                "This does not rule out other computer "
                "problems."
            )


        answer = []


        for item in results:

            answer.append(

                f"{item['component']} - "
                f"{item['severity']}\n"

                f"{item['evidence']}\n"

                f"Recommendation: "
                f"{item['recommendation']}"

            )


        return "\n\n".join(answer)


    # MAIN AI ASSISTANT

    def ask(self, question):

        question = question.strip()


        if not question or len(question) > 2000:

            raise ValueError(

                "Question must contain "
                "1 to 2000 characters."

            )


        # FETCH CURRENT SYSTEM READINGS

        context = self.get_system_context()


        # CHECK FOR SIMPLE QUESTIONS FIRST

        direct_answer = self.get_direct_answer(

            question,

            context

        )


        if direct_answer is not None:

            return self.create_response(

                success=True,

                answer=direct_answer,

                context=context,

                mode="Direct system reading"

            )


        # OPTIMIZED SYSTEM PROMPT

        system_prompt = """
You are FixMate AI, a Windows troubleshooting assistant.

Rules:
- Answer the user's question directly.
- Use only supplied information for device readings.
- Respect diagnostic severity labels exactly.
- Never invent readings or confirm unverified faults.
- Distinguish observations from possible causes.
- Give no more than three actionable recommendations.
- Recommend only safe and reversible actions.
- Never suggest manually deleting Windows system files.
- Never recommend destructive commands, registry changes,
  disabling security software or deleting drivers.
- Avoid irrelevant system information.
- Do not claim that repairs have been performed.
- If information is unavailable, say so.
- Keep the answer under 100 words.
- Finish every sentence and list item.
"""


        # REDUCED SYSTEM CONTEXT

        prompt_context = {

            "cpu_usage":
                context["cpu_usage"],

            "ram_usage":
                context["ram_usage"],

            "available_ram_gb":
                context["available_ram_gb"],

            "storage_usage":
                context["storage_usage"],

            "free_storage_gb":
                context["free_storage_gb"],

            "battery_charge":
                context["battery_charge"],

            "power_connected":
                context["power_connected"],

            "running_processes":
                context["running_processes"],

            "system_condition_score":
                context["system_condition_score"],

            "diagnostics": [

                {

                    "component": item["component"],

                    "severity": item["severity"],

                    "issue": item["issue"]

                }

                for item in context["diagnostic_results"]

            ]

        }


        user_prompt = f"""
System data:

{json.dumps(prompt_context, separators=(",", ":"))}

Question:

{question}

Give a concise, evidence-based answer.
"""


        # OPTIMIZED OLLAMA CONFIGURATION

        payload = {

            "model": self.MODEL,

            "messages": [

                {

                    "role": "system",

                    "content": system_prompt

                },

                {

                    "role": "user",

                    "content": user_prompt

                }

            ],

            "stream": False,

            "keep_alive": "5m",

            "options": {

                "temperature": 0.1,

                "num_predict": 200,

                "num_ctx": 2048

            }

        }


        # CONNECT TO LOCAL OLLAMA API

        try:

            with requests.Session() as session:

                session.trust_env = False


                response = session.post(

                    self.OLLAMA_URL,

                    json=payload,

                    timeout=(5, 120),

                    allow_redirects=False

                )


                response.raise_for_status()

                result = response.json()


            answer = result["message"]["content"]


            if not isinstance(answer, str):

                raise ValueError(
                    "Invalid model response."
                )


            if not answer.strip():

                raise ValueError(
                    "Empty model response."
                )


            # DETECT TRUNCATED RESPONSES

            if result.get("done_reason") == "length":

                fallback = self.get_fallback_answer(

                    question,

                    context

                )


                return self.create_response(

                    success=False,

                    answer=(

                        "The AI response reached its "
                        "generation limit. Here is the "
                        "available diagnostic guidance:\n\n"

                        + fallback

                    ),

                    context=context,

                    mode="Rule-based fallback",

                    model=self.MODEL

                )


            return self.create_response(

                success=True,

                answer=answer.strip(),

                context=context,

                mode="Local AI",

                model=self.MODEL

            )


        # ERROR HANDLING

        except (

            requests.RequestException,

            ValueError,

            KeyError,

            TypeError

        ) as error:


            logger.warning(

                "Local assistant request failed: %s",

                type(error).__name__

            )


            fallback = self.get_fallback_answer(

                question,

                context

            )


            return self.create_response(

                success=False,

                answer=(

                    "The local AI model is currently "
                    "unavailable.\n\n"
                    "Rule-based diagnostic summary:\n\n"

                    + fallback

                ),

                context=context,

                mode="Rule-based fallback",

                model=self.MODEL

            )


# TERMINAL TESTING

if __name__ == "__main__":

    from time import perf_counter


    assistant = FixMateAssistant()


    print("=" * 60)

    print("FIXMATE AI - INTELLIGENT ASSISTANT")

    print("=" * 60)


    question = input(

        "\nAsk about your laptop: "

    )


    try:

        start_time = perf_counter()


        result = assistant.ask(question)


        elapsed = perf_counter() - start_time


        print("\nFIXMATE ASSISTANT:\n")


        print(result["answer"])


        print("\nMode:", result["mode"])

        print("Model:", result["model"])

        print(f"Response time: {elapsed:.2f} seconds")


    except Exception as error:

        print(f"\nError: {error}")
