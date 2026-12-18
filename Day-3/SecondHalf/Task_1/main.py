
import asyncio
import time
import json
import uuid
from datetime import datetime, timezone


AUDIT_FILE = "audit_log.jsonl"



def write_audit_log(run_id, agent, status, output, duration):

    log_entry = {
        "run_id": run_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "agent": agent,
        "status": status,
        "output": output,
        "duration_seconds": round(duration, 2)
    }

    with open(AUDIT_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(log_entry) + "\n")


async def company_news_agent(company, run_id, fail=False):

    start = time.perf_counter()

    try:
        print("[News Agent] Researching company news...")

        await asyncio.sleep(3.0)

        if fail:
            raise Exception("News service unavailable")

        result = {
            "agent": "Company News",
            "company": company,
            "news": [
                f"{company} is expanding its business operations.",
                f"{company} is focusing on digital transformation."
            ]
        }

        duration = time.perf_counter() - start

        write_audit_log(
            run_id, "Company News", "SUCCESS",
            result, duration
        )

        return result

    except Exception as error:

        duration = time.perf_counter() - start

        write_audit_log(
            run_id, "Company News", "FAILED",
            str(error), duration
        )

        return {
            "agent": "Company News",
            "status": "FAILED",
            "error": str(error)
        }

async def products_agent(company, run_id, fail=False):

    start = time.perf_counter()

    try:
        print("[Products Agent] Finding products...")

        await asyncio.sleep(2.9)

        if fail:
            raise Exception("Product service unavailable")

        result = {
            "agent": "Products",
            "company": company,
            "products": [
                "Customer Management Platform",
                "Sales Automation Software"
            ]
        }

        duration = time.perf_counter() - start

        write_audit_log(
            run_id, "Products", "SUCCESS",
            result, duration
        )

        return result

    except Exception as error:

        duration = time.perf_counter() - start

        write_audit_log(
            run_id, "Products", "FAILED",
            str(error), duration
        )

        return {
            "agent": "Products",
            "status": "FAILED",
            "error": str(error)
        }


async def leadership_agent(company, run_id, fail=False):

    start = time.perf_counter()

    try:
        print("[Leadership Agent] Finding leadership details...")

        await asyncio.sleep(3.2)

        if fail:
            raise Exception("Leadership data unavailable")

        result = {
            "agent": "Leadership",
            "company": company,
            "leadership": [
                "Chief Executive Officer",
                "Chief Technology Officer",
                "Sales Director"
            ]
        }

        duration = time.perf_counter() - start

        write_audit_log(
            run_id, "Leadership", "SUCCESS",
            result, duration
        )

        return result

    except Exception as error:

        duration = time.perf_counter() - start

        write_audit_log(
            run_id, "Leadership", "FAILED",
            str(error), duration
        )

        return {
            "agent": "Leadership",
            "status": "FAILED",
            "error": str(error)
        }


def final_llm_call(company, results):

    print("\n[Final LLM] Aggregating agent outputs...")

    successful_results = [
        item for item in results
        if item and item.get("status") != "FAILED"
    ]

    failed_agents = [
        item["agent"] for item in results
        if item and item.get("status") == "FAILED"
    ]

    summary = {
        "company": company,
        "sources_received": len(successful_results),
        "total_sources": len(results),
        "company_news": None,
        "products": None,
        "leadership": None,
        "missing_parts": failed_agents
    }

    for item in successful_results:

        if item["agent"] == "Company News":
            summary["company_news"] = item["news"]

        elif item["agent"] == "Products":
            summary["products"] = item["products"]

        elif item["agent"] == "Leadership":
            summary["leadership"] = item["leadership"]

    if failed_agents:
        summary["conclusion"] = (
            "Partial summary produced. Missing information: "
            + ", ".join(failed_agents)
        )
    else:
        summary["conclusion"] = (
            f"Complete company summary for {company}."
        )

    return summary



async def run_sequential(company):

    print("\n========== SEQUENTIAL EXECUTION ==========")

    run_id = str(uuid.uuid4())
    start = time.perf_counter()

    results = []

    results.append(
        await company_news_agent(company, run_id)
    )

    results.append(
        await products_agent(company, run_id)
    )

    results.append(
        await leadership_agent(company, run_id)
    )

    total_time = time.perf_counter() - start

    summary = final_llm_call(company, results)

    print("\nSequential Summary:")
    print(json.dumps(summary, indent=4))

    return total_time



async def run_parallel(company, fail_agent=None):

    print("\n========== PARALLEL EXECUTION ==========")

    run_id = str(uuid.uuid4())
    start = time.perf_counter()

    # All 3 agents run concurrently.
    # A failure in one agent does not cancel the others.

    results = await asyncio.gather(

        company_news_agent(
            company,
            run_id,
            fail=(fail_agent == "news")
        ),

        products_agent(
            company,
            run_id,
            fail=(fail_agent == "products")
        ),

        leadership_agent(
            company,
            run_id,
            fail=(fail_agent == "leadership")
        ),

        return_exceptions=True
    )

    # Handle any unexpected exceptions
    safe_results = []

    for index, result in enumerate(results):

        if isinstance(result, Exception):

            agent_names = [
                "Company News",
                "Products",
                "Leadership"
            ]

            safe_results.append({
                "agent": agent_names[index],
                "status": "FAILED",
                "error": str(result)
            })

        else:
            safe_results.append(result)

    total_time = time.perf_counter() - start

    summary = final_llm_call(company, safe_results)

    print("\nParallel Summary:")
    print(json.dumps(summary, indent=4))

    return total_time, summary


# ==========================================
# 8. MAIN
# ==========================================

async def main():

    company = "Acme"

    print("COMPANY:", company)

    # Normal execution comparison
    sequential_time = await run_sequential(company)

    parallel_time, summary = await run_parallel(company)

    print("\n========== TIME COMPARISON ==========")

    print(f"Sequential: {sequential_time:.1f} s")
    print(f"Parallel:   {parallel_time:.1f} s")

    print("\nSummary produced with "
          f"{summary['sources_received']}/"
          f"{summary['total_sources']} sources")

    # Failure handling test
    print("\n========== FAILURE TEST ==========")

    _, failure_summary = await run_parallel(
        company,
        fail_agent="leadership"
    )

    print("\nFailure Test Result:")
    print(
        f"Summary produced with "
        f"{failure_summary['sources_received']}/"
        f"{failure_summary['total_sources']} sources"
    )

    print("Missing parts:", failure_summary["missing_parts"])


if __name__ == "__main__":
    asyncio.run(main())
